#ifdef GOK
// açık dünya ışığı: hareketli güneş/ay, kademeli gölge, gökten gelen ortam ışığı, sokak lambaları
precision highp sampler2DArrayShadow; uniform sampler2DArrayShadow tShadow; uniform sampler2D tLamba, tGur; uniform highp sampler3D tHacim;
layout(std140) uniform Gok { mat4 uGM[4]; vec4 uGS; vec4 uGT; vec4 uGAyar; vec4 uYukari; vec4 uUfuk; vec4 uYerIsik; vec4 uHava; vec4 uLambaK; vec4 uFar[8]; };
// uGS: kademe sınırları; uGT: teksel boyları; uGAyar: kademe sayısı, 1/boy, ışık yüksekliği, geceleyin 1; uYukari/uUfuk/uYerIsik: ortam ışığı; uHava: bulut, ıslak, zaman, kar; uLambaK: rgb, 1/dünya boyu
#else
uniform sampler2DShadow tShadow;
#endif
uniform samplerCube tProbeA, tProbeB; uniform sampler2D tLMT;
vec4 lmDecode(vec4 t){ return vec4(t.rgb*t.rgb*4., t.a); }
vec2 mapUV(vec2 xz){ return vec2(xz.x, -xz.y)/uProbe.y + .5; }
#ifdef GOK
float bulutGolge(vec3 wp){ if(uHava.x<.02) return 1.; vec2 q = (wp.xz+uSun.xz/max(uSun.y,.15)*400.)*.0011+uHava.z*vec2(.0022,.0009); float n = textureLod(tGur,q,1.).r*.65+textureLod(tGur,q*2.7+.3,1.).g*.35; float k = mix(.74,.24,uHava.x); return mix(1.,.30,smoothstep(k,k+.14,n)*(1.-smoothstep(.75,1.,uHava.x))); }
float kademe(int i, vec3 wp, float r){ vec3 p = (uGM[i]*vec4(wp,1.)).xyz; float t = uGAyar.y*r, L = float(i); return (texture(tShadow,vec4(p.xy+vec2(-.4,-1.1)*t,L,p.z))+texture(tShadow,vec4(p.xy+vec2(1.1,-.4)*t,L,p.z))+texture(tShadow,vec4(p.xy+vec2(-1.1,.4)*t,L,p.z))+texture(tShadow,vec4(p.xy+vec2(.4,1.1)*t,L,p.z)))*.25; }
float dynShadow(vec3 wp){
  float d = distance(uCam.xyz,wp); int n = int(uGAyar.x+.5), i = d<uGS.x ? 0 : d<uGS.y ? 1 : d<uGS.z ? 2 : 3; if(i>=n) return bulutGolge(wp);
  float s = kademe(i,wp,1.), son = uGS[i], k = smoothstep(son*.88,son,d); if(k>0.) s = mix(s, i+1<n ? kademe(i+1,wp,1.) : 1., k); return s*bulutGolge(wp);
}
// yüzeye gökten ve çevreden gelen ışık
vec3 gokAmb(vec3 n){ float u = n.y*.5+.5; vec3 c = mix(uUfuk.rgb,uYukari.rgb,smoothstep(.45,1.,u)); return mix(uYerIsik.rgb,c,smoothstep(.12,.62,u)); }
// aynı ışık, yapıların kapattığı gök ve çevreden seken ışıkla (ışık hacmi)
vec3 gokAmbY(vec3 n, vec3 wp){ vec3 q = wp+n*2.2; vec3 u = vec3(q.x*uLambaK.w+.5,pow(clamp(q.y,0.,44.)/44.,1./1.7),q.z*uLambaK.w+.5); vec2 k = abs(u.xz-.5); float ic = smoothstep(.5,.46,max(k.x,k.y))*smoothstep(43.,36.,q.y); vec4 v = mix(vec4(uYerIsik.rgb*.30,1.),texture(tHacim,vec3(u.x,u.z,u.y)),ic);
  float y = n.y; vec3 gk = mix(uUfuk.rgb,uYukari.rgb,smoothstep(-.3,1.,y)); gk = mix(vec3(dot(gk,vec3(.25,.6,.15))),gk,.62); return gk*2.3*(.5+.5*y)*v.a + v.rgb*(2.6-1.*y); }
vec3 lambaIsik(vec3 wp, vec3 n){ if(uUfuk.w<.01) return vec3(0.); vec2 q = (wp.xz+n.xz*1.2)*uLambaK.w+.5; vec4 l = texture(tLamba,q); float h = max(wp.y,0.); float y = exp(-max(h-5.,0.)*.55)*mix(.75,1.,smoothstep(0.,4.,h)); return l.rgb*l.rgb*uLambaK.rgb*uUfuk.w*y*(.45+.55*abs(n.y)+.25*(1.-abs(n.y))); }
// yakındaki araçların farları: uFar xy konum, zw yön; uYukari.w kaç araç
vec3 farIsik(vec3 wp, vec3 n){ vec3 c = vec3(0.); int k = int(uYukari.w+.5); for(int i=0;i<8;i++){ if(i>=k) break; vec4 f = uFar[i]; vec2 d = wp.xz-f.xy; float il = dot(d,f.zw), ya = d.x*f.w-d.y*f.z; if(il<.1||il>34.) continue; float g = .75+il*.24; float y = exp(-ya*ya/(g*g))*smoothstep(.1,2.2,il)*(1.-smoothstep(18.,34.,il))/(1.+il*il*.010)*(1.-smoothstep(.75,1.6,wp.y-il*.012)); vec3 L = normalize(vec3(-f.z*il,.65-wp.y,-f.w*il)); c += vec3(1.,.93,.80)*y*(max(dot(n,L),0.)*1.1+.34*max(n.y,0.)); } return c*11.; }
// ıslak yolda ışıkların yansıması: bakış ışını yerden seker, lamba (7 m) ve vitrin (2,3 m) yüksekliğindeki ışık haritasına bakar
vec3 islakIsik(vec3 wp, vec3 n, float rough){ if(uUfuk.w<.01) return vec3(0.); vec3 r = reflect(normalize(wp-uCam.xyz),n); if(r.y<.02) return vec3(0.); vec3 c = vec3(0.); for(int i=0;i<2;i++){ float h = i==0 ? 6.8 : 2.2, t = min(h/r.y,60.); vec2 q = (wp.xz+r.xz*t)*uLambaK.w+.5; vec3 l = textureLod(tLamba,q,i==0 ? 1. : .5).rgb; l *= l; float g = smoothstep(i==0 ? .28 : .10,i==0 ? .75 : .5,l.g); c += l*g*(i==0 ? 1.5 : .8)*smoothstep(60.,30.,t); } int k = int(uYukari.w+.5); for(int i=0;i<8;i++){ if(i>=k) break; vec4 f = uFar[i]; vec2 d = f.xy-wp.xz; float t = dot(d,r.xz)/max(dot(r.xz,r.xz),1e-3); if(t<0.||t>45.) continue; vec2 e = d-r.xz*t; float y = r.y*t-.65, on = max(dot(normalize(-d),f.zw),0.); c += vec3(1.,.95,.85)*on*on*exp(-dot(e,e)*2.5)*exp(-y*y*.9)*1.2; } return c*uLambaK.rgb*uUfuk.w; }
#else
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
#endif
float heroAO(vec3 wp, vec3 n){ // kahraman altı temas karartması (analitik kutu)
  if(uProbe.z<=0.) return 1.;
  vec3 l = (uHeroInv*vec4(wp,1.)).xyz; vec2 d = max(abs(l.xz)-uProbe.zw,0.); float h = clamp(l.y+.9,0.,2.); return 1.-.72*exp(-dot(d,d)*5.)*exp(-max(-l.y-.2,0.)*1.6)*step(l.y,.6);
}
float blobAO(vec3 wp, vec3 n){ // hareketli nesnelerin çevresine düşürdüğü yumuşak temas karartması
  float o = 1.; int c = int(uWind.w+.5); for(int i=0;i<12;i++){ if(i>=c) break; vec4 b = uBlob[i]; vec3 d = b.xyz-wp; float l = dot(d,d), r = b.w*b.w; if(r<=0.||l>r*12.) continue; float k = clamp(dot(n,d)/sqrt(l+1e-5)*.75+.25,0.,1.)*r/(l+r*.35); o *= 1.-.82*min(k,1.)*(1.-smoothstep(6.,12.,l/r)); } return o;
}
vec3 envSpec(vec3 r, float rough){ float l = rough*5.;
#ifdef GOK
  return textureLod(tProbeA,r,l).rgb; }
#else
  return mix(textureLod(tProbeA,r,l).rgb, textureLod(tProbeB,r,l).rgb, uProbe.x); }
#endif
vec3 envBRDF(vec3 f0, float rough, float nv){ vec4 r = rough*vec4(-1.,-.0275,-.572,.022)+vec4(1.,.0425,1.04,-.04); float a = min(r.x*r.x, exp2(-9.28*nv))*r.x+r.y; vec2 ab = vec2(-1.04,1.04)*a+r.zw; return f0*ab.x+ab.y; }
// GGX + yüksekliğe bağlı Smith görünürlüğü. Işık birimleri Lambert için
// pi çarpanını zaten içeriyor. Sıfıra yakın açılarda da sonlu kalır.
float ggx(float nh, float nl, float nv, float a){
  float a2 = max(a*a, 1e-5);
  float d = max(1.-nh*nh,0.) + nh*nh*a2;
  float gv = nl*sqrt(nv*nv*(1.-a2)+a2);
  float glight = nv*sqrt(nl*nl*(1.-a2)+a2);
  return a2/(d*d)*.5/max(gv+glight,1e-5);
}
vec3 fresnelSchlick(vec3 f0, float vh){
  float t = 1.-clamp(vh,0.,1.);
  return f0+(1.-f0)*t*t*t*t*t;
}
// Alt piksel normal değişimini yansıma lobuna kat. Türevler ışık
// döngüsünden önce alınır; düşük kademede ek maliyet yok.
float filtreliAlfa(vec3 n, float rough){
  float a = rough*rough;
#ifdef HQ
  vec3 x = dFdx(n), y = dFdy(n);
  a = sqrt(min(1., a*a+min(.08, .12*(dot(x,x)+dot(y,y)))));
#endif
  return a;
}
vec3 headlight(vec3 wp, vec3 n){ vec3 d = wp-uHL.xyz; float l = max(length(d),1e-4); d/=l; float c = dot(uHLd.xyz,uHLd.xyz)<.1 ? 1. : smoothstep(.80,.97,dot(d,uHLd.xyz)); /* yön yoksa her yöne ışık */ return vec3(1.,.82,.55)*uHL.w*c*max(dot(n,-d)*.8+.2,0.)/(1.+l*l*.045); }
vec3 shade(vec3 wp, vec3 alb, vec3 n, float rough, float metal, float ao, vec3 amb, float vis){
  vec3 v = normalize(uCam.xyz-wp); float nv = max(dot(n,v),.03), nl = max(dot(n,uSun.xyz),0.); vec3 f0 = mix(vec3(.04),alb,metal), dif = alb*(1.-metal);
  vec3 h = normalize(v+uSun.xyz); float nh = max(dot(n,h),0.), vh = max(dot(v,h),0.); float a = max(filtreliAlfa(n,rough),.02);
  vec3 F = fresnelSchlick(f0,vh);
  vec3 sun = uSunCol.rgb*vis*nl; vec3 am = amb*uAmb.rgb;
  float hemi = .72+.28*n.y; 
#ifdef GOK
  hemi = 1.; vec3 lk = lambaIsik(wp,n)*mix(.5,1.,ao)+farIsik(wp,n);
#else
  vec3 lk = vec3(0.);
#endif
  vec3 c = dif*(am*ao*hemi*1.1+(1.-F)*sun+lk+headlight(wp,n)) + F*ggx(nh,nl,nv,a)*sun;
  float so = clamp(pow(nv+ao,exp2(-16.*rough-1.))-1.+ao,0.,1.); float il = dot(amb,vec3(.33));
#ifdef GOK
  if(uHava.y>.15&&n.y>.8&&rough<.6) c += islakIsik(wp,normalize(mix(vec3(0.,1.,0.),n,.35)),rough)*(.04+.55*pow(1.-nv,4.))*uHava.y*(1.-rough)*1.6;
#endif
  return c + envSpec(reflect(-v,n),rough)*envBRDF(f0,rough,nv)*so*uAmb.rgb*min(il*.9+.15,1.);
}
#ifdef GOK
vec3 gokSis(vec3 c, vec3 wp){ vec3 v = wp-uCam.xyz; float d = length(v); v /= d; vec3 h = normalize(vec3(v.x,max(v.y*.35,.03),v.z)); vec3 s = textureLod(tProbeA,h,2.5).rgb; float yo = exp(-max(wp.y+uCam.y,0.)*.004); return mix(s, c, exp(-d*uFog.w*yo)); }
#endif
vec3 fog(vec3 c, float d){ return mix(uFog.rgb, c, exp(-max(d-uSis.x,0.)*uFog.w)); }
