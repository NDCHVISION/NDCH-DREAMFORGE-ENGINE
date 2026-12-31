import { missingX } from './lib/post-kit.ts';
import { lintCopy } from './lib/copy-lint.ts';
import { test } from 'node:test';
import assert from 'node:assert/strict';
import { mkdirSync, mkdtempSync, readFileSync, readdirSync, rmSync, writeFileSync } from 'node:fs';
import { tmpdir } from 'node:os';
import { join } from 'node:path';
import { ARTIFACTS_DIR, FREQ_DIR, REALMS_DIR, REALMS_LISTENING_NOTE, findPost, loadPostedIG, loadPosts, readinessWarnings, renderKit, validatePost, type ReelPost } from './lib/post-kit.ts';

const dir = join(process.cwd(), 'posts', 'reels');

test('every post kit file is valid', () => {
  for (const d of [dir, FREQ_DIR, REALMS_DIR, ARTIFACTS_DIR])
    for (const f of readdirSync(d).filter((x) => x.endsWith('.json'))) {
      const p = JSON.parse(readFileSync(join(d, f), 'utf8')) as ReelPost;
      assert.deepEqual(validatePost(p, f), [], f);
    }
});

test('FREQ tracks: own numbering, FREQ titles, YouTube and Instagram required', () => {
  const freq = loadPosts(FREQ_DIR);
  assert.ok(freq.length >= 1 && freq.every((p) => p.series === 'freq'));
  assert.equal(new Set(freq.map((p) => p.posting)).size, freq.length);
  const all = [...loadPosts(), ...freq];
  assert.equal(findPost(all, 'freq 001')?.title, 'I LOVE MYSELF');
  assert.equal(findPost(all, 'FREQ001')?.series, 'freq');
  assert.equal(findPost(all, '001')?.series, undefined);   // a bare number is a DreamForge reel
  const p = structuredClone(freq[0]);
  p.platforms.youtube.title = '001 | I LOVE MYSELF';
  assert.ok(validatePost(p).some((e) => e.includes('"FREQ 001 | I LOVE MYSELF"')));
  delete (p.platforms as Partial<ReelPost['platforms']>).instagram;
  assert.ok(validatePost(p).some((e) => e.includes('missing instagram')));
});

test('REALMS: binaural line, hashtags everywhere, no hearts, no cadence promises', () => {
  const realms = loadPosts(REALMS_DIR);
  assert.ok(realms.length >= 1 && realms.every((p) => p.series === 'realms'));
  for (const p of realms)
    for (const plat of ['youtube', 'facebook'] as const)
      assert.ok(p.platforms[plat]!.description!.includes(REALMS_LISTENING_NOTE), `${p.posting} ${plat} carries the REALMS listening note`);
  assert.ok(!REALMS_LISTENING_NOTE.includes('FREQ'));
  assert.equal(findPost([...loadPosts(), ...realms], 'realms 4')?.title, 'GENESIS');
  const p = structuredClone(realms.find((r) => r.title === 'GENESIS')!); // the tamper below edits Genesis's own beat line
  assert.deepEqual(validatePost(p), []);
  p.platforms.instagram.caption = p.platforms.instagram.caption.replace('💪', '❤️').replace('Binaural: DreamForge · L 285 Hz / R 294 Hz · 9 Hz beat (alpha)', 'binaural');
  p.platforms.tiktok.caption = p.platforms.tiktok.caption.replace(/ #.*/, ' New realm every week.');
  p.platforms.facebook.description += ' It may ease anxiety.';
  const errs = validatePost(p);
  for (const want of ['heart emoji', 'name the protocol and the beat', 'tiktok has no hashtags', 'posting cadence', 'health claim'])
    assert.ok(errs.some((e) => e.includes(want)), want);
});

test('REALMS hook reel: its own reel that points to the full video, under the same copy rules', () => {
  const realms = loadPosts(REALMS_DIR);
  const g = structuredClone(realms.find((r) => r.title === 'GENESIS')!);
  assert.ok(g.hook_reel && /_hook\.mp4$/.test(g.hook_reel.file));
  assert.ok(renderKit([], [], undefined, [g]).includes('### Hook reel (Instagram, TikTok, Facebook)'));
  g.hook_reel!.caption = g.hook_reel!.caption.replace('The full song is on YouTube', 'Out on YouTube').replace('Headphones on.', 'New realm every week ❤️').replace(' · best with headphones', '');
  const errs = validatePost(g);
  for (const want of ['must say where the full video is', 'hook_reel.caption has a heart emoji', 'hook_reel.caption promises a posting cadence', 'hook_reel.caption must tell people to use headphones'])
    assert.ok(errs.some((e) => e.includes(want)), want);
  // A draft without a hook is a readiness warning; a scheduled post without one is invalid.
  const s = structuredClone(realms.find((r) => r.title === 'GENESIS')!);
  delete s.hook_reel;
  assert.ok(!validatePost(s).some((e) => e.includes('hook_reel is missing')));
  assert.ok(readinessWarnings(s).some((w) => w.includes('hook_reel is missing')));
  s.status = 'scheduled';
  assert.ok(validatePost(s).some((e) => e.includes('hook_reel is missing')));
});

test('FREQ hook reel: optional, but held to the same rules when it is there', () => {
  const f = structuredClone(loadPosts(FREQ_DIR).find((r) => r.posting === '002')!);
  assert.ok(f.hook_reel && /_hook\.mp4$/.test(f.hook_reel.file));
  assert.deepEqual(validatePost(f), []);
  f.hook_reel!.caption = f.hook_reel!.caption.replace('The full track is on YouTube', 'Out on YouTube').replace('Headphones on.', 'New one every week ❤️');
  const errs = validatePost(f);
  for (const want of ['must say where the full video is', 'hook_reel.caption has a heart emoji', 'hook_reel.caption promises a posting cadence', 'hook_reel.caption must tell people to use headphones'])
    assert.ok(errs.some((e) => e.includes(want)), want);
  delete f.hook_reel;
  assert.ok(!validatePost(f).some((e) => e.includes('hook_reel')));
});

test('posting numbers are unique', () => {
  const nums = loadPosts().map((p) => p.posting);
  assert.equal(new Set(nums).size, nums.length);
});

test('POST_KIT.md is up to date (run: npm run posts -- --write)', () => {
  assert.equal(readFileSync(join(process.cwd(), 'posts', 'POST_KIT.md'), 'utf8'), renderKit(loadPosts(), loadPosts(FREQ_DIR), undefined, loadPosts(REALMS_DIR), loadPosts(ARTIFACTS_DIR)));
});

test('findPost matches by number or title', () => {
  const posts = loadPosts();
  assert.equal(findPost(posts, '26')?.title, 'INVENTORY');
  assert.equal(findPost(posts, 'inventory')?.posting, '026');
  assert.equal(findPost(posts, 'statue')?.posting, '022');
  assert.equal(findPost(posts, '999'), undefined);
});

test('validatePost catches a long YouTube title and too many Instagram hashtags', () => {
  const p = structuredClone(loadPosts()[0]);
  p.platforms.youtube.title = `${p.posting} | ${p.title} ` + 'x'.repeat(100);
  p.platforms.instagram.caption += ' #a #b #c #d #e #f';
  const errs = validatePost(p);
  assert.ok(errs.some((e) => e.includes('youtube.title')));
  assert.ok(errs.some((e) => e.includes('instagram has')));
});

test('validatePost requires a monumental location tag', () => {
  const p = structuredClone(loadPosts()[0]);
  delete (p as Partial<ReelPost>).location;
  const errs = validatePost(p);
  assert.ok(errs.some((e) => e.includes('location.name')));
  assert.ok(errs.some((e) => e.includes('location.why')));
});

test('TikTok captions follow the house format: number| TITLE, blank line, one line, then an optional hashtag line', () => {
  const p = structuredClone(loadPosts()[0]);
  assert.deepEqual(validatePost(p).filter((e) => e.includes('tiktok')), []);
  const base = p.platforms.tiktok.caption;
  p.platforms.tiktok.caption = base + '\n\n#NDCH #mindset';
  assert.deepEqual(validatePost(p).filter((e) => e.includes('tiktok')), []);
  p.platforms.tiktok.caption = base + '\nA second line.';
  assert.ok(validatePost(p).some((e) => e.includes('tiktok.caption must be')));
  p.platforms.tiktok.caption = base + '\n\n#a #b #c #d #e #f';
  assert.ok(validatePost(p).some((e) => e.includes('tiktok has 6 hashtags')));
});

test('LinkedIn posts follow the house format: number | TITLE, line, paragraph, #NDCH + two', () => {
  const p = structuredClone(loadPosts()[0]);
  assert.deepEqual(validatePost(p).filter((e) => e.includes('linkedin')), []);
  p.platforms.linkedin.post = p.platforms.linkedin.post.replace(/#NDCH.*$/, '#Leadership #NDCH');
  assert.ok(validatePost(p).some((e) => e.includes('linkedin.post must be')));
});

test('readiness warnings: covers, alt text and stale scheduled dates', () => {
  const base = loadPosts().find((p) => p.posting === '026')!;
  const now = new Date('2026-11-25T12:00:00Z');
  const ok = { ...base, status: 'scheduled' as const, schedule: { youtube: '2026-12-01T11:00:00-06:00' } };
  assert.deepEqual(readinessWarnings(ok, process.cwd(), now), []);
  const w = readinessWarnings({ ...ok, cover: { vertical: 'assets/covers/NOPE.png' }, alt_text: '', schedule: { youtube: '2026-11-01T11:00:00-05:00' } }, process.cwd(), now);
  assert.ok(w.some((x) => /NOPE\.png is not in the repo/.test(x)));
  assert.ok(w.some((x) => /no alt text/.test(x)));
  assert.ok(w.some((x) => /every scheduled date has passed/.test(x)));
  assert.ok(readinessWarnings({ ...ok, cover: undefined }, process.cwd(), now).some((x) => /no vertical cover/.test(x)));
  assert.deepEqual(readinessWarnings({ ...ok, status: 'draft', cover: undefined, alt_text: undefined }, process.cwd(), now), []);
});

test('no heart emojis anywhere in post copy', () => {
  const p = structuredClone(findPost(loadPosts(FREQ_DIR), 'freq 002')!);
  p.platforms.instagram.caption += ' 🤍';
  assert.ok(validatePost(p).some((e) => e.includes('instagram.caption has a heart emoji')));
  p.platforms.instagram.caption = p.platforms.instagram.caption.replace(' 🤍', ' 💪');
  assert.ok(!validatePost(p).some((e) => e.includes('heart emoji')));
});

test('scheduled FREQ 002+ copy carries the signature and skips the series intro', () => {
  const p = structuredClone(findPost(loadPosts(FREQ_DIR), 'freq 002')!);
  p.status = 'scheduled';
  assert.ok(!validatePost(p).some((e) => e.includes("Today's frequency")));
  p.platforms.facebook.description = p.platforms.facebook.description.replace("Today's frequency:", 'Frequency:');
  assert.ok(validatePost(p).some((e) => e.includes('facebook.description')));
  p.platforms.youtube.description += '\nThe reels change how you see.';
  assert.ok(validatePost(p).some((e) => /series intro/i.test(e)));
});

test('no cadence promises in posted copy (no "every Monday", "weekly", "every week")', () => {
  const cadence = /\bevery\s+(week|monday|tuesday|wednesday|thursday|friday|saturday|sunday)\b|\bweekly\b|\beach\s+(week|monday)\b/i;
  const offenders: string[] = [];
  for (const p of loadPosts()) {
    for (const [platform, copy] of Object.entries(p.platforms ?? {})) {
      for (const [field, value] of Object.entries(copy ?? {})) {
        if (typeof value === 'string' && cadence.test(value)) offenders.push(`${p.posting} ${platform}.${field}`);
      }
    }
  }
  const series = JSON.parse(readFileSync(join('posts', 'series.json'), 'utf8')) as Record<string, Record<string, string>>;
  for (const [name, s] of Object.entries(series)) {
    for (const field of ['facebook_title', 'facebook_blurb']) {
      if (typeof s[field] === 'string' && cadence.test(s[field])) offenders.push(`series ${name}.${field}`);
    }
  }
  assert.deepEqual(offenders, []);
});

test('no heart emojis anywhere in post copy (use 💪)', () => {
  const hearts = /[❤♥\u{1F493}-\u{1F49F}\u{1F5A4}\u{1F90D}\u{1F90E}\u{1F9E1}\u{1FA75}-\u{1FA77}]/u;
  const offenders: string[] = [];
  for (const p of loadPosts()) {
    if (p.emoji && hearts.test(p.emoji)) offenders.push(`${p.posting} emoji`);
    for (const [platform, copy] of Object.entries(p.platforms ?? {})) {
      for (const [field, value] of Object.entries(copy ?? {})) {
        if (typeof value === 'string' && hearts.test(value)) offenders.push(`${p.posting} ${platform}.${field}`);
      }
    }
  }
  assert.deepEqual(offenders, []);
});

test('REALMS 002B: a lettered second take is a valid id and findPost finds it', () => {
  const all = loadPosts(REALMS_DIR);
  // The real posts/realms/002B_SOVEREIGN.json is found by every spelling too.
  for (const q of ['realms 002B', 'REALMS 2b']) assert.equal(findPost(all, q)?.posting, '002B', q);
  // The synthetic case below stands in for it, so leave the real one out.
  const realms = all.filter((p) => p.posting !== '002B');
  const base = findPost(realms, 'realms 2')!;
  const b = { ...base, posting: '002B' } as ReelPost;
  assert.deepEqual(validatePost(b).filter((e) => /posting/.test(e)), []);
  for (const q of ['realms 002B', 'REALMS 2b', 'realms002b', 'realms_002B']) assert.equal(findPost([...realms, b], q), b, q);
  assert.equal(findPost([...realms, b], 'realms 2'), base);           // 002 stays its own track
  assert.equal(validatePost({ ...b, posting: '002b' }).some((e) => /posting must be/.test(e)), true);
  assert.equal(validatePost({ ...b, posting: '02B' }).some((e) => /posting must be/.test(e)), true);
});

test('loadPostedIG: a missing log is empty, a corrupt log fails loudly', () => {
  const cwd = process.cwd();
  const dir = mkdtempSync(join(tmpdir(), 'posted-'));
  try {
    process.chdir(dir);
    assert.deepEqual(loadPostedIG(), []);
    mkdirSync(join(dir, 'posts', 'instagram'), { recursive: true });
    writeFileSync(join(dir, 'posts', 'instagram', 'posted.json'), '[{"shortcode": ');
    assert.throws(() => loadPostedIG(), /posted\.json is not valid JSON/);
  } finally {
    process.chdir(cwd);
    rmSync(dir, { recursive: true, force: true });
  }
});

test('a dated post without X copy or an X date is on the reminder list (owner rule: do not forget X)', () => {
  const base = { posting: '001', title: 'A', status: 'draft', schedule: { instagram: '2027-01-02T11:00:00-06:00' }, platforms: { x: { text: 'a' } } } as unknown as ReelPost;
  assert.equal(missingX([base]).length, 1);
  assert.equal(missingX([{ ...base, schedule: { ...base.schedule, x: '2027-01-02T11:00:00-06:00' } }]).length, 0);
  assert.equal(missingX([{ ...base, status: 'posted' }]).length, 0);
});

test('series blurbs in posts/series.json follow the copy rules', () => {
  const series = JSON.parse(readFileSync('posts/series.json', 'utf8')) as Record<string, { facebook_blurb: string }>;
  for (const [id, s] of Object.entries(series)) {
    assert.deepEqual(lintCopy(s.facebook_blurb).errors, [], `${id} blurb`);
  }
});

test('from 034 a symbol is a five-slide carousel, never a single still (Instagram page rules)', () => {
  const p = structuredClone(loadPosts().find((x) => x.posting === '031')!);
  const still = (errs: string[]) => errs.some((e) => e.includes('five-slide carousel'));
  const as = (posting: string, carousel?: string[]) => ({ ...p, posting, symbol: { ...p.symbol!, caption: p.symbol!.caption.replace('031', posting), carousel } });
  assert.equal(still(validatePost(as('034'))), true);
  assert.equal(still(validatePost(as('034', p.symbol!.carousel!.slice(0, 3)))), true);
  assert.equal(still(validatePost(as('034', p.symbol!.carousel))), false);
  assert.equal(still(validatePost(as('033'))), false);
});

test('a repost carries its Roman numeral in YouTube, TikTok and Facebook titles', () => {
  const p = structuredClone(loadPosts().find((x) => x.edition === 'II')!);
  assert.deepEqual(validatePost(p), []);
  p.platforms.youtube.title = p.platforms.youtube.title!.replace(' II |', ' |');
  p.platforms.tiktok.caption = p.platforms.tiktok.caption!.replace(' II|', '|');
  p.platforms.facebook.title = p.platforms.facebook.title!.replace(/ II$/, '');
  const errs = validatePost(p);
  for (const k of ['youtube.title', 'tiktok.caption', 'facebook.title']) assert.ok(errs.some((e) => e.includes(k)), k);
  assert.ok(validatePost({ ...p, edition: '2' }).some((e) => e.includes('Roman numeral')));
});
