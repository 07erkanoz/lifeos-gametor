in vec2 vUV; layout(location=0) out vec4 o; // hacimli bulut: gök kubbesi haritasının bir karosu. Çıktı: bulutun ışığı, arkasının ne kadar göründüğü
uniform highp sampler3D tGur3; uniform vec4 uKa, uBu, uBv, uSg; uniform vec3 uGr, uYk, uUf, uYr; // uKa: karonun yeri, boyu, tohum | uBu: örtü, kalınlık, tür (0 tabaka, 1 küme), tül | uBv: rüzgâr kayması xz, pus, şimşek | uSg: ışık yönü, gece
const float R0 = 6371e3, TB = 1150.;
float kr(vec3 p, vec3 d, float r){ float b = dot(p,d), c = dot(p,p)-r*r, h = b*b-c; return h<0. ? -1. : -b+sqrt(h); }
float kal(){ return mix(420.,3000.,uBu.y); }
float yog(vec3 p, float h, bool ince){ if(h<=0.||h>=1.) return 0.; vec2 q = p.xz+uBv.xy; float cv = ortu(q,uBu.x); if(cv<=.004) return 0.; vec3 s = vec3(q.x,h*kal()*1.55,q.y); vec4 n = textureLod(tGur3,s/2300.,0.); float se = 1.-(n.r*.68+n.g*.32);
  // küme: örtünün ortası en yükseğe çıkan kubbe, düz taban. Tabaka: kalınlığı yer yer değişen örtü
  float ku = (cv*1.30-pow(h,.85)*1.20-se*.74)*smoothstep(0.,.05,h), ta = 0.; if(uBu.z<.98){ float bg = textureLod(tGur,q*.00011+.6,0.).b*.6+textureLod(tGur,q*.00041,0.).a*.4, tv = .30+.70*smoothstep(.25,.75,bg); ta = (cv*(1.-smoothstep(tv*.5,tv,h))*1.05-se*.50)*smoothstep(0.,.16+.2*bg,h); }
  float d = mix(ta,ku,uBu.z); if(d<=0.) return 0.;
  if(ince){ vec4 e = textureLod(tGur3,s/430.+.21,0.); float k = e.g*.65+e.b*.35; k = mix(1.-k,k,clamp(h*4.,0.,1.)); d -= (1.-k)*.34*(1.-smoothstep(0.,.50,d)); if(d<=0.) return 0.; vec4 f = textureLod(tGur3,s/118.,0.); d -= (1.-f.g)*.13*(1.-smoothstep(0.,.26,d)); }
  return clamp(d*3.2,0.,1.); }
float hg(float m, float g){ return .0795775*(1.-g*g)/pow(1.+g*g-2.*g*m,1.5); }
void main(){ vec2 q = (uKa.xy+vUV*uKa.z)*2.-1.; float r = length(q), yk = (1.-min(r,1.))*1.5707963; vec3 d = vec3(q/max(r,1e-5)*cos(yk),0.).xzy; d.y = sin(yk); if(r>1.02){ o = vec4(0.,0.,0.,1.); return; }
  vec3 p0 = vec3(0.,R0,0.), L = uSg.xyz; float H = kal(), t0 = kr(p0,d,R0+TB), t1 = min(kr(p0,d,R0+TB+H),t0+min(H*7.,16000.)), T = 1.; vec3 c = vec3(0.); float mu = dot(d,L), uz = t0, uzA = 0.; float dt = (t1-t0)/42., j = fract(52.9829189*fract(dot(gl_FragCoord.xy,vec2(.06711056,.00583715)))+uKa.w);
  float sg = mix(.0085,.0125,uBu.z); vec3 sonra = uGr*3.14159; float f0 = mix(hg(mu,.72),hg(mu,-.18),.42), f1 = mix(hg(mu,.40),hg(mu,-.10),.5), f2 = .0795775; vec3 aT = mix(uUf,uYk,.65)*1.05, aA = (uYr*.75+uUf*.30+uYk*.16)*mix(1.,.42,uBu.y*uBu.y*smoothstep(.6,.95,uBu.x));
  if(t0<46000.) { float t = t0+dt*j*.25, st = dt; int bos = 9; for(int i=0;i<130;i++){ if(t>t1) break; vec3 p = p0+d*t; float h = (length(p)-R0-TB)/H, y = yog(p,h,bos<6);   // boşlukta büyük adım; buluta girince geri dönüp ince adım
    if(y<=.002){ bos++; t += bos<6 ? dt*.2 : dt; continue; } if(bos>=6){ bos = 0; t = max(t-dt*.8,t0); continue; } bos = 0; st = dt*.2; t += st;
    float od = 0., s = H*.055; vec3 g = p; for(int k=0;k<6;k++){ g += L*s; float hh = (length(g)-R0-TB)/H; if(hh>1.) break; od += yog(g,hh,k<2)*s; s *= 1.75; } od *= sg;
    vec3 gun = sonra*(f0*exp(-od)+f1*.55*exp(-od*.32)+f2*.42*exp(-od*.085)); float pd = 1.-.75*exp(-y*3.2-h*1.4);   // kenarda ışık daha az birikir: karnabahar dokusu
    vec3 am = mix(aA,aT,smoothstep(0.,.9,h))*(.55+.45*h); vec3 S = gun*mix(1.,pd,.75*(1.-max(mu,0.)))+am*.92+uBv.w*vec3(.75,.85,1.1)*exp(-h*2.)*3.; float a = exp(-y*sg*st); c += S*(1.-a)*T; uz += (t-uz)*(1.-a)*T/max(1.-T*a,1e-3); T *= a; if(T<.008){ T = 0.; break; } } }
  float at = exp(-max(uz-1500.,0.)/(26000./uBv.z)); c *= at; T = mix(1.,T,at);
  if(uBu.w>.01&&T>.01&&d.y>.01){ float tc = kr(p0,d,R0+7800.); vec2 u = (p0+d*tc).xz*.000030+uBv.xy*.000022; vec2 bk = (vec2(texture(tGur,u*.5).r,texture(tGur,u*.5+.4).g)-.5)*.11; float l = texture(tGur,(u+bk)*vec2(.45,2.1)).r*.45+texture(tGur,(u+bk)*vec2(1.3,8.3)+.3).g*.32+texture(tGur,(u+bk*1.3)*vec2(3.1,27.)).b*.23, m = smoothstep(.36,.66,texture(tGur,u*.33+.7).b); float a = smoothstep(.47-.12*uBu.w,.86,l)*m*uBu.w*.62*smoothstep(.02,.16,d.y);
    vec3 S = sonra*(f0*.45+f1*.5+.05)+uYk*.55; c += S*a*T; T *= 1.-a; }
  o = vec4(any(isnan(c)) ? vec3(0.) : min(c,vec3(50.)),T); }
