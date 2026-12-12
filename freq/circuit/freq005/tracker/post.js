// ---------- post: bloom + anime grade, impact frame, speed lines, kaleidoscope ----------
class OutlinedRender extends Pass {
  constructor() { super(); this.needsSwap = false; this.scene = A; this.camera = camA; }
  render(r, writeBuffer, readBuffer) { r.setRenderTarget(this.renderToScreen ? null : readBuffer); r.clear(); if (this.scene === B) r.render(this.scene, this.camera); else outline.render(this.scene, this.camera); } // B: no outlines (OutlineEffect drew a black hull around a light shaft)
}
const composer = new EffectComposer(renderer);
const base = new OutlinedRender(); composer.addPass(base);
// scrub NaN/Inf before bloom: one bad pixel spreads into black blocks through the bloom mips
composer.addPass(new ShaderPass({ uniforms: { tDiffuse: { value: null } },
  vertexShader: `varying vec2 vUv; void main(){ vUv=uv; gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.); }`,
  fragmentShader: `uniform sampler2D tDiffuse; varying vec2 vUv; void main(){ vec4 c = texture2D(tDiffuse, vUv); if (any(isnan(c)) || any(isinf(c))) c = vec4(0.,0.,0.,1.); gl_FragColor = clamp(c, 0., 64.); }` }));
const bloom = new UnrealBloomPass(new THREE.Vector2(W, H), 0.9, 0.55, 0.62); composer.addPass(bloom);
const grade = new ShaderPass({
  uniforms: { tDiffuse: { value: null }, uT: { value: 0 }, uImpact: { value: 0 }, uSpeed: { value: 0 }, uKaleido: { value: 0 }, uWarp: { value: 0 }, uAspect: { value: W / H }, uTint: { value: new THREE.Vector3(1, 1, 1) } },
  vertexShader: `varying vec2 vUv; void main(){ vUv=uv; gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.); }`,
  fragmentShader: `
    uniform sampler2D tDiffuse; uniform float uT, uImpact, uSpeed, uKaleido, uWarp, uAspect; uniform vec3 uTint; varying vec2 vUv;
    float h(vec2 p){ return fract(sin(dot(p, vec2(127.1,311.7)))*43758.5453); }
    vec2 kal(vec2 uv){ vec2 p = uv-.5; p.x*=uAspect; float a = atan(p.y,p.x), r = length(p);
      float seg = 6.2831853/8.; a = mod(a + uT*.15, seg); a = abs(a - seg*.5);
      vec2 q = vec2(cos(a),sin(a))*r; q.x/=uAspect; return q+.5; }
    void main(){
      vec2 uv = vUv;
      // psychedelic warp: twirl that grows with distance from centre, plus a radial ripple pulsing on the beat
      { vec2 q = uv - .5; q.x *= uAspect; float rr = length(q);
        float wm = smoothstep(.1, .38, rr); // the centre (him) stays readable, the world bends
        float ang = wm * (uWarp * 1.1 * rr * sin(uT * .7) + uWarp * .28 * sin(rr * 18. - uT * 5.));
        q = mat2(cos(ang), -sin(ang), sin(ang), cos(ang)) * q; q *= 1. + wm * uWarp * .04 * sin(rr * 30. - uT * 8.);
        q.x /= uAspect; uv = mix(uv, q + .5, step(.001, uWarp)); }
      vec2 p = uv-.5; p.x*=uAspect; float r = length(p);
      // kaleidoscope folds the edges of frame; the centre (the man) stays whole
      float km = uKaleido*smoothstep(.24,.48,r);
      vec2 kuv = mix(uv, kal(uv), km);
      vec3 c = texture2D(tDiffuse, kuv).rgb;
      // chromatic split on impact
      c.r = mix(c.r, texture2D(tDiffuse, kuv+vec2(.006,0)*uImpact).r, uImpact);
      c.b = mix(c.b, texture2D(tDiffuse, kuv-vec2(.006,0)*uImpact).b, uImpact);
      c *= uTint;
      // anime grade: crush blacks, lift gold highlights
      c = pow(c, vec3(1.08)); c = mix(c, c*vec3(1.06,1.0,.92), smoothstep(.45,1.,dot(c,vec3(.3,.59,.11))));
      // radial speed lines (anime impact)
      float ang = atan(p.y,p.x);
      float lines = step(.86, h(vec2(floor(ang*90.), floor(uT*24.)))) * smoothstep(.22,.7,r);
      // impact frame: two-tone ink/cream inversion
      float L = dot(c, vec3(.3,.59,.11));
      vec3 inked = mix(vec3(.96,.93,.84), vec3(.03,.025,.02), step(.32, L));
      c = mix(c, inked, step(.5, uImpact));
      c = mix(c, mix(c, vec3(1.,.9,.65), .85), lines*uSpeed);
      c = mix(c, mix(c, vec3(.02), .9), lines*step(.5,uImpact));
      // vignette + grain
      c *= mix(1., smoothstep(1.05,.35,r), .65);
      c += (h(uv*vec2(W_,H_)+uT)-.5)*.035;
      gl_FragColor = vec4(c,1.);
    }`.replace('W_', W.toFixed(1)).replace('H_', H.toFixed(1)),
});
composer.addPass(grade);
composer.addPass(new OutputPass());
