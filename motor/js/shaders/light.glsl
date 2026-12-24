uniform sampler2DShadow tShadow; uniform samplerCube tProbeA, tProbeB; uniform sampler2D tLMT;
vec4 lmDecode(vec4 t){ return vec4(t.rgb*t.rgb*4., t.a); }
vec2 mapUV(vec2 xz){ return vec2(xz.x, -xz.y)/uProbe.y + .5; }
float dynShadow(vec3 wp){
  vec4 s = uShadowM*vec4(wp,1.); vec3 p = s.xyz;
  if(any(lessThan(p,vec3(.01)))||any(greaterThan(p,vec3(.99)))) return 1.;
  float t = uSun.w;
#ifdef HQ
  float r = 0.; for(int i=0;i<8;i++){ float a=float(i)*2.4, d=sqrt((float(i)+.5)/8.)*2.6*t; r += texture(tShadow, vec3(p.xy+vec2(cos(a),sin(a))*d, p.z)); } return r*.125;
#else
  return (texture(tShadow,vec3(p.xy+vec2(-.6,-.6)*t,p.z))+texture(tShadow,vec3(p.xy+vec2(.6,-.6)*t,p.z))+texture(tShadow,vec3(p.xy+vec2(-.6,.6)*t,p.z))+texture(tShadow,vec3(p.xy+vec2(.6,.6)*t,p.z)))*.25;
#endif
}
float heroAO(vec3 wp, vec3 n){ // kahraman altı temas karartması (analitik kutu)
  if(uProbe.z<=0.) return 1.;
  vec3 l = (uHeroInv*vec4(wp,1.)).xyz; vec2 d = max(abs(l.xz)-uProbe.zw,0.); float h = clamp(l.y+.9,0.,2.); return 1.-.72*exp(-dot(d,d)*5.)*exp(-max(-l.y-.2,0.)*1.6)*step(l.y,.6);
}
float blobAO(vec3 wp, vec3 n){ // hareketli nesnelerin çevresine düşürdüğü yumuşak temas karartması
  float o = 1.; int c = int(uWind.w+.5); for(int i=0;i<12;i++){ if(i>=c) break; vec4 b = uBlob[i]; vec3 d = b.xyz-wp; float l = dot(d,d), r = b.w*b.w; if(l>r*12.) continue; float k = clamp(dot(n,d)/sqrt(l+1e-5)*.75+.25,0.,1.)*r/(l+r*.35); o *= 1.-.82*min(k,1.)*smoothstep(12.,6.,l/r); } return o;
}
vec3 envSpec(vec3 r, float rough){ float l = rough*5.; return mix(textureLod(tProbeA,r,l).rgb, textureLod(tProbeB,r,l).rgb, uProbe.x); }
vec3 envBRDF(vec3 f0, float rough, float nv){ vec4 r = rough*vec4(-1.,-.0275,-.572,.022)+vec4(1.,.0425,1.04,-.04); float a = min(r.x*r.x, exp2(-9.28*nv))*r.x+r.y; vec2 ab = vec2(-1.04,1.04)*a+r.zw; return f0*ab.x+ab.y; }
float ggx(float nh, float nl, float nv, float a){ float a2=a*a, d=nh*nh*(a2-1.)+1.; float k=a*.5; return a2/(d*d)*.25/((nv*(1.-k)+k)*(nl*(1.-k)+k)); }
vec3 headlight(vec3 wp, vec3 n){ vec3 d = wp-uHL.xyz; float l = length(d); d/=l; float c = dot(uHLd.xyz,uHLd.xyz)<.1 ? 1. : smoothstep(.80,.97,dot(d,uHLd.xyz)); /* yön yoksa her yöne ışık */ return vec3(1.,.82,.55)*uHL.w*c*max(dot(n,-d)*.8+.2,0.)/(1.+l*l*.045); }
vec3 shade(vec3 wp, vec3 alb, vec3 n, float rough, float metal, float ao, vec3 amb, float vis){
  vec3 v = normalize(uCam.xyz-wp); float nv = max(dot(n,v),.03), nl = max(dot(n,uSun.xyz),0.); vec3 f0 = mix(vec3(.04),alb,metal), dif = alb*(1.-metal);
  vec3 h = normalize(v+uSun.xyz); float nh = max(dot(n,h),0.), vh = max(dot(v,h),0.); float a = max(rough*rough,.02);
  vec3 F = f0+(1.-f0)*pow(1.-vh,5.);
  vec3 sun = uSunCol.rgb*vis*nl; vec3 am = amb*uAmb.rgb;
  float hemi = .72+.28*n.y; vec3 c = dif*(am*ao*hemi*1.1+sun+headlight(wp,n)) + F*ggx(nh,nl,nv,a)*sun;
  float so = clamp(pow(nv+ao,exp2(-16.*rough-1.))-1.+ao,0.,1.); float il = dot(amb,vec3(.33));
  return c + envSpec(reflect(-v,n),rough)*envBRDF(f0,rough,nv)*so*uAmb.rgb*min(il*.9+.15,1.);
}
vec3 fog(vec3 c, float d){ return mix(uFog.rgb, c, exp(-d*uFog.w)); }
