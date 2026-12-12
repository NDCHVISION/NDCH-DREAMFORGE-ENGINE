import { test } from 'node:test';
import assert from 'node:assert/strict';
import { clipGradeFilter, resolveClipGrade } from './lib/clip-grade.ts';
import { buildAssDocument, parseSubtitleStyle } from './lib/ass-subtitles.ts';

test('clip_grade validates and builds filters', () => {
  assert.equal(resolveClipGrade(undefined, 5).size, 0);
  assert.throws(() => resolveClipGrade({ '6': { temperature: 0 } }, 5), /out of range/);
  assert.throws(() => resolveClipGrade({ '1': { temperature: 2 } }, 5), /temperature/);
  assert.throws(() => resolveClipGrade({ '1': { tint: 1 } }, 5), /unknown/);
  const g = resolveClipGrade({ '1': { temperature: -0.5, saturation: 0.9 }, '5': { temperature: 0.3 } }, 5);
  assert.equal(clipGradeFilter(g.get(1)), 'colorbalance=rm=-0.04:bm=0.04:rh=-0.03:bh=0.03,eq=saturation=0.9');
  assert.equal(clipGradeFilter(g.get(5)), 'colorbalance=rm=0.024:bm=-0.024:rh=0.018:bh=-0.018');
  assert.equal(clipGradeFilter(g.get(2)), '');
});

test('contact_shadow backing gives readable captions a charcoal shadow', () => {
  const plain = buildAssDocument([], parseSubtitleStyle({}, 'readable'));
  assert.match(plain, /Style: Reel,.*,&H96000000,-1,.*,1,4,0,2,/);
  const shadow = buildAssDocument([], parseSubtitleStyle({ backing: 'contact_shadow' }, 'readable'));
  assert.match(shadow, /Style: Reel,.*,&H401A1B1C,-1,.*,1,4,2,2,/);
});

test('finishing options: look, echo, grain, sharpen, vignette', () => {
  assert.throws(() => resolveClipGrade({ '1': { look: 'teal' } }, 5), /ndch_gold/);
  assert.throws(() => resolveClipGrade({ '1': { echo: 2 } }, 5), /echo must be 0 to 1/);
  assert.throws(() => resolveClipGrade({ '1': { echo_top: 0.5 } }, 5), /needs echo/);
  assert.throws(() => resolveClipGrade({ '1': { echo: 1, echo_top: 0.1 } }, 5), /echo_top/);
  assert.throws(() => resolveClipGrade({ '1': { vignette: 1 } }, 5), /vignette/);
  const g = resolveClipGrade({ '1': { look: 'ndch_gold', grain: 0.7, sharpen: 0.3, vignette: true }, '2': { echo: 1, echo_top: 0.5 }, '3': { echo: 0.8 } }, 5);
  const f1 = clipGradeFilter(g.get(1));
  assert.ok(f1.startsWith('eq=contrast=1.14'));
  assert.ok(f1.endsWith('unsharp=5:5:0.3,noise=alls=7:allf=t,vignette=angle=PI/5'));
  const f2 = clipGradeFilter(g.get(2));
  assert.match(f2, /^split=2\[ebase\]\[efx\];/);
  assert.match(f2, /a='255\*clip\(\(0\.5\*H-Y\)/);
  assert.match(f2, /overlay=0:0,format=yuv420p$/);
  const f3 = clipGradeFilter(g.get(3));
  assert.match(f3, /^split=3\[eo\]/);
  assert.match(f3, /all_opacity=0\.4\[et\]/);
  assert.match(f3, /lagfun=decay=0\.93$/);
});

test('radial echo: zoomed about the horizon, masked to the sky', () => {
  assert.throws(() => resolveClipGrade({ '1': { echo: 1, echo_mode: 'spiral' } }, 5), /echo_mode/);
  assert.throws(() => resolveClipGrade({ '1': { echo_mode: 'radial' } }, 5), /need echo/);
  assert.throws(() => resolveClipGrade({ '1': { echo: 1, echo_center: 0.3 } }, 5), /needs echo_mode "radial"/);
  assert.throws(() => resolveClipGrade({ '1': { echo: 1, echo_mode: 'radial', echo_center: 1 } }, 5), /echo_center/);
  const g = resolveClipGrade({ '2': { echo: 1, echo_mode: 'radial', echo_center: 0.283 } }, 5);
  const f = clipGradeFilter(g.get(2));
  assert.match(f, /crop=w=iw\/1\.05:h=ih\/1\.05:x=\(iw-ow\)\/2:y=0\.283\*\(ih-oh\)/);
  assert.match(f, /scale2ref=w=iw:h=ih/);
  assert.match(f, /blend=all_mode=screen:all_opacity=0\.5\[rt\]/);
  assert.match(f, /a='255\*clip\(\(0\.28\*H-Y\)\/\(0\.055\*H\)/);
});

test('exposure and contrast trim the finished grade', () => {
  assert.throws(() => resolveClipGrade({ '1': { exposure: 0.8 } }, 5), /exposure/);
  assert.throws(() => resolveClipGrade({ '1': { contrast: 1.5 } }, 5), /contrast/);
  const f = clipGradeFilter(resolveClipGrade({ '2': { look: 'ndch_gold', exposure: 0.3, contrast: 0.9 } }, 5).get(2));
  assert.match(f, /colorbalance=.*,eq=contrast=0\.9:gamma=1\.36:brightness=0\.01/);
  assert.equal(clipGradeFilter(resolveClipGrade({ '2': { exposure: 0 } }, 5).get(2)), '');
});
