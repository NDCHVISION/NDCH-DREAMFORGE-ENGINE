/**
 * Spec ads (client pitches, not NDCH reels): image-to-video for each clip in
 * spec-ads/<ID>/i2v.json. Usage: tsx scripts/spec-i2v.ts <plan.json> [clips] <outDir>
 * Paid requests are never resent; the credit balance is checked first.
 */
import { mkdirSync, readFileSync, writeFileSync } from 'node:fs';
import { join } from 'node:path';
import { requestJson, requestBuffer } from '../http-client.ts';
import { checkRunwayCreditBalance, assertSufficientRunwayCredits, getRunwayPollDelayMs } from '../lib/runway-resilience.ts';

const API = 'https://api.dev.runwayml.com/v1';
const CREDITS_PER_SEC = 12;
const sleep = (ms: number) => new Promise((r) => setTimeout(r, ms));
interface Clip { image: string; prompt: string; duration: number }
interface Plan { spec_id: string; model: string; ratio: string; clips: Record<string, Clip> }

async function main(): Promise<void> {
  const [planPath, clipsArg, outDir] = process.argv.slice(2);
  const key = process.env.RUNWAY_API_KEY;
  if (!key) throw new Error('RUNWAY_API_KEY is not set');
  const plan = JSON.parse(readFileSync(planPath, 'utf8')) as Plan;
  const ids = clipsArg ? clipsArg.split(',') : Object.keys(plan.clips);
  const cost = ids.reduce((s, k) => s + plan.clips[k].duration * CREDITS_PER_SEC, 0);
  const before = await checkRunwayCreditBalance(key);
  assertSufficientRunwayCredits(before, cost);
  mkdirSync(outDir, { recursive: true });
  const headers = { Authorization: `Bearer ${key}`, 'X-Runway-Version': '2024-11-06' };
  for (const k of ids) {
    const c = plan.clips[k];
    const ext = c.image.toLowerCase().endsWith('.png') ? 'png' : 'jpeg';
    const { id } = await requestJson<{ id: string }>(`${API}/image_to_video`, {
      method: 'POST',
      headers: { ...headers, 'Content-Type': 'application/json' },
      body: JSON.stringify({ model: plan.model, ratio: plan.ratio, duration: c.duration, promptText: c.prompt,
        promptImage: `data:image/${ext};base64,${readFileSync(c.image).toString('base64')}` }),
      maxRetries: 0,
    });
    console.log(`clip ${k}: task ${id}`);
    let status: string | undefined;
    for (let i = 0; i < 120; i++) {
      await sleep(getRunwayPollDelayMs(status));
      const t = await requestJson<{ status: string; output?: string[]; failure?: string }>(`${API}/tasks/${id}`, { headers, maxRetries: 3 });
      status = t.status;
      if (t.status === 'SUCCEEDED') {
        const out = join(outDir, `${plan.spec_id}_clip${k.padStart(2, '0')}.mp4`);
        writeFileSync(out, await requestBuffer(t.output![0], { maxRetries: 3 }));
        console.log(`clip ${k}: saved ${out}`);
        break;
      }
      if (t.status === 'FAILED' || t.status === 'CANCELLED') throw new Error(`clip ${k} ${t.status}: ${t.failure ?? ''}`);
    }
    if (status !== 'SUCCEEDED') throw new Error(`clip ${k} did not finish in time`);
  }
  const after = await checkRunwayCreditBalance(key);
  console.log(`Runway credits: before ${before ?? '?'}, after ${after ?? '?'}`);
}
main().catch((e) => { console.error(e instanceof Error ? e.message : e); process.exit(1); });
