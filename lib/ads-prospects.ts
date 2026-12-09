// Brand-ad prospecting: who to pitch next, and the log of who was pitched.
// Source data lives in ads/prospects.json. See ads/README.md for the method.

import { readFileSync } from 'node:fs';
import { join } from 'node:path';

export const PROSPECTS_FILE = join(process.cwd(), 'ads', 'prospects.json');

export const STATUSES = [
  'idea', // spotted, not yet checked in the Ad Library
  'qualified', // checked: active ads, fits the offer
  'spec_in_progress', // spec ad being made for them
  'pitched', // spec sent
  'replied',
  'won',
  'lost',
  'passed', // decided not to pitch
] as const;
export type Status = (typeof STATUSES)[number];

export const CHANNELS = [
  'email',
  'x',
  'instagram',
  'linkedin',
  'upwork',
  'contact_form',
  'other',
] as const;
export type Channel = (typeof CHANNELS)[number];

// Weekly cap on new pitches. Each one gets its own spec ad: no bulk sends.
export const MAX_NEW_PITCHES_PER_WEEK = 5;
// One follow-up, this many days after the pitch, then the thread is left alone.
export const FOLLOW_UP_AFTER_DAYS = 6;

export interface AdSignals {
  checked_on: string; // YYYY-MM-DD, the day the Ad Library was looked at
  active_ads: number; // active ads shown in the Meta Ad Library
  video_share: number; // 0..1, share of those ads that are video
  oldest_active_days?: number; // longest-running active ad, a sign the spend works
  people_led?: boolean; // do their ads already feature people
}

export interface Prospect {
  brand: string;
  site?: string;
  category?: string;
  ad_library_url?: string;
  signals?: AdSignals;
  status: Status;
  angle?: string; // the specific creative idea for this brand
  spec_cuts?: string[]; // names or links of the spec videos made for them
  pitched_on?: string;
  channel?: Channel;
  contact?: string; // role or public inbox, never a scraped personal address
  followed_up_on?: string;
  notes?: string;
}

const DATE = /^\d{4}-\d{2}-\d{2}$/;
const PITCHED_OR_LATER: Status[] = ['pitched', 'replied', 'won', 'lost'];

export function adLibraryUrl(brand: string): string {
  const q = encodeURIComponent(brand);
  return `https://www.facebook.com/ads/library/?active_status=active&ad_type=all&country=US&media_type=all&search_type=keyword_unordered&q=${q}`;
}

export function validateProspect(p: Prospect): string[] {
  const e: string[] = [];
  const who = p.brand || '(no brand)';
  if (!p.brand?.trim()) e.push('brand is required');
  if (!STATUSES.includes(p.status))
    e.push(`${who}: unknown status "${p.status}"`);
  if (p.channel && !CHANNELS.includes(p.channel))
    e.push(`${who}: unknown channel "${p.channel}"`);
  for (const k of ['pitched_on', 'followed_up_on'] as const)
    if (p[k] && !DATE.test(p[k]!)) e.push(`${who}: ${k} must be YYYY-MM-DD`);
  if (p.signals) {
    if (!DATE.test(p.signals.checked_on))
      e.push(`${who}: signals.checked_on must be YYYY-MM-DD`);
    if (p.signals.video_share < 0 || p.signals.video_share > 1)
      e.push(`${who}: video_share must be 0..1`);
    if (p.signals.active_ads < 0)
      e.push(`${who}: active_ads cannot be negative`);
  }
  if (PITCHED_OR_LATER.includes(p.status)) {
    if (!p.spec_cuts?.length)
      e.push(`${who}: a pitch needs at least one spec cut on record`);
  }
  if (p.status === 'qualified' && !p.signals)
    e.push(`${who}: qualified needs Ad Library signals`);
  return e;
}

export function validateAll(list: Prospect[]): string[] {
  const errs = list.flatMap(validateProspect);
  const seen = new Set<string>();
  for (const p of list) {
    const k = p.brand.trim().toLowerCase();
    if (seen.has(k)) errs.push(`duplicate brand: ${p.brand}`);
    seen.add(k);
  }
  return errs;
}

// Higher = better target. Active, video-heavy, long-running spend is a brand
// that already buys video ads and needs fresh creative.
export function score(p: Prospect): number {
  const s = p.signals;
  if (!s) return 0;
  let v = Math.min(s.active_ads, 50) / 50; // 0..1
  v += s.video_share; // 0..1
  if ((s.oldest_active_days ?? 0) >= 30) v += 0.5;
  if (s.people_led === false) v += 0.25; // room for people-led creative, our strength
  return Math.round(v * 100) / 100;
}

function daysBetween(a: string, b: string): number {
  return Math.round((Date.parse(b) - Date.parse(a)) / 86_400_000);
}

export function pitchesInWeek(list: Prospect[], today: string): number {
  return list.filter(
    (p) =>
      p.pitched_on &&
      daysBetween(p.pitched_on, today) >= 0 &&
      daysBetween(p.pitched_on, today) < 7,
  ).length;
}

export function nextToPitch(list: Prospect[], today: string): Prospect[] {
  const room = Math.max(
    0,
    MAX_NEW_PITCHES_PER_WEEK - pitchesInWeek(list, today),
  );
  return list
    .filter((p) => p.status === 'qualified' || p.status === 'spec_in_progress')
    .sort((a, b) => score(b) - score(a))
    .slice(0, room);
}

export function followUpsDue(list: Prospect[], today: string): Prospect[] {
  return list.filter(
    (p) =>
      p.status === 'pitched' &&
      p.pitched_on &&
      !p.followed_up_on &&
      daysBetween(p.pitched_on, today) >= FOLLOW_UP_AFTER_DAYS,
  );
}

export function loadProspects(file = PROSPECTS_FILE): Prospect[] {
  return JSON.parse(readFileSync(file, 'utf8')).prospects as Prospect[];
}
