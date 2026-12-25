// deniz: kesit düzlemi (uDz.x) önünde hava, arkasında su. Işık suya girince kırılır, derinlikle ve yolla sönümlenir.
layout(std140) uniform Sahne { vec4 uDz; vec4 uDt; vec4 uDal[4]; vec4 uAb; vec4 uGo; vec4 uS0; vec4 uS1; vec4 uLs; vec4 uDm; vec4 uGd; vec4 uSa; };
// uDz: kesit z, zaman, taban haritası x0, 1/en | uDt: harita z0, 1/boy, kostik gücü, huzme gücü | uDal: kx, kz, hız, genlik | uAb: ışığın derinlikle sönümü | uGo: görüş sönümü, bulanıklık | uS0/uS1: sığ ve derin su rengi | uLs: suda güneş yönü | uDm: hava pusu | uGd: keskin gök diliminin yönü, eni, tabanı, boyu (radyan; en 0: yok) | uSa: suyun asgari kalınlığı (m), kesit yüzünde kostik, zerre boyu
uniform highp sampler2D tTaban; uniform sampler2D tKos; uniform sampler2D tEnv;
float tabanY(vec2 q){ return textureLod(tTaban,vec2((q.x-uDz.z)*uDz.w,(q.y-uDt.x)*uDt.y),0.).r; }
vec4 dalga(vec2 q){ float y = 0.; vec2 d = vec2(0.); float k = clamp(.2-tabanY(q)*.22,.12,1.)*(1.-.7*smoothstep(40.,160.,uDz.x-q.y)); for(int i=0;i<4;i++){ vec4 w = uDal[i]; float a = dot(w.xy,q)+w.z*uDz.y+float(i)*1.7; y += w.w*sin(a); d += w.xy*w.w*cos(a); } return vec4(y*k,d*k,k); }
vec3 gokR(vec3 r, float lod){ vec3 c = textureLod(tEnv,vec2(.5+atan(r.z,r.x)/6.2831853,.5+asin(clamp(r.y,-1.,1.))/3.1415927),lod).rgb; return c*c*12.*uAmb.rgb; }
#ifdef GOKD
uniform sampler2D tGokd;
// görünen gök: kameranın baktığı dilim keskin dokudan, dışı yansıma göğünden; bulutlar ağır ağır kayar
vec3 gokB(vec3 r){ vec3 e = gokR(r,0.); if(uGd.y<=0.) return e; float a = atan(r.z,r.x)-uGd.x, y = asin(clamp(r.y,-1.,1.)); a += .07*sin(uDz.y*.012); vec2 u = vec2(.5+a/uGd.y,(y-uGd.z)/uGd.w); vec3 c = texture(tGokd,clamp(u,vec2(.002),vec2(.998))).rgb; c = c*c*4.*uAmb.rgb; return mix(c,e,max(smoothstep(.44,.5,abs(u.x-.5)),smoothstep(.93,1.,u.y))); }
#endif
// suyun kendi rengi: y derinliğinde, rd yönüne bakınca biriken saçılma
vec3 suRenk(float y, vec3 rd){ float d = max(-y,0.); vec3 c = mix(uS1.rgb,uS0.rgb,exp(-d*.075)); c *= exp(-d*uS1.w); c *= mix(.62,1.55,smoothstep(-.75,.95,rd.y)); float s = max(dot(rd,uLs.xyz),0.); return c*(1.+1.4*s*s*s); }
float kostikH(vec2 q, float s){ vec2 a = q*.085*s+uDz.y*vec2(.013,.009), b = q*.071*s*mat2(.8,.6,-.6,.8)-uDz.y*vec2(.010,.014); return min(texture(tKos,a).r,texture(tKos,b).g)*4.; }
float kostik(vec3 p){ float d = max(-p.y,0.); vec2 q = p.xz+uLs.xz/uLs.y*d; float k = kostikH(q,1.); k = k*1.55+.12; float s = clamp(d*.4,0.,1.)*(1.-smoothstep(9.,40.,d)*.82)*uDt.z*mix(1.,uSa.y,smoothstep(uDz.x-1.6,uDz.x-.2,p.z)); return mix(1.,k,s); }
vec3 isikSon(float d){ return exp(-uAb.rgb*d*1.12); }
#ifndef KALIN
#define KALIN 1.
#endif
// bakış yolu: kesite ya da yüzeye girdiği yerden p'ye kadar su
vec3 denizSis(vec3 c, vec3 p, float su){ vec3 e = uCam.xyz; vec3 g = p-e; float t = e.z>uDz.x ? clamp((uDz.x-e.z)/min(g.z,-1e-3),0.,1.) : 0.; vec3 a = e+g*t; float L = length(p-a); vec3 rd = normalize(g);
  if(su<.5){ float T = exp(-L*uDm.w); return mix(uDm.rgb,c,T); }
  if(a.y>0.&&p.y<0.){ a = mix(a,p,a.y/(a.y-p.y)); L = length(p-a); }
  L += KALIN*uSa.x*smoothstep(0.,1.6,-p.y); vec3 T = exp(-uGo.rgb*L); float ym = min(a.y+rd.y*min(L*.45,31.5),-.05); return c*T+suRenk(ym,rd)*(1.-T); }
#ifndef KOSE
// sualtı ve su üstü yüzey ışığı
vec3 denizIsik(vec3 p, vec3 alb, vec3 n, vec3 g, float rough, float metal, float ao, float ten, float golge, out float su){
  vec4 w = dalga(p.xz); float d = w.x-p.y; su = smoothstep(-.02,.05,d); vec3 v = normalize(uCam.xyz-p); float nv = max(dot(n,v),.03);
  float isl = smoothstep(-.9,.1,d)*(1.-su); alb *= 1.-.32*isl; rough = mix(rough,min(rough,.22),isl*.8);
  vec3 L = normalize(mix(uSun.xyz,uLs.xyz,su)); float nl = dot(n,L); vec3 son = mix(vec3(1.),isikSon(max(d,0.)),su);
  vec3 gun = uSunCol.rgb*son*mix(1.,kostik(p)*.92,su)*golge; float df = mix(max(nl,0.),clamp((nl+.28)/1.28,0.,1.),max(su*.55,ten));
  vec3 ust = mix(gokR(normalize(n+vec3(0.,.35,0.)),7.)*1.05,(uS0.rgb*2.1+vec3(.10,.13,.13))*son*(.34+.66*smoothstep(-.7,.9,n.y))+suRenk(p.y,n)*.9,su);
  float yer = clamp(tabanY(p.xz)-p.y+4.,0.,4.)*.25; ust += uSunCol.rgb*son*vec3(.36,.31,.22)*max(-n.y,0.)*yer*.22;
  vec3 f0 = mix(vec3(.035),alb,metal), dif = alb*(1.-metal*.9); vec3 h = normalize(v+L); float a = max(filtreliAlfa(n,rough),.03); vec3 F = fresnelSchlick(f0,max(dot(v,h),0.));
  vec3 c = dif*(ust*ao+gun*df)+F*ggx(max(dot(n,h),0.),max(nl,0.),nv,a)*gun*max(nl,0.)*mix(1.,.55,su);
  vec3 r = reflect(-v,n); vec3 hav = gokR(vec3(r.x,abs(r.y),r.z),2.+rough*6.), ic = suRenk(p.y,r)*1.1+uS0.rgb*son*smoothstep(.35,.95,r.y)*2.4; float so = clamp(pow(nv+ao,exp2(-16.*rough-1.))-1.+ao,0.,1.);
  return c+mix(hav,ic,su)*envBRDF(f0,rough,nv)*so; }
float golgeAl(vec3 p, vec3 n){ vec4 s = uShadowM*vec4(p+n*.09,1.); vec3 q = s.xyz; vec2 e = abs(q.xy-.5); if(max(e.x,e.y)>.49||q.z>.999||q.z<0.) return 1.; float t = uSun.w*2.2, r = 0.;
#ifdef HQ
  for(int i=0;i<8;i++){ float a = float(i)*2.4, m = sqrt((float(i)+.5)/8.)*2.2*t; r += texture(tShadow,vec3(q.xy+vec2(cos(a),sin(a))*m,q.z)); } r *= .125;
#else
  r = (texture(tShadow,vec3(q.xy+vec2(-t,-t),q.z))+texture(tShadow,vec3(q.xy+vec2(t,-t),q.z))+texture(tShadow,vec3(q.xy+vec2(-t,t),q.z))+texture(tShadow,vec3(q.xy+vec2(t,t),q.z)))*.25;
#endif
  return mix(r,1.,smoothstep(.40,.49,max(e.x,e.y))); }
#endif
