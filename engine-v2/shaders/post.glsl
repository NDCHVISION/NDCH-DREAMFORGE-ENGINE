// ===== quad.vert
#version 330
in vec2 p; out vec2 uv;
void main(){ uv = p*0.5+0.5; gl_Position = vec4(p,0.0,1.0); }

// ===== copy.frag  (weighted copy, used for subframe accumulation)
#version 330
in vec2 uv; out vec4 o; uniform sampler2D src; uniform float w;
void main(){ o = texture(src, uv)*w; }

// ===== particles.vert
#version 330
in vec4 pp;            // xyz + brightness seed
uniform mat4 viewProj; uniform vec3 camPos; uniform float resY; uniform float fovY;
uniform float focusD; uniform float aperture;
out float vB; out float vDepth; out float vCoc; out float vSize;
void main(){
  vec4 c = viewProj*vec4(pp.xyz,1.0);
  gl_Position = c;
  float d = max(c.w, 0.05);
  vDepth = d;
  float base = 0.035;                                  // ember radius in world units
  float px = base/(d*tan(fovY*0.5))*resY*0.5;
  float coc = aperture*abs(d-focusD)/d*resY*0.5;       // circle of confusion, pixels
  vCoc = coc;
  vSize = max(px, 1.2) + coc;
  gl_PointSize = clamp(vSize*2.0 + 2.0, 2.0, 90.0);
  vB = pp.w;
}

// ===== particles.frag
#version 330
in float vB; in float vDepth; in float vCoc; in float vSize;
out vec4 o;
uniform sampler2D sceneTex; uniform vec2 res; uniform float glow;
void main(){
  vec2 q = gl_PointCoord*2.0-1.0;
  float r = length(q);
  float sceneD = texture(sceneTex, gl_FragCoord.xy/res).a;
  if (vDepth > sceneD + 0.05) discard;                 // hidden behind stone
  float core = vSize - vCoc;
  float soft = smoothstep(1.0, 0.55, r);
  // energy spread over the bokeh disc so out-of-focus embers dim as they grow
  float e = vB*glow*(core*core + 1.0)/(vSize*vSize + 1.0);
  vec3 c = mix(vec3(1.0,0.45,0.12), vec3(1.0,0.82,0.5), vB);
  o = vec4(c*e*soft*3.0, 0.0);
}

// ===== dof.frag
#version 330
in vec2 uv; out vec4 o;
uniform sampler2D src; uniform vec2 res; uniform float focusD; uniform float aperture;
void main(){
  vec4 c0 = texture(src, uv);
  float coc0 = clamp(aperture*abs(c0.a - focusD)/max(c0.a,0.05)*res.y*0.5, 0.0, 22.0);
  vec3 acc = c0.rgb; float wsum = 1.0;
  const float GA = 2.39996323;
  for (int i=1;i<36;i++){
    float r = sqrt(float(i)/36.0)*coc0;
    float a = float(i)*GA;
    vec2 off = vec2(cos(a), sin(a))*r/res;
    vec4 s = texture(src, uv+off);
    float cs = clamp(aperture*abs(s.a - focusD)/max(s.a,0.05)*res.y*0.5, 0.0, 22.0);
    float w = smoothstep(r-1.5, r+0.5, cs + (s.a > c0.a ? coc0 : 0.0));   // don't pull sharp bg into fg
    acc += s.rgb*w; wsum += w;
  }
  o = vec4(acc/wsum, c0.a);
}

// ===== down.frag  (bloom: 13-tap downsample with soft threshold on first pass)
#version 330
in vec2 uv; out vec4 o; uniform sampler2D src; uniform vec2 texel; uniform float thresh;
vec3 th(vec3 c){ float l = max(c.r, max(c.g, c.b)); float k = max(l - thresh, 0.0); k = k*k/(4.0*0.5+1e-4) ; float s = max(k, l - thresh)/max(l,1e-4); return thresh > 0.0 ? c*clamp(s,0.0,1.0) : c; }
void main(){
  vec3 a = texture(src, uv + texel*vec2(-1,-1)).rgb, b = texture(src, uv + texel*vec2(1,-1)).rgb;
  vec3 c = texture(src, uv + texel*vec2(-1,1)).rgb,  d = texture(src, uv + texel*vec2(1,1)).rgb;
  vec3 e = texture(src, uv).rgb;
  vec3 f = texture(src, uv + texel*vec2(-2,0)).rgb, g = texture(src, uv + texel*vec2(2,0)).rgb;
  vec3 h = texture(src, uv + texel*vec2(0,-2)).rgb, i = texture(src, uv + texel*vec2(0,2)).rgb;
  vec3 s = e*0.25 + (a+b+c+d)*0.125 + (f+g+h+i)*0.0625;
  o = vec4(th(s), 1.0);
}

// ===== up.frag  (bloom: tent upsample + add)
#version 330
in vec2 uv; out vec4 o; uniform sampler2D src; uniform sampler2D low; uniform vec2 texel; uniform float k;
void main(){
  vec3 s = vec3(0.0);
  s += texture(low, uv + texel*vec2(-1,-1)).rgb; s += texture(low, uv + texel*vec2(0,-1)).rgb*2.0; s += texture(low, uv + texel*vec2(1,-1)).rgb;
  s += texture(low, uv + texel*vec2(-1, 0)).rgb*2.0; s += texture(low, uv).rgb*4.0; s += texture(low, uv + texel*vec2(1,0)).rgb*2.0;
  s += texture(low, uv + texel*vec2(-1, 1)).rgb; s += texture(low, uv + texel*vec2(0, 1)).rgb*2.0; s += texture(low, uv + texel*vec2(1,1)).rgb;
  o = vec4(texture(src, uv).rgb + s/16.0*k, 1.0);
}

// ===== final.frag (grade)
#version 330
in vec2 uv; out vec4 o;
uniform sampler2D img; uniform sampler2D bloom; uniform vec2 res; uniform float time;
uniform float exposure; uniform float bloomK; uniform float fadeIn; uniform float punch;
uniform float look;   // 0 = house grade (teal lows, gold highs); 1 = Sovereign (violet lows, gold only in the highs)
vec3 aces(vec3 x){ const float a=2.51,b=0.03,c=2.43,d=0.59,e=0.14; return clamp((x*(a*x+b))/(x*(c*x+d)+e),0.0,1.0); }
float h21(vec2 p){ vec3 q = fract(vec3(p.xyx)*0.1031); q += dot(q, q.yzx+33.33); return fract((q.x+q.y)*q.z); }
void main(){
  vec2 cc = uv - 0.5;
  // gentle lens chromatic aberration toward the edges
  float ca = 0.0016*dot(cc,cc)*4.0;
  vec3 c;
  c.r = texture(img, uv - cc*ca).r;
  c.g = texture(img, uv).g;
  c.b = texture(img, uv + cc*ca).b;
  vec3 bl = texture(bloom, uv).rgb;
  c += bl*bloomK;
  c += bl*bloomK*0.35*vec3(0.9,0.25,0.05);         // halation: red-orange fringe on hot light
  c *= exposure;
  vec3 m = aces(c);
  // split tone: teal lows, gold highs, keep it dark
  float l = dot(m, vec3(0.2126,0.7152,0.0722));
  if (look > 0.5){
    m = mix(m, m*vec3(0.90,0.84,1.16), (1.0-smoothstep(0.0,0.40,l))*0.70);
    m = mix(m, m*vec3(0.94,0.88,1.10), smoothstep(0.05,0.25,l)*(1.0-smoothstep(0.35,0.65,l))*0.55);  // violet through the mids
    m = mix(m, m*vec3(1.05,0.98,0.84), smoothstep(0.45,1.0,l)*0.45);
    m = max(m, vec3(0.0045,0.0030,0.0085));         // violet floor: about 10-14 of 255 after the curve
  } else {
#ifdef LOOK3
    // v3: deep teal shadows against gold light, a touch more colour
    m = mix(m, m*vec3(0.74,0.98,1.16), (1.0-smoothstep(0.0,0.30,l))*0.75);
    m = mix(m, m*vec3(1.10,0.97,0.80), smoothstep(0.35,1.0,l)*0.6);
    m = mix(vec3(l), m, 1.18);
#else
    m = mix(m, m*vec3(0.86,1.0,1.08), (1.0-smoothstep(0.0,0.35,l))*0.55);
    m = mix(m, m*vec3(1.06,0.98,0.86), smoothstep(0.45,1.0,l)*0.5);
#endif
    m = max(m, vec3(0.012,0.016,0.02));               // never crushed to full black
  }
  // vignette
  float v = smoothstep(0.95, 0.25, length(cc*vec2(1.0, 0.82)));
  m *= mix(0.55, 1.0, v);
  // caption shelf: soften the band the lyrics sit on (y = 1440 of 1920)
  float band = exp(-pow((1.0-uv.y - 0.75)/0.085, 2.0));
  m *= 1.0 - 0.38*band;
  // film grain, luminance-weighted
  float g = h21(uv*res + fract(time*13.7)*vec2(311.0,173.0)) - 0.5;
  m += g*0.035*(0.35 + 0.65*(1.0-l));
  m = pow(clamp(m,0.0,1.0), vec3(1.0/2.2));
#ifdef LOOK3
  m = mix(m, m*m*(3.0-2.0*m), punch + 0.12);
#else
  m = mix(m, m*m*(3.0-2.0*m), punch);
#endif              // v2: S-curve, deeper blacks (0 = v1 look)
  o = vec4(m*fadeIn, 1.0);
}
