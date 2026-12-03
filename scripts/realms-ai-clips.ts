/**
 * Makes a batch of Runway image-to-video clips for a REALMS music video from a
 * clip plan (see lib/realms-ai-plan.ts). One paid request per clip, never resent;
 * stops before spending if the balance is below the estimate.
 * Usage: tsx scripts/realms-ai-clips.ts <plan.json> [clips e.g. 2 or 1,2,3] <outDir>
 */
import { mkdirSync, readFileSync, writeFileSync } from 'node:fs';
import { join } from 'node:path';
import { requestJson, requestBuffer } from '../http-client.ts';
import { checkRunwayCreditBalance, assertSufficientRunwayCredits, getRunwayPollDelayMs } from '../lib/runway-resilience.ts';
import { parseAiClipPlan, selectAiClips, aiClipsCost, aiClipFileName } from '../lib/realms-ai-plan.ts';

const API = 'https://api.dev.runwayml.com/v1';
const sleep = (ms: number) => new Promise((r) => setTimeout(r, ms));

async function main(): Promise<void> {
  const [planPath, clips, outDir] = process.argv.slice(2);
  if (!planPath || !outDir) throw new Error('usage: realms-ai-clips.ts <plan.json> [clips] <outDir>');
  const key = process.env.RUNWAY_API_KEY;
  if (!key) throw new Error('RUNWAY_API_KEY is not set');
  const headers = { Authorization: `Bearer ${key}`, 'X-Runway-Version': '2024-11-06' };

  const plan = parseAiClipPlan(JSON.parse(readFileSync(planPath, 'utf8')));
  const picked = selectAiClips(plan, clips);
  const cost = aiClipsCost(plan, picked);
  const before = await checkRunwayCreditBalance(key);
  assertSufficientRunwayCredits(before, cost);
  console.log(`clips: ${picked.map((c) => c.clip).join(', ')} (${plan.model}, ${plan.ratio}, ~${cost} credits)`);
  mkdirSync(outDir, { recursive: true });

  const failed: number[] = [];
  for (const c of picked) {
    const mime = c.image.toLowerCase().endsWith('.png') ? 'png' : 'jpeg';
    const promptImage = `data:image/${mime};base64,${readFileSync(c.image).toString('base64')}`;
    console.log(`\nclip ${c.clip} (${c.duration} s) prompt:\n${c.prompt}`);
    let id: string;
    try {
      ({ id } = await requestJson<{ id: string }>(`${API}/image_to_video`, {
        method: 'POST',
        headers: { ...headers, 'Content-Type': 'application/json' },
        body: JSON.stringify({
          model: plan.model,
          promptImage,
          promptText: c.prompt,
          ratio: plan.ratio,
          duration: c.duration,
          ...(c.seed !== undefined ? { seed: c.seed } : {}),
        }),
        maxRetries: 0, // never resend a paid request
      }));
    } catch (e) {
      console.error(`clip ${c.clip}: request refused: ${e instanceof Error ? e.message : e}`);
      failed.push(c.clip);
      continue;
    }
    console.log(`clip ${c.clip}: task ${id}`);
    let status: string | undefined;
    for (let i = 0; i < 120; i++) {
      await sleep(getRunwayPollDelayMs(status));
      const t = await requestJson<{ status: string; output?: string[]; failure?: string }>(`${API}/tasks/${id}`, { headers, maxRetries: 3 });
      status = t.status;
      if (t.status === 'SUCCEEDED') {
        const url = t.output?.[0];
        if (!url) throw new Error(`task ${id} succeeded without an output URL`);
        const file = join(outDir, aiClipFileName(plan.id, c.clip));
        writeFileSync(file, await requestBuffer(url, { maxRetries: 3 }));
        console.log(`clip ${c.clip}: saved ${file}`);
        break;
      }
      if (t.status === 'FAILED' || t.status === 'CANCELLED') {
        console.error(`clip ${c.clip}: task ${id} ${t.status}: ${t.failure ?? ''}`);
        break;
      }
    }
    if (status !== 'SUCCEEDED') failed.push(c.clip);
  }
  const after = await checkRunwayCreditBalance(key);
  console.log(`\nRunway credits: before ${before ?? '?'}, after ${after ?? '?'}`);
  if (failed.length) throw new Error(`clips not made: ${failed.join(', ')}`);
}

main().catch((e) => {
  console.error(e instanceof Error ? e.message : e);
  process.exit(1);
});
