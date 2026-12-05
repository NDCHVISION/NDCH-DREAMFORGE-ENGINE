#version 330
// FREQ engine v2: the seeker. Raymarched stone tunnel + shaft, volumetric light column,
// a jointed hooded figure driven by rig.py, a spiral stair of light, ignitable gold rings.
// Output: HDR colour (rgb) + view depth (a).
in vec2 uv;
out vec4 fragColor;

uniform vec2  res;
uniform float time;
uniform vec3  camPos, camFwd, camUp;
uniform float fovY;
uniform float kick, bass, vocal, air;
uniform float beamI;
uniform float flash;
uniform float ringT[14];
uniform vec4  stairP[14];   // xyz centre, w = yaw
uniform float stairG[14];   // emission (0 = not there yet)
uniform float jitter;

// skeleton (world space)
uniform vec3 jPel, jChest, jNeck, jHead, hR, hU, hF;
uniform vec3 jHipL, jHipR, jKneeL, jKneeR, jAnkL, jAnkR, jToeL, jToeR;
uniform vec3 jShL, jShR, jElL, jElR, jHaL, jHaR;
uniform vec3 bR, bF, bU;     // body frame (bU = spine)
uniform vec3 jHem;           // lagged coat hem centre
uniform vec3 hoodO, hoodR, hoodU, hoodF;
uniform vec3 figC;           // bounding centre
uniform float flutter;
uniform float faceShade;     // face rule (#279): 1 = the face inside the hood stays in shadow (no lit face)
uniform float hoodK;         // 0 = up, 1 = down (collapsed onto the back)       // coat flutter amount

const float R = 4.6;
const float PI = 3.14159265;
const vec3 LDIR = normalize(vec3(0.15, 1.0, 0.22));   // light falls from the open top, slightly raked

// ---------- noise ----------
float h31(vec3 p){ p = fract(p*0.1031); p += dot(p, p.yzx+33.33); return fract((p.x+p.y)*p.z); }
float h21(vec2 p){ vec3 q = fract(vec3(p.xyx)*0.1031); q += dot(q, q.yzx+33.33); return fract((q.x+q.y)*q.z); }
float vnoise(vec3 p){
  vec3 i = floor(p), f = fract(p); f = f*f*(3.0-2.0*f);
  return mix(mix(mix(h31(i),h31(i+vec3(1,0,0)),f.x), mix(h31(i+vec3(0,1,0)),h31(i+vec3(1,1,0)),f.x), f.y),
             mix(mix(h31(i+vec3(0,0,1)),h31(i+vec3(1,0,1)),f.x), mix(h31(i+vec3(0,1,1)),h31(i+vec3(1,1,1)),f.x), f.y), f.z);
}
float fbm3(vec3 p){ float s=0.0,a=0.5; for(int i=0;i<3;i++){ s+=a*vnoise(p); p=p*2.03+vec3(1.7,9.2,3.1); a*=0.5;} return s; }

// ---------- sdf helpers ----------
float smin(float a, float b, float k){ float h = clamp(0.5+0.5*(b-a)/k,0.0,1.0); return mix(b,a,h)-k*h*(1.0-h); }
float smax(float a, float b, float k){ return -smin(-a,-b,k); }
float sdCapsule(vec3 p, vec3 a, vec3 b, float r){ vec3 pa=p-a, ba=b-a; float h=clamp(dot(pa,ba)/dot(ba,ba),0.0,1.0); return length(pa-ba*h)-r; }
float sdRCone(vec3 p, vec3 a, vec3 b, float ra, float rb){
  vec3 pa=p-a, ba=b-a; float h=clamp(dot(pa,ba)/dot(ba,ba),0.0,1.0); return length(pa-ba*h)-mix(ra,rb,h);
}
float sdEllipsoid(vec3 p, vec3 r){ float k0=length(p/r); float k1=length(p/(r*r)); return k0*(k0-1.0)/k1; }
float sdBox(vec3 p, vec3 b, float r){ vec3 q = abs(p)-b+r; return length(max(q,0.0))+min(max(q.x,max(q.y,q.z)),0.0)-r; }

float bricks(vec2 q, vec2 size){
  vec2 c = q/size; c.x += 0.5*floor(c.y);
  vec2 f = fract(c) - 0.5; vec2 d = (0.5 - abs(f))*size;
  float m = min(d.x, d.y);
  return 1.0 - smoothstep(0.015, 0.05, m);
}

// ================= the seeker =================
// material ids: 2 coat, 3 skin, 5 gold trim, 6 trousers/boots, 7 hair
float sdHead(vec3 p, out float m){
  vec3 q = vec3(dot(p-jHead,hR), dot(p-jHead,hU), dot(p-jHead,hF));   // x right, y up, z forward
  vec3 qa = vec3(abs(q.x), q.y, q.z);                                   // mirrored for paired features
  // cranium + face mass
  float skull = sdEllipsoid(q - vec3(0.0, 0.014, -0.016), vec3(0.068, 0.095, 0.090));
  float jaw = sdEllipsoid(q - vec3(0.0, -0.052, 0.020), vec3(0.046, 0.050, 0.060));
  float h = smin(skull, jaw, 0.035);
  // mandible: a clean line from the jaw angle to the chin
  float mand = sdRCone(qa, vec3(0.050,-0.068,-0.012), vec3(0.018,-0.098,0.062), 0.011, 0.009);
  h = smin(h, mand, 0.012);
  float chin = sdEllipsoid(q - vec3(0.0, -0.093, 0.066), vec3(0.026, 0.017, 0.018));
  h = smin(h, chin, 0.012);
  // high cheekbones over a softer cheek
  float zyg = sdEllipsoid(qa - vec3(0.044,-0.002,0.046), vec3(0.017,0.011,0.019));
  h = smin(h, zyg, 0.020);
  float malar = sdEllipsoid(qa - vec3(0.031,-0.011,0.060), vec3(0.015,0.013,0.015));
  h = smin(h, malar, 0.022);
  float bucc = sdEllipsoid(qa - vec3(0.033,-0.038,0.040), vec3(0.013,0.015,0.016));
  h = smin(h, bucc, 0.020);
  float brow = sdEllipsoid(qa - vec3(0.025, 0.026, 0.071), vec3(0.024, 0.008, 0.012));
  h = smin(h, brow, 0.022);
  // eyes: set in a shallow socket, almond opening with a slight upward tilt, thin lids
  vec3 eC = vec3(0.030, 0.008, 0.0728);
  float socket = sdEllipsoid(qa - vec3(0.030, 0.008, 0.086), vec3(0.0135, 0.0075, 0.008));
  h = smax(h, -socket, 0.008);
  float eye = length(qa - eC) - 0.0120;
  vec2 ed2 = vec2(qa.x - eC.x, qa.y - eC.y);
  float ey = ed2.y - 0.10*ed2.x;
  float lw = clamp(1.0 - pow(ed2.x/0.0128, 2.0), 0.0, 1.0);
  float apt = max(ey - (0.0043*lw - 0.0004), (-0.0040*lw + 0.0004) - ey);   // <0 inside the opening
  float lid = max(length(qa - eC) - 0.0131, -apt*0.6);
  h = smin(h, lid, 0.0055);
  float crease = sdEllipsoid(qa - vec3(0.030, 0.0185, 0.0825), vec3(0.013, 0.0014, 0.004));
  h = smax(h, -crease, 0.0018);
  // nose: narrow bridge that blends into the brow, defined tip, natural width at the base
  float bridge = sdRCone(q, vec3(0.0,0.016,0.082), vec3(0.0,-0.013,0.095), 0.0052, 0.0082);
  float tip = sdEllipsoid(q - vec3(0.0,-0.0170,0.0980), vec3(0.0084,0.0074,0.0084));
  float alae = sdEllipsoid(qa - vec3(0.0112,-0.024,0.088), vec3(0.0074,0.0066,0.0078));
  float nose = smin(smin(bridge, tip, 0.009), alae, 0.009);
  h = smin(h, nose, 0.012);
  float nostril = sdEllipsoid(qa - vec3(0.0075,-0.0285,0.0935), vec3(0.0042,0.0020,0.0040));
  h = smax(h, -nostril, 0.002);
  float fold = sdRCone(qa, vec3(0.020,-0.025,0.085), vec3(0.026,-0.056,0.076), 0.0016, 0.0012);
  h = smax(h, -fold, 0.006);
  float phil = sdEllipsoid(q - vec3(0.0,-0.036,0.0915), vec3(0.0033,0.0060,0.0035));
  h = smax(h, -phil, 0.003);
  // full lips with a cupid's bow and soft corners
  float lipU = sdEllipsoid(q - vec3(0.0,-0.0462,0.0840), vec3(0.0200,0.0052,0.0098));
  float bow = sdEllipsoid(qa - vec3(0.0045,-0.0425,0.0885), vec3(0.0055,0.0030,0.0038));
  lipU = smin(lipU, bow, 0.003);
  float lipL = sdEllipsoid(q - vec3(0.0,-0.0556,0.0828), vec3(0.0195,0.0080,0.0114));
  h = smin(h, lipU, 0.0075);
  h = smin(h, lipL, 0.0040);
  float seam = sdEllipsoid(q - vec3(0.0,-0.0505,0.0930), vec3(0.0200,0.0007,0.0050));
  h = smax(h, -seam, 0.0010);
  float corner = length(qa - vec3(0.0215,-0.0505,0.0785)) - 0.0028;
  h = smax(h, -corner, 0.003);
  float ears = sdEllipsoid(qa - vec3(0.069,-0.004,-0.012), vec3(0.0085,0.025,0.016));
  h = smin(h, ears, 0.008);
  // full, groomed beard: a clean squared cheek line running into the sideburn, a moustache that connects
  // at the mouth corners, dense along the jaw and chin, lips kept clear. Built as a shell clipped by a region
  // so every edge stays a true distance (crisp lines, no marching artefacts).
  float cheekLn = (q.y - (0.004 - (q.z - 0.024)*1.05))*0.69;          // <0 below the cheek line
  float region = max(cheekLn, 0.005 - q.z);                             // in front of the ear
  float stache = max(max(q.y - (-0.0335 - 0.0085*pow(qa.x/0.025, 2.0)), qa.x - 0.0265), 0.058 - q.z);
  region = min(region, stache);
  float lipClear = min(sdEllipsoid(q - vec3(0.0,-0.0462,0.0880), vec3(0.0215,0.0058,0.0120)),
                       sdEllipsoid(q - vec3(0.0,-0.0556,0.0870), vec3(0.0205,0.0082,0.0130)));
  region = max(region, -lipClear);
  region = max(region, -(q.y + 0.118));                                 // neckline
  float bfz = vnoise(q*1300.0);
  float thick = 0.0024 + 0.0016*smoothstep(-0.060, -0.098, q.y) + 0.0006*smoothstep(0.0, -0.03, cheekLn);
  float taper = mix(0.35, 1.0, smoothstep(0.0, 0.004, -region));
  float beard = max(h - thick*taper - 0.0010*bfz, region);
  // stud in the left lobe
  float stud = length(q - vec3(-0.0742, -0.0235, -0.0050)) - 0.0017;
  // close-cut hair with waves rippling out from the crown
  vec3 ho = q - vec3(0.0, 0.016, -0.018);
  float hair = sdEllipsoid(ho - vec3(0.0,0.0,-0.002), vec3(0.0735, 0.0995, 0.0945));
  // square line-up: a straight front edge, sharp 90-degree temple corners, straight temple edges,
  // and squared sideburns in front of the ears. Plain max() keeps every corner crisp.
  float front = max(q.y - 0.051, 0.044 - q.z);          // below the front line and ahead of the temple line
  float burn  = max(q.y - 0.021, 0.022 - q.z);          // below the temple corner: only a sideburn strip stays
  float skinR = min(front, burn);
  vec3 eo = qa - vec3(0.066, -0.006, -0.010);           // clear the hair around the ear
  float earCut = length(eo/vec3(0.020, 0.030, 0.022)) - 1.0;
  float cutB = -(q.y + 0.004 - 0.05*clamp(-q.z*8.0, 0.0, 1.0));
  float cuts = max(max(-skinR, cutB), -earCut*0.02);
  hair = max(hair, cuts);
  float edgeFade = smoothstep(0.0, 0.0035, -cuts);
  vec3 cdir = normalize(vec3(0.0, 0.80, -0.60));
  vec3 vv = normalize(ho);
  float ang = acos(clamp(dot(vv, cdir), -1.0, 1.0));
  vec3 ax1 = vec3(1.0, 0.0, 0.0), ax2 = normalize(cross(cdir, ax1));
  float phi = atan(dot(vv, ax2), dot(vv, ax1));
  float rr = ang*0.085 + 0.0016*sin(phi*12.0 + ang*10.0) + 0.0006*sin(phi*29.0 - ang*6.0);
  float ridge = 0.5 + 0.5*sin(6.2832*rr/0.0056);
  ridge = ridge*ridge*(3.0 - 2.0*ridge);
  hair -= 0.0006*ridge*smoothstep(0.004, 0.02, ang*0.085)*edgeFade;
  hair += 0.0003*vnoise(q*700.0)*edgeFade;
  m = 3.0;
  float d = h;
  if (beard < d){ d = beard; m = 10.0; }
  if (stud < d){ d = stud; m = 11.0; }
  if (hair < d){ d = hair; m = 7.0; }
  if (eye < d){ d = eye; m = 9.0; }
  return d;
}

#ifdef SOV
// Sovereign cowl: roomy, a brim pulled forward over the brow, and a peak at the top-back that breaks the
// head's outline into a point (reads as a hooded man at thumbnail size, not an egg)
float sdHood(vec3 p, out float trim){
  vec3 q = vec3(dot(p-hoodO,hoodR), dot(p-hoodO,hoodU), dot(p-hoodO,hoodF));
  float k = hoodK;
  vec3 rad = vec3(0.120 + 0.02*k, 0.150*(1.0 - 0.45*k), 0.150*(1.0 - 0.45*k));
  vec3 qq = q - vec3(0.0, 0.012 - 0.03*k, -0.020);
  qq.z -= 0.045*smoothstep(0.0, 0.12, q.y)*smoothstep(-0.02, 0.10, q.z)*(1.0 - k);   // brim overhang
  qq.x *= 1.0 - 0.32*smoothstep(0.02, -0.14, q.y);                                   // flares onto the shoulders
  float e = sdEllipsoid(qq, rad);
  vec3 tA = vec3(0.0, 0.06, -0.05), tB = vec3(0.0, 0.150 - 0.11*k, -0.215 + 0.07*k);
  e = smin(e, sdRCone(q, tA, tB, 0.088, 0.012), 0.050);                               // soft crown point, leaning back
  float shell = abs(e) - 0.012;
  float cut = sdEllipsoid(q - vec3(0.0, -0.050, 0.165), vec3(0.078, 0.118, 0.100));
  float d = max(shell, -cut);
  float bottom = q.y + 0.12 + 0.13*smoothstep(0.0, -0.13, q.z);
  d = max(d, -bottom);
  d += 0.003*sin(atan(q.x, -q.z)*4.0 + q.y*10.0)*smoothstep(-0.02, -0.12, q.z);
  trim = 0.0;
  return d;
}
// Sovereign mantle: a heavy cloak from the shoulders to the hem, open at the front. It carries the shoulder
// line out past the arms and falls in a few large folds that swing with the coat.
float sdMantle(vec3 p){
  // upper part: the cloak lies over the shoulders and upper arms, so it follows their real slope
  vec3 yoke = jNeck - bU*0.035;                             // cloth rests on the trapezius, then slopes to the shoulder caps
  float up = min(sdCapsule(p, yoke, jShL - bU*0.012, 0.072), sdCapsule(p, yoke, jShR - bU*0.012, 0.072));
  up = smin(up, sdCapsule(p, jShL, mix(jShL, jElL, 0.75), 0.078), 0.05);
  up = smin(up, sdCapsule(p, jShR, mix(jShR, jElR, 0.75), 0.078), 0.05);
  vec3 cq = p - (jChest - bU*0.03);
  up = smin(up, sdEllipsoid(vec3(dot(cq,bR), dot(cq,bU), dot(cq,bF)), vec3(0.175, 0.160, 0.130)), 0.06);
  // lower part: the fall from the shoulder blades to the hem, a little wider at the hem, a few big folds
  vec3 top = jNeck - bU*0.010;
  vec3 ax = jHem - top; float L = length(ax); ax /= L;
  vec3 rr = normalize(bR - ax*dot(bR, ax));
  vec3 ff = normalize(bF - ax*dot(bF, ax));
  vec3 d = p - top;
  float y = dot(d, ax), x = dot(d, rr), z = dot(d, ff);
  float Lm = L*0.98;
  float h = clamp(y/Lm, 0.0, 1.0);
  float ang = atan(x, z);                                   // 0 = straight ahead
  float sw = (0.6 + 1.6*flutter)*time*0.35;
  float rad = 0.080 + 0.125*smoothstep(0.0, 0.17, h) + 0.120*h;   // slopes off the neck like a cape, wider at the hem
  rad += (0.030 + 0.014*flutter)*h*h*sin(ang*3.0 + 1.3 + sw) + 0.010*h*sin(ang*5.0 + 0.4 - sw*0.7);
  rad += 0.008*h*vnoise(vec3(ang*2.0, h*3.0, time*0.5));
  float lo = length(vec2(x, z/0.72)) - rad;
  lo = max(lo, max(0.03 - y, y - Lm));
  float body = smin(up, lo, 0.09);
  float shell = abs(body) - 0.012;
  float rq = length(vec2(x, z));
  float gap = (0.40 + 0.32*h) - abs(ang);                   // > 0 inside the front opening
  gap -= 0.25*(1.0 - smoothstep(0.03, 0.10, y));           // closed across the collarbone line (smooth, no step)
  return max(shell, min(gap*rq, 0.25))*0.75;
}
#else
float sdHood(vec3 p, out float trim){
  vec3 q = vec3(dot(p-hoodO,hoodR), dot(p-hoodO,hoodU), dot(p-hoodO,hoodF));
  // cowl that hugs the skull, overhangs the brow, falls wide onto the shoulders;
  // once pushed back it collapses into a soft fold on the upper back
  float k = hoodK;
  vec3 rad = vec3(0.112 + 0.02*k, 0.138*(1.0 - 0.45*k), 0.140*(1.0 - 0.45*k));
  vec3 qq = q - vec3(0.0, 0.016 - 0.03*k, -0.012);
  qq.y -= 0.03*smoothstep(0.0, -0.14, q.z)*smoothstep(0.0, 0.14, q.y)*(1.0 - k);  // gentle point at the back
  qq.x *= 1.0 - 0.25*smoothstep(0.02, -0.12, q.y);                                  // widen toward the shoulders
  float e = sdEllipsoid(qq, rad);
  float shell = abs(e) - 0.011;
  float cut = sdEllipsoid(q - vec3(0.0, -0.045, 0.150), vec3(0.082, 0.125, 0.100));
  float d = max(shell, -cut);
  float bottom = q.y + 0.11 + 0.12*smoothstep(0.0, -0.13, q.z);
  d = max(d, -bottom);
  d += 0.004*sin(atan(q.x, -q.z)*5.0 + q.y*14.0)*smoothstep(-0.02, -0.12, q.z);
  trim = 0.0;
  return d;
}
#endif

float sdSkirt(vec3 p){
  vec3 waist = jPel + bU*0.07;
  vec3 ax = jHem - waist;
  float L = length(ax); ax /= L;
  vec3 rr = normalize(bR - ax*dot(bR, ax));
  vec3 ff = cross(ax, rr);
  vec3 d = p - waist;
  float y = dot(d, ax);
  float x = dot(d, rr), z = dot(d, ff);
  float h = clamp(y/L, 0.0, 1.0);
  float ang = atan(z, x);
  // flare + drape folds, more at the hem
  float rad = mix(0.165, 0.275, h*h*0.6 + h*0.4);
  rad += (0.010 + 0.014*flutter)*h*sin(ang*7.0 + time*(2.0+3.0*flutter) + h*3.0);
  rad += 0.010*h*vnoise(vec3(ang*3.0, h*6.0, time*0.9));
  float rq = length(vec2(x/1.13, z/0.88));
  float side = rq - rad;
  float caps = max(-y - 0.02, y - L);
  return max(side, caps) * 0.85;
}

// a relaxed hand: palm, four fingers in two curled segments, and a thumb
float sdHand(vec3 p, vec3 wrist, vec3 a){
  float bbox = length(p - (wrist + a*0.08)) - 0.13;
  if (bbox > 0.02) return bbox + 0.01;
  float side = sign(dot(wrist - jChest, bR) + 1e-4);
  vec3 pn = -bR*side; pn = normalize(pn - a*dot(pn, a));            // palm faces the body
  vec3 tf = normalize(cross(a, pn)); if (dot(tf, bF) < 0.0) tf = -tf;  // thumb side faces forward
  vec3 l = p - wrist; vec3 hl = vec3(dot(l, tf), dot(l, a), dot(l, pn));
  float palm = sdEllipsoid(hl - vec3(0.0, 0.048, 0.0), vec3(0.040, 0.045, 0.015));
  palm = smin(palm, sdCapsule(hl, vec3(0.0, 0.0, 0.0), vec3(0.0, 0.03, 0.0), 0.026), 0.02);
  float d = palm;
  for (int i = 0; i < 4; i++){
    float fi = float(i);
    float off = 0.022 - fi*0.0148;
    float len = (i == 0) ? 0.92 : (i == 1 ? 1.0 : (i == 2 ? 0.95 : 0.78));
    float curl = 0.35 + 0.10*fi;
    vec3 k = vec3(off, 0.086 - abs(fi - 1.3)*0.004, -0.002);
    vec3 m1 = k + vec3(off*0.08, 0.030*len, 0.010 + 0.012*curl);
    vec3 t1 = m1 + vec3(off*0.06, 0.020*len*(1.0 - curl*0.4), 0.010 + 0.022*curl);
    float r = 0.0082 - fi*0.0004;
    float f = min(sdRCone(hl, k, m1, r, r*0.92), sdRCone(hl, m1, t1, r*0.92, r*0.78));
    d = smin(d, f, 0.006);
  }
  vec3 tb = vec3(0.034, 0.030, 0.006);
  vec3 tm = tb + vec3(0.016, 0.026, 0.012);
  vec3 tt = tm + vec3(0.002, 0.020, 0.012);
  float th = min(sdRCone(hl, tb, tm, 0.012, 0.0095), sdRCone(hl, tm, tt, 0.0095, 0.0080));
  d = smin(d, th, 0.012);
  return d;
}

float sdFigure(vec3 p, out float m){
  m = 2.0;
  float bb = length(p - figC) - 1.15;
  if (bb > 0.25) return bb;
  // legs + boots
  float legs = min(sdRCone(p, jHipL, jKneeL, 0.078, 0.062), sdRCone(p, jHipR, jKneeR, 0.078, 0.062));
  legs = min(legs, min(sdRCone(p, jKneeL, jAnkL, 0.060, 0.050), sdRCone(p, jKneeR, jAnkR, 0.060, 0.050)));
  float boots = min(sdRCone(p, jAnkL, jToeL, 0.052, 0.042), sdRCone(p, jAnkR, jToeR, 0.052, 0.042));
  legs = smin(legs, boots, 0.03);
  // coat: torso, shoulders, collar, skirt, sleeves
#ifdef SOV
  float torso = sdRCone(p, jPel + bU*0.02, jChest - bU*0.04, 0.116, 0.150);          // narrow waist, broad chest
  vec3 cq = p - (jChest - bU*0.03);
  float chestE = sdEllipsoid(vec3(dot(cq,bR), dot(cq,bU), dot(cq,bF)), vec3(0.150, 0.140, 0.104));
  torso = smin(torso, chestE, 0.04);
  torso = smin(torso, sdCapsule(p, jShL, jShR, 0.050), 0.045);                         // a clean shoulder line
#else
  float torso = sdRCone(p, jPel + bU*0.02, jChest - bU*0.04, 0.140, 0.150);
  vec3 cq = p - (jChest - bU*0.05);
  float chestE = sdEllipsoid(vec3(dot(cq,bR), dot(cq,bU), dot(cq,bF)), vec3(0.158, 0.165, 0.118));
  torso = smin(torso, chestE, 0.06);
  torso = smin(torso, sdCapsule(p, jShL, jShR, 0.058), 0.09);
#endif
  torso = smin(torso, sdRCone(p, jChest, jNeck + bU*0.02, 0.12, 0.075), 0.05);
  float coat = smin(torso, sdSkirt(p), 0.05);
  // open V collar: the coat parts at the throat to show the chest and the chain
  vec3 nq = p - jNeck;
  vec3 bq = vec3(dot(nq, bR), dot(nq, bU), dot(nq, bF));
  float vcut = max(max(abs(bq.x) - (bq.y + 0.165)*0.36, -(bq.y + 0.165)), 0.015 - bq.z);
  coat = smax(coat, -vcut, 0.006);
  float sleeves = min(sdRCone(p, jShL, jElL, 0.060, 0.052), sdRCone(p, jShR, jElR, 0.060, 0.052));
  vec3 wL = jHaL + normalize(jElL - jHaL)*0.06, wR = jHaR + normalize(jElR - jHaR)*0.06;
  sleeves = min(sleeves, min(sdRCone(p, jElL, wL, 0.056, 0.050), sdRCone(p, jElR, wR, 0.056, 0.050)));
  coat = smin(coat, sleeves, 0.035);
#ifdef SOV
  coat = min(coat, sdMantle(p));
#endif
  // hands
  vec3 dL = normalize(jHaL - jElL), dR = normalize(jHaR - jElR);
  float hands = min(sdHand(p, wL - dL*0.006, dL), sdHand(p, wR - dR*0.006, dR));
  // neck + head
  float neck = sdCapsule(p, jNeck - bU*0.03, jHead - hU*0.06, 0.054);
  vec3 cq2 = p - (jChest - bU*0.01 + bF*0.004);
  float chestS = sdEllipsoid(vec3(dot(cq2,bR), dot(cq2,bU), dot(cq2,bF)), vec3(0.115, 0.150, 0.098));
  neck = smin(neck, chestS, 0.04);
  // thin gold chain: a loop round the neck, tilted so it hangs lower at the front
  vec3 cc = jNeck - bU*0.050 + bF*0.006;
  vec3 ca = normalize(bU*0.80 + bF*0.60);
  vec3 cx = bR, cz = normalize(cross(cx, ca));
  vec3 cl = p - cc; vec2 cpl = vec2(dot(cl, cx)/1.0, dot(cl, cz)/1.08);
  float chain = length(vec2(length(cpl) - 0.071, dot(cl, ca))) - 0.0012;
  float hm; float head = sdHead(p, hm);
  float skin = smin(neck, head, 0.02);
  // hood
  float trim; float hood = sdHood(p, trim);

  float d = legs; m = 6.0;
  if (coat < d){ d = smin(d, coat, 0.02); m = 2.0; }
  float hoodD = smin(coat, hood, 0.06);
  if (hoodD < d){ d = hoodD; m = (trim > 0.5 && hood < coat + 0.01) ? 5.0 : 2.0; }
  // gold edge along the hem
  if (m == 2.0){
    vec3 waist = jPel + bU*0.07; vec3 ax = normalize(jHem - waist);
    float yy = dot(p - waist, ax); float L = length(jHem - waist);
    if (yy > L - 0.034 && yy < L - 0.010) m = 5.0;
  }
  if (hands < d){ d = smin(d, hands, 0.012); m = 3.0; }
  if (skin < d){ d = skin; m = hm; }
  if (chain < d){ d = chain; m = 12.0; }
  return d;
}

// ---------- stairs of light ----------
float sdStairs(vec3 p, out float gl){
  float d = 1e3; gl = 0.0;
  for (int i = 0; i < 14; i++){
    if (stairG[i] < 0.01) continue;
    vec4 s = stairP[i];
    float dy = abs(p.y - s.y);
    if (dy > 0.6){ d = min(d, dy - 0.05); continue; }
    vec3 q = p - s.xyz;
    float c = cos(s.w), sn = sin(s.w);
    // local: x right, z forward (yaw convention of rig.basis)
    vec3 l = vec3(c*q.x - sn*q.z, q.y, -sn*q.x - c*q.z);
    float b = sdBox(l, vec3(0.165, 0.016, 0.135), 0.012);
    // materialise: grows in from the centre
    b += (1.0 - clamp(stairG[i]*1.8, 0.0, 1.0))*0.12;
    if (b < d){ d = b; gl = stairG[i]; }
  }
  return d;
}

vec3 stairLocal(vec3 p, out float gl){
  float best = 1e3; vec3 lb = vec3(0.0); gl = 0.0;
  for (int i = 0; i < 14; i++){
    if (stairG[i] < 0.01) continue;
    vec4 s = stairP[i];
    vec3 q = p - s.xyz;
    float c = cos(s.w), sn = sin(s.w);
    vec3 l = vec3(c*q.x - sn*q.z, q.y, -sn*q.x - c*q.z);
    float b = sdBox(l, vec3(0.165, 0.016, 0.135), 0.012);
    if (b < best){ best = b; lb = l; gl = stairG[i]; }
  }
  return lb;
}

const float RING0 = 4.6, RINGS = 0.75;
int ringIndex(float y){ return int(floor((y - RING0 + RINGS*0.5)/RINGS)); }

// material ids: 0 stone, 1 ring, 2 coat, 3 skin, 4 floor, 5 gold trim, 6 trousers, 7 hair, 8 stair
float map(vec3 p, out float mat){
  mat = 0.0;
  float cross_ = min(max(abs(p.x)-1.75, abs(p.y-1.2)-1.2), length(p.xy-vec2(0.0,2.4))-1.75);
  float tun = max(cross_, abs(p.z-30.0)-30.0);
  float sh  = max(length(p.xz)-R, -p.y);
  float inner = smin(tun, sh, 0.35);
  float d = -inner;
#ifdef SOV
  d = max(d, p.y - 19.0);        // the tower wall ends under the lantern; above it is open night (no far noise islands)
#endif
  float rr = length(p.xz);
  vec2 bq = (rr > R-0.6) ? vec2(atan(p.z,p.x)*R, p.y) : vec2(p.z + p.x, p.y);
  float g = bricks(bq, vec2(0.9,0.42));
  d += 0.045*g + 0.07*(fbm3(p*1.7)-0.5);
  float fl = p.y + 0.02*(fbm3(p*2.3)-0.5);
  if (fl < d){ d = fl; mat = 4.0; }
  if (p.y > RING0-1.0 && p.y < RING0 + RINGS*13.0 + 1.0 && rr > R-1.0){
    float yq = mod(p.y - RING0 + RINGS*0.5, RINGS) - RINGS*0.5;
    float ledge = length(vec2(rr - (R-0.04), yq*1.4)) - 0.10;
    if (ledge < d){ d = ledge; mat = 1.0; }
  }
  float fm; float f = sdFigure(p, fm);
  if (f < d){ d = f; mat = fm; }
  float sg; float st = sdStairs(p, sg);
#ifdef DBG_NOSTAIR
  st = 1e5;
#endif
  if (st < d){ d = st; mat = 8.0; }
  return d;
}
float mapD(vec3 p){ float m; return map(p,m); }

// occluders for the beam: figure + stairs only
float occ(vec3 p){ float m, g; return min(sdFigure(p, m), sdStairs(p, g) + 0.01); }
float softShadow(vec3 p){
  float res_ = 1.0, t = 0.02;
  for (int i = 0; i < 22; i++){
    float h = occ(p + LDIR*t);
    res_ = min(res_, 9.0*h/t);
    t += clamp(h, 0.02, 0.25);
    if (res_ < 0.01 || t > 4.0) break;
  }
  return clamp(res_, 0.0, 1.0);
}

vec3 calcNormal(vec3 p){
  const vec2 e = vec2(0.0012, -0.0012);
  return normalize(e.xyy*mapD(p+e.xyy) + e.yyx*mapD(p+e.yyx) + e.yxy*mapD(p+e.yxy) + e.xxx*mapD(p+e.xxx));
}
float calcAO(vec3 p, vec3 n){
  float o = 0.0, sc = 1.0;
  for(int i=0;i<4;i++){ float h = 0.02 + 0.09*float(i); o += (h - mapD(p+n*h))*sc; sc *= 0.75; }
  return clamp(1.0 - 2.4*o, 0.0, 1.0);
}

float veins(vec3 p){
  float n = fbm3(p*0.55 + vec3(0.0, 0.0, 3.0));
  float r = 1.0 - smoothstep(0.0, 0.010, abs(n - 0.5));
  float n2 = fbm3(p*1.3 + 7.0);
  r += 0.5*(1.0 - smoothstep(0.0, 0.006, abs(n2 - 0.5)));
  float cluster = smoothstep(0.48, 0.62, fbm3(p*0.18 + vec3(4.0,1.0,2.0)));
  return r*cluster;
}

float beamMask(vec3 p){
  float r = length(p.xz - LDIR.xz/LDIR.y*p.y*0.0);
  float rb = 1.45 + 0.12*bass;
  float m = 1.0 - smoothstep(rb*0.55, rb, r);
  float st = vnoise(vec3(p.x*3.0, p.y*0.25 + time*0.6, p.z*3.0));
  m *= 0.65 + 0.55*st;
  return m * step(-0.1, p.y);
}

// cheap analytic shadow of the figure inside the fog (a dark core under the body)
float figFogShadow(vec3 p){
  vec3 a = jPel - bU*0.5, b = jHead + hU*0.1;
  // project along the light onto the figure's axis
  vec3 pa = p - a, ba = b - a;
  float h = clamp(dot(pa,ba)/dot(ba,ba), 0.0, 1.0);
  vec3 c = a + ba*h;
  vec3 v = p - c;
  vec3 perp = v - LDIR*dot(v, LDIR);
  float below = step(dot(v, LDIR), 0.0);
  return 1.0 - below*(1.0 - smoothstep(0.12, 0.30, length(perp)))*0.85;
}

float ringGlow(int k){
  if (k < 0 || k > 13) return 0.0;
  float dt = time - ringT[k];
  if (dt < 0.0) return 0.0;
  return 2.6*exp(-dt*5.0) + 0.35;
}

#ifdef SOV
// Sovereign (REALMS 002): gold only where the lamp lands, violet night everywhere else
vec3 GOLD = vec3(1.0, 0.60, 0.20);
vec3 BEAM = vec3(1.0, 0.76, 0.44);
vec3 STAIRC = vec3(1.0, 0.70, 0.34);
vec3 VIOLET = vec3(0.085, 0.050, 0.150);
#else
vec3 GOLD = vec3(1.0, 0.62, 0.22);
vec3 BEAM = vec3(1.0, 0.80, 0.55);
vec3 STAIRC = vec3(1.0, 0.74, 0.40);
#endif

vec3 stairLight(vec3 p, vec3 n){
  vec3 acc = vec3(0.0);
  for (int i = 0; i < 14; i++){
    if (stairG[i] < 0.01) continue;
    vec3 lv = stairP[i].xyz - p;
    float d2 = dot(lv, lv);
    if (d2 > 9.0) continue;
    lv *= inversesqrt(d2);
    acc += STAIRC*stairG[i]*max(dot(n, lv)*0.8+0.2, 0.0)/(1.0 + 14.0*d2);
  }
  return acc;
}

void main(){
  vec2 frag = uv*res;
  vec2 ndc = (frag - 0.5*res)/res.y;
  vec3 right = normalize(cross(camFwd, camUp));
  vec3 up = cross(right, camFwd);
  float f = 1.0/tan(fovY*0.5);
  vec3 rd = normalize(ndc.x*right + ndc.y*up + f*0.5*camFwd);
  vec3 ro = camPos;

  float t = 0.02, mat = 0.0; bool hit = false;
  for(int i=0;i<170;i++){
    vec3 p = ro + rd*t;
    float m; float d = map(p, m);
    if (d < 0.0008*t + 0.0002){ hit = true; mat = m; break; }
    t += d*0.85;
    if (t > 140.0) break;
  }
  float tEnd = hit ? t : 140.0;

  vec3 col = vec3(0.0);
#ifdef SOV
  vec3 tealAmb = VIOLET*1.35;
#else
  vec3 tealAmb = vec3(0.10, 0.16, 0.20);
#endif
  if (hit){
    vec3 p = ro + rd*t;
    vec3 n = calcNormal(p);
    float ao = calcAO(p, n);
    float rr = length(p.xz);
    vec3 v = -rd;
    bool fig = (mat == 2.0 || mat == 3.0 || mat == 5.0 || mat == 6.0 || mat == 7.0 || mat == 9.0 || mat >= 10.0);
    vec3 alb = vec3(0.105, 0.098, 0.090) * (0.65 + 0.7*fbm3(p*3.1));
    if (mat == 2.0){                                                                    // charcoal wool
#ifdef LOOK3
      alb = vec3(0.046, 0.046, 0.052)*(0.94 + 0.12*vnoise(p*90.0));
#else
      alb = vec3(0.050, 0.046, 0.044)*(0.85 + 0.3*vnoise(p*90.0));
#endif
      // twill weave: fine diagonal ribs in the normal
      float tw = sin((dot(p, bR) + dot(p, bU))*1900.0 + 3.0*vnoise(p*300.0));
      n = normalize(n + (bR - bU)*0.06*tw);
      // soft folds and creases at the bends
#ifdef SOV
      // long vertical drape folds (smooth gradient, no blocky cells)
      vec3 fp = vec3(p.x*9.0, p.y*2.2, p.z*9.0); float f0 = fbm3(fp);
      vec3 fg = vec3(fbm3(fp + vec3(0.12,0,0)) - f0, 0.0, fbm3(fp + vec3(0,0,0.12)) - f0)*4.0;
      n = normalize(n - (fg - n*dot(fg, n))*0.55);
#else
      vec3 fp = p*16.0; float f0 = vnoise(fp);
      vec3 fg = vec3(vnoise(fp + vec3(0.6,0,0)) - f0, vnoise(fp + vec3(0,0.6,0)) - f0, vnoise(fp + vec3(0,0,0.6)) - f0);
#ifdef LOOK3
      n = normalize(n - (fg - n*dot(fg, n))*0.28);          // v3: smooth cloth, no blotches
#else
      n = normalize(n - (fg - n*dot(fg, n))*0.9);
#endif
#endif
      // front placket seam and three horn buttons below the open collar
      vec3 cb0 = p - jNeck; vec3 cb = vec3(dot(cb0,bR), dot(cb0,bU), dot(cb0,bF));
      float front = step(0.0, cb.z)*smoothstep(-0.155, -0.175, cb.y)*smoothstep(-0.95, -0.85, cb.y);
      float seamL = smoothstep(0.0035, 0.0008, abs(cb.x - 0.006))*front;
      alb *= 1.0 - 0.55*seamL;
      float stitch = smoothstep(0.0012, 0.0003, abs(cb.x + 0.010))*step(0.5, fract(cb.y*180.0))*front;
      alb += vec3(0.020, 0.017, 0.014)*stitch;
      for (int bi = 0; bi < 3; bi++){
        float by = -0.215 - 0.105*float(bi);
        float bd = length(vec2(cb.x + 0.018, cb.y - by));
        float btn = smoothstep(0.0095, 0.0080, bd)*step(0.0, cb.z);
        alb = mix(alb, vec3(0.030, 0.022, 0.016), btn);
        alb += vec3(0.05, 0.035, 0.02)*smoothstep(0.0020, 0.0, abs(bd - 0.0075))*step(0.0, cb.z);
        n = normalize(mix(n, normalize(n + (vec3(cb.x + 0.018, cb.y - by, 0.0).x*bR + (cb.y - by)*bU)*40.0), btn*0.5));
      }
    }
    if (mat == 0.0){                                                                    // stone: per-block tone, soot, chips
      float rr0 = length(p.xz);
      vec2 bq0 = (rr0 > R-0.6) ? vec2(atan(p.z,p.x)*R, p.y) : vec2(p.z + p.x, p.y);
      vec2 c0 = bq0/vec2(0.9, 0.42); c0.x += 0.5*floor(c0.y);
      vec2 bid = floor(c0); vec2 bf = fract(c0) - 0.5;
      alb *= 0.74 + 0.52*h21(bid*1.37 + 3.1);
      alb *= mix(vec3(1.0), vec3(1.07, 0.97, 0.88), step(0.72, h21(bid + 7.7)));
      float streak = vnoise(vec3(bq0.x*6.0, bq0.y*0.30, 2.0))*0.7 + 0.3*vnoise(vec3(bq0.x*21.0, bq0.y*0.8, 5.0));
      alb *= 1.0 - 0.40*smoothstep(0.50, 0.85, streak);
      float corner = length(max(abs(bf)*vec2(0.9, 0.42) - vec2(0.40, 0.17), 0.0));
      float chip = smoothstep(0.012, 0.030, corner)*step(0.55, h21(bid + 11.0));
      alb *= 1.0 - 0.35*chip;
      vec3 gp = p*45.0; float g0 = vnoise(gp);
      vec3 gg = vec3(vnoise(gp + vec3(0.5,0,0)) - g0, vnoise(gp + vec3(0,0.5,0)) - g0, vnoise(gp + vec3(0,0,0.5)) - g0);
#ifdef SOV
      n = normalize(n - (gg - n*dot(gg, n))*0.5*smoothstep(30.0, 10.0, t));   // grain fades with distance: no aliasing squiggles far up the shaft
#else
      n = normalize(n - (gg - n*dot(gg, n))*0.5);
#endif
    }
#ifdef SOV
    if (mat == 0.0 || mat == 4.0) alb *= vec3(0.70, 0.68, 0.92);
#endif
    if (mat == 6.0){ alb = vec3(0.028, 0.027, 0.028); }
    vec3 fq = vec3(dot(p-jHead,hR), dot(p-jHead,hU), dot(p-jHead,hF));   // head-local point
    float onFace = (mat == 3.0 || mat == 9.0) ? smoothstep(0.16, 0.12, length(fq)) : 0.0;
    float cav = 1.0;
    float hairM = 0.0;
    if (mat == 3.0){
      alb = vec3(0.118, 0.072, 0.054);                                                  // deep brown skin
      vec3 fa = vec3(abs(fq.x), fq.y, fq.z);
      // melanin varies: darker round the eyes, forehead edge and jaw; warmer on nose and cheeks
      float peri = exp(-pow(length((fa - vec3(0.029,0.006,0.078))/vec3(0.024,0.018,0.02)), 2.0));
      float warm = exp(-pow(length((fa - vec3(0.034,-0.020,0.066))/vec3(0.022,0.02,0.02)), 2.0))
                 + exp(-pow(length((fq - vec3(0.0,-0.018,0.096))/vec3(0.012,0.016,0.012)), 2.0));
      float lipM = exp(-pow(length((fq - vec3(0.0,-0.050,0.088))/vec3(0.021,0.0115,0.013)), 2.0));
      alb *= mix(1.0, 0.84, onFace*peri);
      alb = mix(alb, alb*vec3(1.12, 0.92, 0.86), onFace*warm*0.8);
      alb = mix(alb, vec3(0.085, 0.042, 0.040), onFace*lipM*0.85);
      alb *= 0.90 + 0.20*vnoise(p*140.0) ;
      // groomed eyebrows painted as hair over the brow: tapered arch with strand texture
      float bx = fa.x - 0.028;
      float arch = 0.0268 + 0.0018*(1.0 - pow(bx/0.021, 2.0)) - 0.0016*clamp(bx/0.021, 0.0, 1.0);
      float bw = 0.0036 - 0.0014*clamp(bx/0.021, 0.0, 1.0);
      float brM = smoothstep(1.0, 0.6, abs(fa.y - arch)/bw) * smoothstep(0.0225, 0.018, abs(bx + 0.001)) * step(0.06, fq.z);
      brM *= 0.75 + 0.25*vnoise(vec3(bx*1400.0 - fa.y*600.0, fa.y*260.0, 0.0));
      alb = mix(alb, vec3(0.012, 0.009, 0.008), clamp(brM*onFace*1.15, 0.0, 1.0));
      hairM = clamp(brM*onFace*1.15, 0.0, 1.0);
      // shaved shadow just under the line-up and above the beard line: crisp, close-cut edges
      float fl = max(fq.y - 0.051, 0.044 - fq.z);
      float shave = smoothstep(-0.0030, -0.0002, fl)*step(fl, 0.0)*step(0.040, fq.y);
      float sideB = smoothstep(-0.0035, -0.0003, max(fq.y - 0.021, 0.022 - fq.z))*step(max(fq.y - 0.021, 0.022 - fq.z), 0.0)*step(fq.y, 0.021)*step(fq.z, 0.030);
      float cheekD = (fq.y - (0.004 - (fq.z - 0.024)*1.05))*0.69;
      float stub = smoothstep(0.0030, 0.0004, cheekD)*step(0.0, cheekD)*step(0.005, fq.z);
      alb *= 1.0 - 0.45*max(max(shave, sideB), stub)*onFace;                                             // blotchy tone
      // pores: bump the normal with fine noise (shading only, no extra marching)
      vec3 pp = p*900.0;
      float b0 = vnoise(pp);
      vec3 g = vec3(vnoise(pp + vec3(1.7,0,0)) - b0, vnoise(pp + vec3(0,1.7,0)) - b0, vnoise(pp + vec3(0,0,1.7)) - b0);
      n = normalize(n - (g - n*dot(g,n))*0.06*onFace);
      // cavity occlusion: creases, nostrils and lid lines go dark like real skin
      float o = 0.0;
      for(int i=1;i<=2;i++){ float hh = 0.0022*float(i); o += (hh - mapD(p + n*hh)) / hh; }
      cav = clamp(1.0 - 0.20*o, 0.6, 1.0);
    }
    if (mat == 7.0){
      alb = vec3(0.016, 0.012, 0.010);
      // tight fade: shorter on the sides, so a little skin tone shows through low on the head
      float fade = smoothstep(0.035, 0.0, fq.y)*smoothstep(0.050, 0.066, abs(fq.x));
      alb = mix(alb, vec3(0.060, 0.038, 0.030), fade*0.55);
    }
    if (mat == 10.0){   // beard: dense coils, slightly warmer at the tips
      float c1 = vnoise(p*2600.0), c2 = vnoise(p*900.0);
      alb = vec3(0.017, 0.013, 0.011)*(0.6 + 0.8*c1) + vec3(0.010, 0.006, 0.004)*c2;
      vec3 pp = p*2200.0; float b0 = vnoise(pp);
      vec3 g = vec3(vnoise(pp + vec3(1.3,0,0)) - b0, vnoise(pp + vec3(0,1.3,0)) - b0, vnoise(pp + vec3(0,0,1.3)) - b0);
      n = normalize(n - (g - n*dot(g,n))*0.35);
    }
    if (mat == 11.0){ alb = vec3(0.60, 0.62, 0.66); }
    if (mat == 12.0){ alb = vec3(0.62, 0.42, 0.14); }
    if (mat == 9.0){
      // sclera, dark brown iris and pupil, read in the eye's own frame
      vec3 ec = vec3(sign(fq.x)*0.030, 0.008, 0.0745);
      vec3 ed = normalize(fq - ec);
      float ir = length(ed.xy);
      alb = vec3(0.20, 0.17, 0.15);
      alb = mix(alb, vec3(0.030, 0.014, 0.007), smoothstep(0.62, 0.55, ir) * step(0.0, ed.z));
      alb = mix(alb, vec3(0.004), smoothstep(0.30, 0.24, ir) * step(0.0, ed.z));
      alb *= smoothstep(-0.004, 0.006, ec.y + 0.010 - fq.y) * 0.6 + 0.4;               // upper lid shadow
    }
    if (mat == 5.0){ alb = vec3(0.55, 0.36, 0.12); }
    if (mat == 4.0){                                                                     // flagstones with grout
      alb = vec3(0.09, 0.085, 0.08)*(0.7+0.6*fbm3(p*1.1));
      vec2 fq2 = p.xz/vec2(0.85, 0.60); fq2.x += 0.5*floor(fq2.y);
      vec2 fid = floor(fq2); vec2 ff = (0.5 - abs(fract(fq2) - 0.5))*vec2(0.85, 0.60);
      float grout = 1.0 - smoothstep(0.004, 0.016, min(ff.x, ff.y) + 0.004*vnoise(p*30.0));
      alb *= (0.76 + 0.48*h21(fid + 1.3))*(1.0 - 0.65*grout);
      n = normalize(n + vec3(h21(fid + 2.1) - 0.5, 0.0, h21(fid + 5.3) - 0.5)*0.05*(1.0 - grout));
      vec3 gp = p*60.0; float g0 = vnoise(gp);
      n = normalize(n + vec3(vnoise(gp + vec3(0.5,0,0)) - g0, 0.0, vnoise(gp + vec3(0,0,0.5)) - g0)*0.4);
    }
    if (mat == 1.0){ alb = vec3(0.22, 0.17, 0.11); }

    float bm = beamMask(p);
    float sh = (bm > 0.02 && (fig || mat == 4.0 || mat == 8.0)) ? softShadow(p + n*0.01) : 1.0;
    float ndl = dot(n, LDIR);
    float diff = (mat == 3.0) ? max((ndl + 0.35)/1.35, 0.0) : max(ndl, 0.0);
    vec3 lightC = BEAM*beamI*bm*sh;
    col += alb*lightC*diff*2.2;
    if (mat == 3.0){
      // subsurface: red bleed at the shadow terminator
      float term = clamp(1.0 - abs(ndl)*2.5, 0.0, 1.0);
      col += vec3(0.30, 0.06, 0.02)*lightC*term*0.35*(1.0 - hairM);
      vec3 hv = normalize(LDIR + v);
      float fres = 0.028 + 0.972*pow(1.0 - max(dot(v,hv),0.0), 5.0);
      float tz = onFace*(0.6 + 0.4*smoothstep(0.0, 0.05, fq.y + 0.03));              // oilier T-zone
      float sp = 0.45*pow(max(dot(n,hv),0.0), 26.0) + 0.9*tz*pow(max(dot(n,hv),0.0), 140.0);
      col += BEAM*lightC*sp*fres*6.0;
    }
    if (fig){
      // rim from the column behind/above + velvet sheen on wool
      float fr = pow(1.0 - max(dot(n, v), 0.0), 3.0);
      float rim = fr*(0.35 + 0.65*max(n.y, 0.0));
#ifdef SOV
      // backlit edge only: a thin rim where the surface turns away and faces the lamp, not a glow all round
      float fr5 = pow(1.0 - max(dot(n, v), 0.0), 5.0);
      float back = smoothstep(-0.2, 0.6, dot(-v, LDIR) + 0.35*max(n.y, 0.0));
      col += BEAM*beamI*fr5*back*(mat == 3.0 ? 0.6 : 2.2)*max(bm, 0.3)*mix(0.5, 1.0, sh)*ao*ao;   // ao: no glowing wire in creases
      col += VIOLET*0.35*fr*(1.0 - back);                       // cool violet edge on the side away from the lamp
#else
      col += BEAM*beamI*rim*(mat == 3.0 ? 0.55 : 0.45)*max(bm, 0.35)*mix(0.4, 1.0, sh);
#ifdef LOOK3
      // v3: crisp gold edge light so the silhouette reads at phone size, cool fill in the shadows
      float fr4 = pow(1.0 - max(dot(n, v), 0.0), 4.0);
      float edge = smoothstep(0.18, 0.55, fr4);
      float toLight = 0.25 + 0.75*max(dot(n, LDIR), 0.0);
      col += GOLD*beamI*edge*toLight*(mat == 2.0 || mat == 6.0 || mat == 5.0 ? 1.1 : 0.45)*max(bm, 0.45);
      col += alb*vec3(0.22, 0.36, 0.60)*0.30*(1.0 - max(ndl, 0.0));
#endif
#endif
      // warm bounce off the lit floor onto the underside (face when looking up)
      float under = max(-n.y, 0.0)*0.8 + 0.08;
#ifdef SOV
      col += alb*vec3(0.9, 0.62, 0.38)*beamI*under*(mat == 3.0 ? 0.30 : 0.08)*smoothstep(3.0, 0.5, p.y);
#else
      col += alb*vec3(0.9, 0.62, 0.38)*beamI*under*(mat == 3.0 ? 0.40 : 0.22)*smoothstep(3.0, 0.5, p.y);
#endif
      if (mat == 3.0 || mat == 9.0 || mat == 10.0){   // soft frontal bounce, as a reflector card would give
#ifdef SOV
        col *= 0.18;   // face stays deep inside the hood (under 2%): the seeker is a silhouette, not a portrait
#endif
        col += alb*vec3(0.95, 0.78, 0.62)*BEAM*beamI*pow(max(dot(n, v), 0.0), 1.5)*0.20;
      }
      if (mat == 7.0){                  // waves catch a sheen along each ridge
        vec3 hv = normalize(LDIR + v);
        float frh = 0.04 + 0.96*pow(1.0 - max(dot(v,hv),0.0), 5.0);
        col += BEAM*lightC*(0.5*pow(max(dot(n,hv),0.0), 28.0) + 0.15*pow(max(dot(n,hv),0.0), 6.0))*(0.3 + frh);
        col += BEAM*beamI*0.05*pow(max(dot(n, v), 0.0), 8.0)*vec3(0.7,0.6,0.5);
      }
      if (mat == 9.0){   // wet eye: catches the stair glow and the lit floor
        vec3 rf = reflect(rd, n);
        col += vec3(1.0,0.85,0.65)*(0.05*smoothstep(0.4,0.95,-rf.y) + 0.30*pow(max(dot(rf, LDIR),0.0), 60.0))*beamI;
        vec3 Lc = normalize(v + camUp*0.35 + cross(camFwd, camUp)*0.15);   // catchlight from the bounce card
        col += vec3(1.0,0.9,0.78)*0.9*pow(max(dot(rf, Lc),0.0), 110.0)*beamI;
      }
      if (mat == 10.0){                 // beard: soft sheen on the outer coils
        vec3 hv = normalize(LDIR + v);
        col += BEAM*lightC*0.45*pow(max(dot(n,hv),0.0), 10.0)*(0.5 + vnoise(p*2600.0));
        col += BEAM*beamI*0.10*pow(1.0 - max(dot(n, v), 0.0), 2.0)*vec3(0.8,0.7,0.6);
      }
      if (mat == 11.0 || mat == 12.0){  // metal: sharp highlights from the column and the stairs
        vec3 hv = normalize(LDIR + v);
        vec3 rf = reflect(rd, n);
        vec3 mc = (mat == 11.0) ? vec3(1.0) : GOLD;
        float link = (mat == 12.0) ? 0.6 + 0.4*abs(sin(dot(p, bR + bF)*2200.0)) : 1.0;
        col += mc*(lightC*pow(max(dot(n,hv),0.0), 60.0)*6.0 + BEAM*beamI*0.25*pow(max(dot(rf, LDIR),0.0), 8.0)
               + stairLight(p, rf)*1.5)*link;
      }
      if (mat == 5.0){
        vec3 hv = normalize(LDIR + v);
        col += GOLD*lightC*pow(max(dot(n,hv),0.0), 24.0)*1.2 + GOLD*0.02;
      }
    }
    // stair light on everything near it
    col += alb*stairLight(p, n)*(fig ? 2.4 : 1.2);
    if (faceShade > 0.0 && (mat == 3.0 || mat == 7.0 || mat == 9.0 || mat == 10.0)){
      // face rule: everything on the head inside the hood falls into the hood's shadow, a dark read with no features
      float onHead = smoothstep(0.24, 0.16, length(p - jHead));
      col *= mix(1.0, 0.04, faceShade*onHead);
    }
    // bounce onto shaft walls
    vec3 toAxis = normalize(vec3(-p.x, 0.0, -p.z) + 1e-4);
    float bounce = max(dot(n, toAxis), 0.0) * smoothstep(R+0.5, R-1.0, rr) * exp(-0.03*max(p.y, 0.0));
    col += alb * BEAM * beamI * bounce * 0.08;
    // spill into the tunnel
    vec3 lp = vec3(0.0, 1.6, 0.0);
    vec3 lv = lp - p; float ld = length(lv); lv /= ld;
    float spill = max(dot(n, lv), 0.0) / (1.0 + 0.09*ld*ld);
#ifdef SOV
    // bounce off the old stone reads cool: the lamp's gold stays in the beam, the tower falls to violet night
    col += alb * mix(BEAM, vec3(0.62, 0.48, 0.95), 0.55) * beamI * spill * (fig ? 0.5 : 0.65) * step(0.0, p.z - 0.5*R);
#else
    col += alb * BEAM * beamI * spill * (fig ? 0.9 : 1.6) * step(0.0, p.z - 0.5*R);
#endif
#ifdef SOV
    col += alb * tealAmb * (0.35 + 0.65*max(n.y*0.5+0.5, 0.0)) * ao * (fig ? 0.9 : 2.4);   // moonlit night fill
#else
    col += alb * tealAmb * (0.25 + 0.75*max(n.y*0.5+0.5, 0.0)) * ao * (fig ? 0.55 : 0.35);
#endif
    col *= mix(1.0, ao, 0.85) * cav;

    if (mat == 4.0){
      vec3 rdr = reflect(rd, n);
      float spec = pow(max(dot(rdr, normalize(vec3(-p.x, 6.0, -p.z))), 0.0), 18.0);
      col += BEAM * spec * beamI * 0.35 * smoothstep(9.0, 1.0, length(p.xz)) * sh;
    }
    if (mat == 0.0 || mat == 4.0){
      float vv = veins(p);
      float near = exp(-0.06*max(rr - 2.0, 0.0)) * exp(-0.025*max(p.z, 0.0));
      float drive = 0.06 + 0.55*vocal + 0.45*kick;
      float camFade = smoothstep(1.5, 5.0, length(p - camPos));
      float vfade = 1.0;
#ifdef SOV
      vfade = smoothstep(2.5, 0.4, p.y);   // gold veins stay on the floor: none up the shaft wall
#endif
      col += GOLD * vv * drive * near * camFade * 1.3 * vfade;
    }
    if (mat == 1.0){
      int k = ringIndex(p.y);
      float gl = ringGlow(k);
      float carve = 0.55 + 0.45*sin(atan(p.z, p.x)*24.0);
      float yqr = mod(p.y - RING0 + RINGS*0.5, RINGS) - RINGS*0.5;
      float arc = atan(p.z, p.x)*R;
      float rivet = smoothstep(0.016, 0.008, length(vec2((fract(arc/0.22) - 0.5)*0.22, yqr*1.4)));
      carve = max(carve*0.8, rivet*1.6);
      col += GOLD * gl * (0.6 + 0.4*carve) * (0.5 + 0.5*max(-dot(n, normalize(vec3(p.x,0.0,p.z))), 0.0)) * 1.6;
      col += alb * tealAmb * 0.3;
    }
    if (mat == 8.0){
      float sg; vec3 l = stairLocal(p, sg);
      float e = max(abs(l.x)/0.165, abs(l.z)/0.135);
      float rim = smoothstep(0.80, 0.98, e) + 0.6*smoothstep(0.004, 0.016, abs(l.y));
#ifdef SOV
      rim *= mix(0.15, 1.0, step(0.0, l.y));        // undersides seen from below stay dark: no gold scribbles up the shaft
#endif
      float fres = pow(1.0 - max(dot(n, v), 0.0), 3.0);
      float inset = smoothstep(0.022, 0.0, abs(e - 0.70))*step(0.0, l.y);                 // engraved inner frame
      float ang8 = atan(l.z, l.x);
      float glyph = smoothstep(0.03, 0.0, abs(e - 0.45))*step(0.5, fract(ang8*3.0/3.14159))*step(0.0, l.y);
      col = col*0.35 + STAIRC*(0.10 + 0.22*sg)*(0.6 + fres) + GOLD*rim*(0.35 + 0.9*sg)
            + GOLD*(inset*0.8 + glyph*0.5)*(0.15 + 0.85*sg);
    }
  } else {
    float upv = max(rd.y, 0.0);
#ifdef SOV
    // night sky over the open shaft: deep violet, a few cold stars
    col = mix(VIOLET*0.10, VIOLET*0.35, upv);
    vec2 suv = rd.xz/max(rd.y, 0.05)*90.0; vec2 sc = floor(suv);
    float star = step(0.9965, h21(sc))*smoothstep(0.22, 0.0, length(fract(suv) - 0.5));
    col += vec3(0.75, 0.70, 1.0)*star*0.6*smoothstep(0.5, 0.9, upv);
#else
    col = mix(vec3(0.02), BEAM*3.0, smoothstep(0.80, 0.99, upv)) * beamI;
#endif
  }
#ifdef SOV
  // the lighthouse lamp that crowns the shaft: a Fresnel lens seen from below, a dark gallery ring
  // around it, a wide halo, and one slow sweep of the beam turning
  vec3 lampG = vec3(0.0);
  {
    const vec3 LC = vec3(0.0, 21.0, 0.0);
    const float RL = 0.55;
    float lt = dot(LC - ro, rd);
    if (lt > 0.0){
      vec3 q = ro + rd*lt - LC;
      float d = length(q);
      float ang = atan(q.z, q.x);
      float seen = (!hit || t > lt) ? 1.0 : 0.0;                    // the lamp itself only where nothing is in front
      float core = smoothstep(RL, RL*0.94, d);
      float lens = 0.55 + 0.45*pow(0.5 + 0.5*cos(d*58.0), 2.0);     // concentric Fresnel prism rings
      float hot = exp(-d*d*28.0);                                    // the bulb behind the lens
      float gallery = smoothstep(0.035, 0.0, abs(d - RL*1.18) - 0.035);  // iron walkway ring around the lantern
      float halo = 0.9*exp(-d*2.2) + 0.18*exp(-d*0.38);
      float sweep = pow(0.5 + 0.5*cos(ang - time*0.55), 16.0)*exp(-d*0.28)*smoothstep(RL, RL*1.8, d);
      vec3 hotC = mix(BEAM, vec3(1.0, 0.95, 0.86), 0.6);
      lampG  = seen*(hotC*(core*lens*2.6 + hot*14.0) + BEAM*(halo*(1.0 - 0.9*gallery)*1.6 + sweep*1.3)*(1.0 - core));
      lampG += (1.0 - seen)*BEAM*(0.22*exp(-d*0.9) + sweep*0.25);  // glare and the sweep still read over the wall
      lampG *= beamI*(1.0 + 0.25*kick);
    }
  }
#endif

  // ---------- volumetric fog + light column ----------
  float maxT = min(tEnd, 90.0);
  const int VS = 40;
  float dt = maxT/float(VS);
  float j = h21(frag + jitter*91.7);
  vec3 scat = vec3(0.0); float trans = 1.0;
  for(int i=0;i<VS;i++){
    float s = (float(i) + j)*dt;
    vec3 p = ro + rd*s;
    float dens = 0.020*(0.45 + 0.9*fbm3(p*0.33 + vec3(0.0, -time*0.25, time*0.12)));
    dens *= mix(1.0, 0.4, smoothstep(2.0, 9.0, p.y));
    dens *= (1.0 + 0.6*kick);
    float bm = beamMask(p)*figFogShadow(p);
    float rr = length(p.xz);
    float inShaft = smoothstep(R+0.3, R-0.5, rr);
#ifdef SOV
    vec3 li = BEAM*beamI*(bm*1.7) + BEAM*beamI*0.006*inShaft;
    li += BEAM*beamI*0.03*exp(-0.22*max(p.z, 0.0))*step(0.0, p.z);
    li += VIOLET*0.30;
#else
    vec3 li = BEAM*beamI*(bm*1.15) + BEAM*beamI*0.012*inShaft;
    li += BEAM*beamI*0.12*exp(-0.16*max(p.z, 0.0))*step(0.0, p.z);
    li += tealAmb*0.10;
#endif
    // stair glow haze
    for (int k = 0; k < 14; k++){
      if (stairG[k] < 0.01) continue;
      vec3 dv = p - stairP[k].xyz;
      li += STAIRC*stairG[k]*0.5/(1.0 + 14.0*dot(dv, dv));
    }
    // fine dust drifting through the beam
    float mote = pow(vnoise(p*55.0 + vec3(0.0, -time*0.35, time*0.2)), 18.0);
#ifdef SOV
    li += BEAM*beamI*bm*mote*9.0*exp(-s*0.15);   // dust only near the lens: far along the column it streaks into gold scribbles
#else
    li += BEAM*beamI*bm*mote*9.0;
#endif
    scat += trans*dens*li*dt;
    trans *= exp(-dens*dt*0.55);
  }
  col = col*trans + scat;
#ifdef SOV
  col += lampG*trans;
#endif

  col += BEAM*flash*3.5*(0.6 + 0.4*max(rd.y, 0.0));
#ifdef SOV
#ifdef NANDEBUG
  if (any(isnan(col)) || any(isinf(col))) col = vec3(50.0, 0.0, 50.0);
#else
  if (any(isnan(col)) || any(isinf(col))) col = vec3(0.0);   // never let one bad sample bloom into a block
#endif
#endif
  fragColor = vec4(col, hit ? dot(rd*t, camFwd) : 140.0);
}
