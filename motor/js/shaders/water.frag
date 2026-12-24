in vec3 vP; in vec2 vF; in float vDp; in float vD; layout(location=0) out vec4 o; uniform sampler2D tW; uniform sampler2D tRefl; uniform vec4 uRefl; // yansıma: açık, çözünürlük, su kotu
vec3 rip(vec2 p, float t){ vec2 i = floor(p), f = fract(p)-.5; vec2 n = vec2(0.); float h = fract(sin(dot(i,vec2(12.9,78.2)))*43758.5); float k = fract(t*1.4+h); vec2 q = f-(vec2(fract(h*17.),fract(h*31.))-.5)*.5; float r = length(q); float w = sin((r-k*.45)*42.)*smoothstep(.12,0.,abs(r-k*.45))*(1.-k); return vec3(q/max(r,.01)*w,w); }
void main(){
  if(vDp<-.03) discard;
  float t = uCam.w*.55; vec2 f = vF; float p0 = fract(t), p1 = fract(t+.5), m = abs(p0*2.-1.); vec2 uv = vP.xz*.34;
  vec4 a = texture(tW,uv-f*p0*.55), b = texture(tW,uv*1.03+.41-f*p1*.55), c2 = texture(tW,vP.xz*.11+uCam.w*vec2(.011,.017)); vec4 w = mix(a,b,m); float sp = length(f);
  vec2 d = (w.xy*2.-1.)*(.16+.36*sp)+(c2.xy*2.-1.)*.10; if(uHLd.w>.01){ vec3 r = rip(vP.xz*1.7,uCam.w)+rip(vP.xz*2.3+3.7,uCam.w+.4); d += r.xy*.35*uHLd.w; }
  vec2 tk = vP.xz-uHero.xz; float tr = length(tk); d += tk/max(tr,.1)*sin(tr*9.-uCam.w*12.)*.16*exp(-tr*.9)*uHero.w;
  vec3 N = normalize(vec3(d.x,1.,d.y)), v = normalize(uCam.xyz-vP); float nv = max(dot(N,v),.02), F = .045+.955*pow(1.-nv,4.);
  vec4 lm = lmDecode(texture(tLMT,mapUV(vP.xz))); float vis = lm.a*dynShadow(vP); float depth = max(vDp,0.);
  vec3 r = reflect(-v,N); r.y = abs(r.y); vec3 rc = envSpec(r,.05)*uAmb.rgb;
#ifdef REFL
  vec2 su = gl_FragCoord.xy*uRefl.zw; vec4 pr = texture(tRefl,vec2(su.x,su.y)+d*vec2(.05,.07)); rc = mix(rc,pr.rgb,clamp(pr.a,0.,1.)*step(pr.a,150.)*uRefl.x);
#endif
  float ab = 1.-exp(-depth*2.1); vec3 body = vec3(.045,.135,.105)*(lm.rgb*uAmb.rgb*.8+uSunCol.rgb*vis*.55);
  vec3 h = normalize(v+uSun.xyz); float nh = max(dot(N,h),0.); vec3 gl = uSunCol.rgb*vis*min(ggx(nh,max(dot(N,uSun.xyz),0.),nv,.012)*.06,14.);
  float edge = smoothstep(.13,.0,depth+ (w.z-.5)*.16); float foam = clamp(edge*smoothstep(.35,.7,w.z+.18)+smoothstep(.55,.95,w.z*sp*1.25)*.55,0.,1.)*.75;
  float al = clamp(ab*.86+foam,0.,1.)*smoothstep(-.03,.03,vDp); vec3 c = mix(body*ab,vec3(.62,.66,.6)*(lm.rgb*uAmb.rgb*.6+uSunCol.rgb*vis*.5),foam);
  float sh = smoothstep(-.03,.05,vDp); c = c*(1.-F)*sh+(rc*F+gl)*sh; al = max(al,F*sh); o = vec4(fog(c,vD)*mix(sh,1.,.0), al);
}
