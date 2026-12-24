in vec3 vP; in vec3 vN; in vec2 vUV; in float vD; flat in vec4 vLi; in float vH; layout(location=0) out vec4 o;
uniform sampler2D tA, tN;
#ifdef LMAP
uniform sampler2D tLMP; uniform vec4 uLM;   // xy ölçek, zw kaydırma
#endif
#ifdef MOSSY
uniform sampler2DArray tGA;
#endif
uniform float uGlow; uniform vec4 uTint;
void main(){
  vec3 n = normalize(vN);
#ifdef TRAY
  vec2 q = abs(n.y)>.5 ? (abs(vP.x)>uProbe.y*.5 ? vP.xz : vP.zx) : (abs(n.x)>.5 ? vP.zy.yx : vP.yx); q = abs(n.y)>.5 ? q : (abs(n.x)>.5 ? vec2(vP.y,vP.z) : vec2(vP.y,vP.x)); if(uTint.a>.5) q = vec2(vP.x,-vP.z); vec4 a = vec4(texture(tA,q*(uTint.a>.5 ? vec2(.25) : vec2(.05,.022))).rgb,.5); vec4 t = vec4(.5,.5,.42,1.); vec3 N = n; a.rgb*=uTint.a>.5 ? 1. : 1.25; if(uTint.a>.5) t.z = .9;
#else
  vec4 a = texture(tA,vUV), t = texture(tN,vUV); vec2 d = t.xy*2.-1.;
  vec3 dx = dFdx(vP), dy = dFdy(vP); vec2 ux = dFdx(vUV), uy = dFdy(vUV); vec3 px = cross(dy,n), py = cross(n,dx); vec3 T = px*ux.x+py*uy.x, B = px*ux.y+py*uy.y; float im = inversesqrt(max(max(dot(T,T),dot(B,B)),1e-20));
  vec3 N = normalize((T*d.x+B*d.y)*im+n*sqrt(max(1.-dot(d,d),.04)));
#endif
  float metal = clamp(a.a*2.-1.,0.,1.), em = clamp(1.-a.a*2.,0.,1.), rough = clamp(t.z,.05,1.), ao = t.w; if(em>.1) metal = 0.;
  vec3 alb = a.rgb*uTint.rgb;
#ifdef MOSSY
  vec4 mo = texture(tGA,vec3(vec2(vP.x,-vP.z)*.25,0.)); float mk = smoothstep(.34,.6, N.y*.42+mo.a*.42+smoothstep(.5,.0,vH)*.42-.12+uTint.a); alb = mix(alb,mo.rgb*.85,mk); rough = mix(rough,.9,mk); ao*=mix(1.,.45+.65*mo.a,mk);
  ao *= smoothstep(-.15,.45,vH)*.55+.45;
#endif
  vec3 amb = vLi.rgb; float vis = vLi.a;
#ifdef LMAP
  vec4 lm = lmDecode(texture(tLMP,vUV*uLM.xy+uLM.zw)); amb = lm.rgb; vis = lm.a; ao = mix(1.,ao,.35);
#endif
#ifdef TRAY
  { vec4 lt = lmDecode(texture(tLMT, clamp(mapUV(vP.xz),.01,.99))); amb = lt.rgb*(uTint.a>.5?1.:.75); if(uTint.a>.5) amb = mix(amb,vec3(dot(amb,vec3(.33)))*vec3(.92,1.,1.08),.0); vis = n.y>.5?1.:.25; }
#endif
#ifdef DYN // hareketli nesne: güneş ışını boyunca zemindeki pişmiş gölge ve ortam ışığı
  { float g = max(vP.y-vLi.y+.4,0.); vec4 lt = lmDecode(textureLod(tLMT, mapUV(vP.xz-uSun.xz/uSun.y*g),1.)); vis = lt.a; amb = max(lmDecode(textureLod(tLMT, mapUV(vLi.xz),3.5)).rgb,vec3(.25))*(.98+.24*n.y); }
#endif
  float wet = uSunCol.w*clamp(n.y*.7+.3,0.,1.); alb *= mix(1.,.68,wet*(1.-metal)); rough = mix(rough,min(rough,.22),wet*.8);
  vis *= dynShadow(vP+n*.035);
#ifndef DYN
  ao *= blobAO(vP,n);
#endif
  vec3 c = shade(vP, alb, N, rough, metal, ao, amb, vis);
#ifndef DYN
  c += alb*em*uGlow*vec3(1.,.8,.55);
#else
  c += alb*em*uGlow;
#endif
  o = vec4(fog(c,vD), vD);
}
