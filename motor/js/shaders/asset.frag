#ifdef SAHNE
#define HQADIM 12
#include "sahne.glsl"
uniform float uAyna;
#endif
in vec3 vP; in vec3 vN; in vec2 vUV; in float vD; flat in vec4 vLi; in float vH; layout(location=0) out vec4 o;
uniform sampler2D tA, tN;
#ifdef LMAP
uniform sampler2D tLMP; uniform vec4 uLM;   // xy ölçek, zw kaydırma
#endif
#ifdef MOSSY
uniform sampler2DArray tGA;
#endif
#if !defined(DYN)&&!defined(TRAY)&&!defined(INST)
#define YER
uniform float uYer; uniform sampler2DArray tGA; // yapının durduğu zemin kotu
#endif
uniform float uGlow; uniform vec4 uTint;
void main(){
  vec3 n = normalize(vN);
#ifdef TRAY
  vec2 q = abs(n.y)>.5 ? (abs(vP.x)>uProbe.y*.5 ? vP.xz : vP.zx) : (abs(n.x)>.5 ? vP.zy.yx : vP.yx); q = abs(n.y)>.5 ? q : (abs(n.x)>.5 ? vec2(vP.y,vP.z) : vec2(vP.y,vP.x)); if(uTint.a>.5) q = vec2(vP.x,-vP.z); vec4 a = vec4(texture(tA,q*(uTint.a>.5 ? vec2(.25) : vec2(.05,.022))).rgb,.5); vec4 t = vec4(.5,.5,.42,1.); vec3 N = n; a.rgb*=uTint.a>.5 ? 1. : 1.25; if(uTint.a>.5) t.z = .9;
#else
  vec4 a = texture(tA,vUV), t = texture(tN,vUV);
#ifdef SKIN
  if(a.a<.045) discard;
#endif
  vec2 d = t.xy*2.-1.;
  vec3 dx = dFdx(vP), dy = dFdy(vP); vec2 ux = dFdx(vUV), uy = dFdy(vUV); vec3 px = cross(dy,n), py = cross(n,dx); vec3 T = px*ux.x+py*uy.x, B = px*ux.y+py*uy.y; float im = inversesqrt(max(max(dot(T,T),dot(B,B)),1e-20));
  vec3 N = normalize((T*d.x+B*d.y)*im+n*sqrt(max(1.-dot(d,d),.04)));
#endif
  float metal = clamp(a.a*2.-1.,0.,1.), em = clamp(1.-a.a*2.,0.,1.), rough = clamp(t.z,.05,1.), ao = t.w; if(em>.1) metal = 0.;
#if defined(DYN) && !defined(SKIN)
  if(uTint.a>.5) em *= smoothstep(.12,.4,em); // araç lambasının kenarı parlamasın
#endif
#if defined(DYN) && !defined(SKIN)
  vec3 alb; float fren = 0.;
  if(uTint.a>.5){ float mn = min(a.r,min(a.g,a.b)), mx = max(a.r,max(a.g,a.b)), k = smoothstep(.02,.13,mn)*(1.-smoothstep(.12,.3,(mx-mn)/max(mx,.01)))*(1.-smoothstep(.15,.5,metal))*(1.-step(.03,em)); alb = a.rgb*mix(vec3(1.),uTint.rgb*1.15,k); fren = (uTint.a-1.)*smoothstep(1.6,2.6,a.r/max(a.g,.02)); } // araç boyası: yalnız açık ve renksiz yerler boyanır, cam ve farlar kalır; a-1: fren lambası
  else alb = a.rgb*uTint.rgb;
#else
  vec3 alb = a.rgb*uTint.rgb;
#endif
#ifdef MOSSY
  vec4 mo = texture(tGA,vec3(vec2(vP.x,-vP.z)*.25,0.)); float mk = smoothstep(.34,.6, N.y*.42+mo.a*.42+smoothstep(.5,.0,vH)*.42-.12+uTint.a); alb = mix(alb,mo.rgb*.85,mk); rough = mix(rough,.9,mk); ao*=mix(1.,.45+.65*mo.a,mk);
  ao *= smoothstep(-.15,.45,vH)*.55+.45;
#endif
#ifdef YER
  { float h = vP.y-uYer; if(uYer>-90. && h<1.1){ vec4 g = texture(tGA,vec3(vec2(vP.x+vP.y*.7,-vP.z+vP.y*.7)*.25,0.)); float lk = texture(tGA,vec3(vec2(vP.x+vP.z,vP.y*.6)*.11,0.)).a; float k = smoothstep(.10+.38*lk,-.02,h)*.92 + smoothstep(1.1,.0,h)*.22*lk; alb = mix(alb,g.rgb*.92,min(k,1.)); rough = mix(rough,.95,k); metal *= 1.-k; ao *= mix(.55,1.,smoothstep(-.03,.30,h)); } }
#endif
  vec3 amb = vLi.rgb; float vis = vLi.a;
#ifdef LMAP
  vec4 lm = lmDecode(texture(tLMP,vUV*uLM.xy+uLM.zw)); amb = lm.rgb; vis = lm.a; ao = mix(1.,ao,.35);
#ifdef YER
  if(uYer>-90.){ vec4 lt = lmDecode(textureLod(tLMT, clamp(mapUV(vP.xz+n.xz*.3),.01,.99),1.)); amb = mix(amb,lt.rgb*.8,smoothstep(.16,.0,vP.y-uYer)); } // zemine gömülen kenarın pişmiş ışığı karanlıktır: zeminin ışığı alınır
#endif
#endif
#ifdef TRAY
  { vec4 lt = lmDecode(texture(tLMT, clamp(mapUV(vP.xz),.01,.99))); amb = lt.rgb*(uTint.a>.5?1.:.75); if(uTint.a>.5) amb = mix(amb,vec3(dot(amb,vec3(.33)))*vec3(.92,1.,1.08),.0); vis = n.y>.5?1.:.25; }
#endif
#if defined(DYN) && defined(GOK)
  vis = 1.; amb = gokAmbY(N,vP); ao *= mix(1.,smoothstep(-.05,.5,vP.y-vLi.y)*.5+.5,step(.5,vLi.w));
#elif defined(SAHNE)
  amb = vec3(0.); vis = 0.;
#elif defined(DYN) // hareketli nesne: güneş ışını boyunca zemindeki pişmiş gölge ve ortam ışığı
  { float g = max(vP.y-vLi.y+.4,0.); vec4 lt = lmDecode(textureLod(tLMT, mapUV(vP.xz-uSun.xz/uSun.y*g),1.)); vis = lt.a; amb = max(lmDecode(textureLod(tLMT, mapUV(vLi.xz),3.5)).rgb,vec3(.25))*(.98+.24*n.y); }
#endif
  float wet = uSunCol.w*clamp(n.y*.7+.3,0.,1.); alb *= mix(1.,.68,wet*(1.-metal)); rough = mix(rough,min(rough,.22),wet*.8);
  vis *= dynShadow(vP+n*.035);
#ifndef DYN
  ao *= blobAO(vP,n);
#endif
#ifdef SKIN
  float ten = smoothstep(.34,.44,alb.g/max(alb.r,.01))*smoothstep(.80,.68,alb.g/max(alb.r,.01))*smoothstep(.14,.24,alb.b/max(alb.r,.01))*smoothstep(.72,.58,alb.b/max(alb.r,.01))*smoothstep(.09,.20,alb.r); { float gz = fract(sin(dot(floor(vUV*2048.),vec2(12.9898,78.233)))*43758.5453); alb = mix(alb,alb*vec3(.90,.84,.82)*(.94+.12*gz),ten); rough = mix(max(rough,.7),.46+.1*gz,ten); alb *= mix(.88+.24*gz,1.,max(ten,smoothstep(6.,14.,vD))); }
#endif
#ifdef SAHNE
  if(uAyna>.5&&vP.y<uSu.x) discard;
#ifdef SKIN
  float sil = 1., hale = 0.; if(uTint.a>0.){ // siluet: gövde kapkara, yalnız kenarına ışık değer; kırmızı kumaş ve parlayan yerler kalır
    float kir = smoothstep(.52,.36,a.g/max(a.r,.01))*smoothstep(.12,.30,a.r), kn = pow(1.-abs(dot(n,normalize(uCam.xyz-vP))),3.2); kir = max(kir,step(.3,em)); sil = mix(1.,.10+kn*.9,uTint.a*(1.-kir)); hale = kn*uTint.a*(1.-kir); alb = mix(alb,mix(vec3(.010,.007,.008),vec3(.62,.46,.34),kn*.85),uTint.a*(1.-kir)); alb = mix(alb,alb*.8,kir); rough = mix(rough,.95,uTint.a); ten *= 1.-uTint.a; }
  vec3 c = sahneIsik(vP, alb, N, n, rough, metal, ao, mix(.25,.7,ten))*sil+vec3(1.,.50,.20)*hale*.30;
#else
  vec3 c = sahneIsik(vP, alb, N, n, rough, metal, ao, 0.);
#endif
  c += alb*em*uGlow; o = vec4(sahneSis(c,vP), vD); return;
#endif
#ifndef SAHNE
  vec3 c = shade(vP, alb, N, rough, metal, ao, amb, vis);
#else
  c = vec3(0.);
#endif
#ifdef SKIN
  { float nl = dot(N,uSun.xyz), sa = clamp((nl+.45)/1.45,0.,1.); c += alb*vec3(.95,.26,.14)*uSunCol.rgb*vis*max(sa*sa-max(nl,0.),0.)*ten*.9; float kn = pow(1.-max(dot(N,normalize(uCam.xyz-vP)),0.),3.5); c += amb*kn*(ten*.10+(1.-ten)*alb*.9)*ao; }   // deri altında ışık yayılır; kumaş kenarı tüylüdür
#endif
#ifndef DYN
  c += alb*em*uGlow*vec3(1.,.8,.55);
#else
#ifdef SKIN
  c += alb*em*uGlow;
#else
  c += alb*em*(uGlow+fren*7.);
#endif
#endif
#ifdef GOK
  o = vec4(gokSis(c,vP), vD);
#else
  o = vec4(fog(c,vD), vD);
#endif
}
