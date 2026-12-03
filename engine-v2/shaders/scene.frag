#version 330
// FREQ engine test: raymarched stone tunnel + vertical shaft, volumetric light column,
// lone figure in the beam, ignitable gold rings. Output: HDR colour (rgb) + view depth (a).
in vec2 uv;
out vec4 fragColor;

uniform vec2  res;
uniform float time;      // local seconds
uniform vec3  camPos;
uniform vec3  camFwd;
uniform vec3  camUp;
uniform float fovY;      // radians
uniform float kick, bass, vocal, air;
uniform float beamI;     // beam intensity
uniform float headTilt;
uniform float flash;     // 0..1 whiteout from above
uniform float ringT[14]; // local ignition time per ring (big = not yet)
uniform float jitter;    // per-subframe seed

const float R = 4.6;       // shaft radius
const float PI = 3.14159265;

// ---------- noise ----------
float h31(vec3 p){ p = fract(p*0.1031); p += dot(p, p.yzx+33.33); return fract((p.x+p.y)*p.z); }
float h21(vec2 p){ vec3 q = fract(vec3(p.xyx)*0.1031); q += dot(q, q.yzx+33.33); return fract((q.x+q.y)*q.z); }
float vnoise(vec3 p){
  vec3 i = floor(p), f = fract(p); f = f*f*(3.0-2.0*f);
  return mix(mix(mix(h31(i),h31(i+vec3(1,0,0)),f.x), mix(h31(i+vec3(0,1,0)),h31(i+vec3(1,1,0)),f.x), f.y),
             mix(mix(h31(i+vec3(0,0,1)),h31(i+vec3(1,0,1)),f.x), mix(h31(i+vec3(0,1,1)),h31(i+vec3(1,1,1)),f.x), f.y), f.z);
}
float fbm3(vec3 p){ float s=0.0,a=0.5; for(int i=0;i<3;i++){ s+=a*vnoise(p); p=p*2.03+vec3(1.7,9.2,3.1); a*=0.5;} return s; }
float fbm5(vec3 p){ float s=0.0,a=0.5; for(int i=0;i<5;i++){ s+=a*vnoise(p); p=p*2.03+vec3(1.7,9.2,3.1); a*=0.5;} return s; }

// ---------- sdf helpers ----------
float smin(float a, float b, float k){ float h = clamp(0.5+0.5*(b-a)/k,0.0,1.0); return mix(b,a,h)-k*h*(1.0-h); }
float sdCapsule(vec3 p, vec3 a, vec3 b, float r){ vec3 pa=p-a, ba=b-a; float h=clamp(dot(pa,ba)/dot(ba,ba),0.0,1.0); return length(pa-ba*h)-r; }
float sdEllipsoid(vec3 p, vec3 r){ float k0=length(p/r); float k1=length(p/(r*r)); return k0*(k0-1.0)/k1; }

// masonry: returns groove depth (0 in block, 1 in mortar) for 2D coords
float bricks(vec2 q, vec2 size){
  vec2 c = q/size; c.x += 0.5*floor(c.y);
  vec2 f = fract(c) - 0.5; vec2 d = (0.5 - abs(f))*size;
  float m = min(d.x, d.y);
  return 1.0 - smoothstep(0.015, 0.05, m);
}

// --- figure (seen from behind, faces -z), stands at origin ---
float sdFigure(vec3 p, out float skin){
  skin = 0.0;
  float d = 1e3;
  // legs
  d = min(d, sdCapsule(p, vec3(-0.11,0.92,0.0), vec3(-0.13,0.07,0.02), 0.078));
  d = min(d, sdCapsule(p, vec3( 0.11,0.92,0.0), vec3( 0.13,0.07,-0.01), 0.078));
  // torso + shoulders (heavy jacket)
  float t = sdCapsule(p, vec3(0.0,0.98,0.0), vec3(0.0,1.36,0.0), 0.175);
  t = smin(t, sdCapsule(p, vec3(-0.2,1.40,0.0), vec3(0.2,1.40,0.0), 0.085), 0.08);
  d = smin(d, t, 0.06);
  // arms hanging, slightly away from body
  d = smin(d, sdCapsule(p, vec3(-0.25,1.38,0.0), vec3(-0.30,0.88,0.03), 0.058), 0.04);
  d = smin(d, sdCapsule(p, vec3( 0.25,1.38,0.0), vec3( 0.30,0.88,0.03), 0.058), 0.04);
  // neck + head, head tilts back (looks up) around the neck base
  vec3 q = p - vec3(0.0,1.50,0.0);
  float c = cos(headTilt), s = sin(headTilt);
  q.yz = mat2(c,-s,s,c)*q.yz;
  float neck = sdCapsule(q, vec3(0.0,0.0,0.0), vec3(0.0,0.09,0.0), 0.052);
  float head = sdEllipsoid(q - vec3(0.0,0.19,-0.01), vec3(0.092,0.115,0.104));
  float hd = smin(neck, head, 0.03);
  // hands
  float hands = min(length(p-vec3(-0.305,0.84,0.035))-0.05, length(p-vec3(0.305,0.84,0.035))-0.05);
  float sk = min(hd, hands);
  skin = step(sk, d + 0.002);
  return smin(d, sk, 0.025);
}

// ring index helper
const float RING0 = 6.0, RINGS = 3.0;
int ringIndex(float y){ return int(floor((y - RING0 + RINGS*0.5)/RINGS)); }

// material ids: 0 stone, 1 ring, 2 figure cloth, 3 skin, 4 floor
float map(vec3 p, out float mat){
  mat = 0.0;
  // tunnel along +z with an arched roof
  float cross_ = min(max(abs(p.x)-1.75, abs(p.y-1.2)-1.2), length(p.xy-vec2(0.0,2.4))-1.75);
  float tun = max(cross_, abs(p.z-30.0)-30.0);
  float sh  = max(length(p.xz)-R, -p.y);
  float inner = smin(tun, sh, 0.35);
  float d = -inner;
  // masonry + grit on the walls
  float rr = length(p.xz);
  vec2 bq = (rr > R-0.6) ? vec2(atan(p.z,p.x)*R, p.y) : vec2(p.z + p.x, p.y);
  float g = bricks(bq, vec2(0.9,0.42));
  d += 0.045*g + 0.07*(fbm3(p*1.7)-0.5);
  // floor
  float fl = p.y + 0.02*(fbm3(p*2.3)-0.5);
  if (fl < d){ d = fl; mat = 4.0; }
  // gold ring ledges up the shaft
  if (p.y > RING0-2.0 && p.y < RING0 + RINGS*13.0 + 2.0){
    float yq = mod(p.y - RING0 + RINGS*0.5, RINGS) - RINGS*0.5;
    float ledge = length(vec2(rr - (R-0.05), yq*1.6)) - 0.24;
    if (ledge < d){ d = ledge; mat = 1.0; }
  }
  // figure (bounded)
  if (length(p - vec3(0.0,0.9,0.0)) < 1.4){
    float sk; float f = sdFigure(p, sk);
    if (f < d){ d = f; mat = (sk > 0.5) ? 3.0 : 2.0; }
  }
  return d;
}
float mapD(vec3 p){ float m; return map(p,m); }

vec3 calcNormal(vec3 p){
  const vec2 e = vec2(0.0015, -0.0015);
  return normalize(e.xyy*mapD(p+e.xyy) + e.yyx*mapD(p+e.yyx) + e.yxy*mapD(p+e.yxy) + e.xxx*mapD(p+e.xxx));
}
float calcAO(vec3 p, vec3 n){
  float o = 0.0, sc = 1.0;
  for(int i=0;i<4;i++){ float h = 0.03 + 0.12*float(i); o += (h - mapD(p+n*h))*sc; sc *= 0.75; }
  return clamp(1.0 - 2.2*o, 0.0, 1.0);
}

// gold vein network on stone (FREQ callback), sharp thin ridges
float veins(vec3 p){
  float n = fbm3(p*0.55 + vec3(0.0, 0.0, 3.0));
  float r = 1.0 - smoothstep(0.0, 0.010, abs(n - 0.5));
  float n2 = fbm3(p*1.3 + 7.0);
  r += 0.5*(1.0 - smoothstep(0.0, 0.006, abs(n2 - 0.5)));
  float cluster = smoothstep(0.48, 0.62, fbm3(p*0.18 + vec3(4.0,1.0,2.0)));
  return r*cluster;
}

// beam column mask (light falls from the open top along the shaft axis)
float beamMask(vec3 p){
  float r = length(p.xz);
  float rb = 1.15 + 0.12*bass;
  float m = 1.0 - smoothstep(rb*0.45, rb, r);
  // faint streaks drifting down
  float st = vnoise(vec3(p.x*3.0, p.y*0.25 + time*0.6, p.z*3.0));
  m *= 0.65 + 0.55*st;
  return m * step(-0.1, p.y);
}

float ringGlow(int k){
  if (k < 0 || k > 13) return 0.0;
  float dt = time - ringT[k];
  if (dt < 0.0) return 0.0;
  return 2.6*exp(-dt*5.0) + 0.55;   // strike, then held ember
}

vec3 GOLD = vec3(1.0, 0.62, 0.22);
vec3 BEAM = vec3(1.0, 0.80, 0.55);

void main(){
  vec2 frag = uv*res;
  vec2 ndc = (frag - 0.5*res)/res.y;
  vec3 right = normalize(cross(camFwd, camUp));
  vec3 up = cross(right, camFwd);
  float f = 1.0/tan(fovY*0.5);
  vec3 rd = normalize(ndc.x*right + ndc.y*up + f*0.5*camFwd);
  vec3 ro = camPos;

  // primary march
  float t = 0.02, mat = 0.0; bool hit = false;
  for(int i=0;i<140;i++){
    vec3 p = ro + rd*t;
    float m; float d = map(p, m);
    if (d < 0.0015*t){ hit = true; mat = m; break; }
    t += d*0.85;
    if (t > 140.0) break;
  }
  float tEnd = hit ? t : 140.0;

  vec3 col = vec3(0.0);
  vec3 tealAmb = vec3(0.10, 0.16, 0.20);
  if (hit){
    vec3 p = ro + rd*t;
    vec3 n = calcNormal(p);
    float ao = calcAO(p, n);
    float rr = length(p.xz);
    vec3 alb = vec3(0.16, 0.145, 0.13) * (0.75 + 0.5*fbm3(p*3.1));
    float rough = 0.85;
    if (mat == 2.0){ alb = vec3(0.035, 0.035, 0.04); }
    if (mat == 3.0){ alb = vec3(0.30, 0.165, 0.095); rough = 0.5; }   // warm brown skin
    if (mat == 4.0){ alb = vec3(0.09, 0.085, 0.08)*(0.7+0.6*fbm3(p*1.1)); rough = 0.35; }
    if (mat == 1.0){ alb = vec3(0.22, 0.17, 0.11); }

    // 1) beam light from above, on things standing in the column
    float bm = beamMask(p + vec3(0.0, 0.0, 0.0));
    float figShadow = (mat == 4.0) ? smoothstep(0.18, 0.42, length(p.xz - vec2(0.0, 0.02))) : 1.0;
    vec3 L = vec3(0.0, 1.0, 0.0);
    float ndl = max(dot(n, L), 0.0);
    col += alb * BEAM * beamI * bm * ndl * 2.2 * figShadow;
    // rim on the figure (light wraps from above/behind)
    if (mat >= 2.0 && mat <= 3.0){
      float rim = pow(1.0 - max(dot(n, -rd), 0.0), 3.0) * (0.4 + 0.6*max(n.y, 0.0));
      col += BEAM * rim * beamI * 0.9 * (mat == 3.0 ? 1.2 : 0.7);
    }
    // 2) bounce from the column onto shaft walls (light coming off the axis)
    vec3 toAxis = normalize(vec3(-p.x, 0.0, -p.z) + 1e-4);
    float bounce = max(dot(n, toAxis), 0.0) * smoothstep(R+0.5, R-1.0, rr) * exp(-0.03*max(p.y - 0.0, 0.0));
    col += alb * BEAM * beamI * bounce * 0.22;
    // 3) spill into the tunnel from the shaft opening
    vec3 lp = vec3(0.0, 1.6, 0.0);
    vec3 lv = lp - p; float ld = length(lv); lv /= ld;
    float spill = max(dot(n, lv), 0.0) / (1.0 + 0.09*ld*ld);
    col += alb * BEAM * beamI * spill * 1.6 * step(0.0, p.z - 0.5*R);
    // 4) cool ambient, never full black
    col += alb * tealAmb * (0.25 + 0.75*max(n.y*0.5+0.5, 0.0)) * ao * 0.35;
    col *= mix(1.0, ao, 0.85);

    // floor sheen: wet stone catches the column
    if (mat == 4.0){
      vec3 rdr = reflect(rd, n);
      float spec = pow(max(dot(rdr, normalize(vec3(-p.x, 6.0, -p.z))), 0.0), 18.0);
      col += BEAM * spec * beamI * 0.35 * smoothstep(9.0, 1.0, length(p.xz)) * figShadow;
    }

    // gold veins awaken with the voice; brighter near the shaft
    if (mat == 0.0 || mat == 4.0){
      float v = veins(p);
      float near = exp(-0.06*max(length(p - vec3(0.0, p.y, 0.0)) - 2.0, 0.0)) * exp(-0.025*max(p.z, 0.0));
      float drive = 0.06 + 0.55*vocal + 0.45*kick;
      float camFade = smoothstep(1.5, 5.0, length(p - camPos));
      col += GOLD * v * drive * near * camFade * 1.3;
    }
    // rings: strike gold on their "up"
    if (mat == 1.0){
      int k = ringIndex(p.y);
      float gl = ringGlow(k);
      float carve = 0.55 + 0.45*sin(atan(p.z, p.x)*24.0);
      col += GOLD * gl * (0.6 + 0.4*carve) * (0.5 + 0.5*max(-dot(n, normalize(vec3(p.x,0.0,p.z))), 0.0)) * 1.6;
      col += alb * tealAmb * 0.3;
    }
  } else {
    // open sky at the top of the shaft
    float up = max(rd.y, 0.0);
    col = mix(vec3(0.02), BEAM*3.0, smoothstep(0.80, 0.99, up)) * beamI;
  }

  // ---------- volumetric fog + light column (jittered march) ----------
  float maxT = min(tEnd, 90.0);
  const int VS = 40;
  float dt = maxT/float(VS);
  float j = h21(frag + jitter*91.7);
  vec3 scat = vec3(0.0); float trans = 1.0;
  for(int i=0;i<VS;i++){
    float s = (float(i) + j)*dt;
    vec3 p = ro + rd*s;
    float dens = 0.032*(0.45 + 0.9*fbm3(p*0.33 + vec3(0.0, -time*0.25, time*0.12)));
    dens *= (1.0 + 0.6*kick);
    float bm = beamMask(p);
    float rr = length(p.xz);
    float inShaft = smoothstep(R+0.3, R-0.5, rr);
    vec3 li = BEAM*beamI*(bm*2.0) + BEAM*beamI*0.03*inShaft;
    // tunnel glow toward the opening
    li += BEAM*beamI*0.12*exp(-0.16*max(p.z, 0.0))*step(0.0, p.z);
    li += tealAmb*0.10;
    scat += trans*dens*li*dt;
    trans *= exp(-dens*dt*0.55);
  }
  col = col*trans + scat;

  // whiteout from above for the last "up!"
  col += BEAM*flash*3.5*(0.6 + 0.4*max(rd.y, 0.0));

  fragColor = vec4(col, hit ? dot(rd*t, camFwd) : 140.0);
}
