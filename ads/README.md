# Brand-ad prospecting

How the spec-ad service finds who to pitch. The rule: pitch brands that already pay for
video ads, with a spec made for them. Win on the work, never on price.

## Why this way

Brands running ads right now have budget, an ad account and a constant need for new
creative (ads wear out). The Meta Ad Library is public and free, and shows every brand's
active ads. So the list of buyers is already out there; the job is picking well and
showing them something better than what they run.

What this lane does not do: mass DMs or calls, scraped contact lists, or offers to
undercut a brand's current agency. Bulk outreach gets the NDCH accounts limited and,
for calls and texts, runs into US telemarketing law. A cheap offer draws the clients who
leave for the next cheaper one.

## The loop

1. **Spot.** Add a brand to `ads/prospects.json` as `idea`. Good sources: brands seen in
   your own feed, brands next to ones already pitched, DTC categories that fit the NDCH
   look (apparel, grooming, outdoor, fitness, tools).
2. **Check the Ad Library.** Open `ad_library_url` (built by `adLibraryUrl()` in
   `lib/ads-prospects.ts`). Record `signals`: date checked, number of active ads, share
   that are video, how long the oldest active ad has run, whether their ads feature
   people. Then set `qualified` or `passed`.
   - Strong target: 10+ active ads, mostly video, an ad running 30+ days (it works, so
     they keep paying for it).
   - Extra point: their ads are product-only. People-led creative is where this service
     stands out.
3. **Angle.** Watch their top running ads. Write one line in `angle`: what their ads miss
   and what the spec will do instead.
4. **Spec.** Make the spec with the full hub toolset (camera prompts, directing skills,
   iteration directives). Standing spec-ad rules still apply: people on screen, hands
   hidden by framing or staging, no invented facilities or machinery for the brand.
   Status `spec_in_progress`.
5. **Pitch.** Send to a public brand inbox or a named marketing/creative role. Short note,
   the spec link, one sentence on what it would do for their ads. Record `pitched_on`,
   `channel`, `spec_cuts`. Status `pitched`.
6. **Follow up once,** 6 days later (`followUpsDue()`), then leave it. Record
   `followed_up_on`.
7. **Close out** as `replied`, `won` or `lost`. Real-brand specs stay private; the public
   portfolio uses the fictional-brand versions.

## Limits (enforced in code)

- `MAX_NEW_PITCHES_PER_WEEK = 5`. `nextToPitch()` ranks qualified brands by `score()` and
  returns only what fits this week.
- Any record at `pitched` or later must list at least one spec cut.
- One record per brand.

## Using it

Ask Claude: "who's next to pitch?" or "any follow-ups due?". It loads
`ads/prospects.json` and runs `nextToPitch()` / `followUpsDue()` with today's date.
After a pitch, update the brand's record in a PR so the log stays the proof of work.
