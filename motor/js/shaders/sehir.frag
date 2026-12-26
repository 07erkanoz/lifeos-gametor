#ifdef AGAC
#define MRK
#else
#define MRK centroid
#endif
centroid in vec3 vP; centroid in vec3 vN; MRK in vec2 vUV; centroid in float vD; centroid in float vAO; flat in vec4 vR; flat in ivec4 vE; flat in ivec2 vK; layout(location=0) out vec4 o;
uniform sampler2DArray tGA, tGN; uniform float uKaro[16]; uniform sampler2D tTabela; uniform vec4 uPen[16]; uniform vec4 uIsik[64]; // uIsik: trafik ışıkları (evre, renk)
#include "gurultu.glsl"
uniform sampler2DArray tCA, tCE, tCN; uniform sampler2D tPano; uniform vec4 uCephe[16]; // fotoğraf cephe: karo boyu (m), sütun, kat, yarım hücre kayması
uniform float uKirli; uniform int uAltN; uniform vec4 uAlt[40];
// araç altı: gövdenin izdüşümü göğü kapatır, kenarda yumuşar
float altKaranlik(vec2 p){ float o = 1.; for(int i=0;i<20;i++){ if(i>=uAltN) break; vec4 a = uAlt[i*2]; vec2 d = p-a.xy; if(dot(d,d)>50.) continue; vec4 b = uAlt[i*2+1]; vec2 l = abs(vec2(d.x*b.x-d.y*b.y,d.x*b.y+d.y*b.x))-a.zw+vec2(.12,.22); float m = length(max(l,0.))+min(max(l.x,l.y),0.); o *= 1.-.80*(1.-smoothstep(-.28,.60,m)); } return o; }
 uniform sampler2D tAyna; uniform vec4 uAyna;   // düzlem aynası: 1/ekran boyu, açık mı, yolun kotu
// yağmur damlalarının su yüzünde açtığı halkalar (eğim)
vec2 halka(vec2 p, float t){ vec2 r = vec2(0.); for(int k=0;k<2;k++){ vec2 q = p*(2.6+float(k)*1.9)+float(k)*13.7, i = floor(q), f = fract(q)-.5; float h = fract(sin(dot(i,vec2(127.1,311.7)))*43758.5453), z = t*(1.1+.5*h)+h*7., ph = fract(z), h2 = fract(h*57.3+floor(z)*.619); f -= (vec2(h2,fract(h2*31.7))-.5)*.55; float d = length(f), y = ph*.42; r += f/max(d,.02)*sin((d-y)*70.)*smoothstep(.055,0.,abs(d-y))*(1.-ph)*(1.-ph); } return r; }
// ıslak yüzeyde görüntü bakış yönünde uzar: birikintide keskin, ince suda dağınık
vec3 aynaOku(vec2 e, float pur, float uz){ vec3 c = vec3(0.); vec2 u = gl_FragCoord.xy*uAyna.xy+e; float yay = pur*mix(.04,.10,smoothstep(40.,4.,uz)), l = .6+pur*3.6, w = 0., jt = fract(52.9829189*fract(dot(gl_FragCoord.xy,vec2(.06711056,.00583715)))); for(int i=0;i<6;i++){ float k = (float(i)+jt)/6.*2.-1., g = 1.-.75*k*k; c += min(textureLod(tAyna,u+vec2(k*yay*.10*(mod(float(i),2.)*2.-1.),k*yay),l).rgb,vec3(3.2))*g; w += g; } return c/w; }
#ifdef AGAC
uniform sampler2DArray tAgac, tKabuk, tYap; in float vTon;
#endif
// camın arkasındaki oda (blender/ic_mekan.py): renk RGB'de, camdan uzaklık alfada; ışın uzaklıkta yürür, gerçek derinlik verir. p: oda içinde yer (x ortadan, y yerden), v.z içeri
#ifndef AGAC
uniform sampler2D tIc; uniform float uDuk[32];
vec3 icMekan(vec2 p, vec3 v, int no, bool duk, float ayna, float lod){
  vec4 b = duk ? vec4(4.2,3.1,5.,4.) : vec4(3.6,2.7,3.8,3.4); p.x *= ayna; v.x *= ayna; vec2 d = v.xy/max(v.z,.05), h = b.xy*.5, e = vec2(p.x,p.y-h.y); vec2 zz = (sign(d)*h-e)/(sign(d)*max(abs(d),vec2(1e-4))); float zm = clamp(min(zz.x,zz.y),0.,b.z);
  vec2 bo = duk ? vec2(.25,.34375) : vec2(.125,.25), k0 = duk ? vec2(float(no&3)*.25,no<4 ? .65625 : .3125) : vec2(float(no)*.125,.0625), ic = vec2(exp2(lod)*.75)/vec2(4096.,2048.); vec2 lo = k0+ic, hi = k0+bo-ic; float n = vD>45. ? 5. : 15., z0 = 0.; bool on = true; vec2 uv = k0;
  #define ICUV(z) clamp(k0+bo*((e+d*(z))*b.w/(b.w+(z))/b.xy+.5),lo,hi)
  #define ICZ(u) (texelFetch(tIc,ivec2((u)*bs),dl).a*b.z)   /* uzaklık yumuşatılmaz: eşya kenarı arkadaki duvara bağlanmasın */
  int dl = int(max(lod-.7,0.)); vec2 bs = vec2(textureSize(tIc,dl));
  // önden arkaya geçiş aranır; geçişte yüzey yoksa ışın eşyanın arkasından geçmiştir, yürümeye devam eder (eşya arkaya uzamaz)
  for(float i=0.;i<=n;i++){ float z = zm*i/n; uv = ICUV(z); if(z<ICZ(uv)){ on = true; z0 = z; continue; }
    if(on){ float t = z, x0 = z0; for(int k=0;k<5;k++){ float m = mix(x0,t,.5); if(m-ICZ(ICUV(m))>=0.) t = m; else x0 = m; } uv = ICUV(t); if(t-ICZ(uv)<.04+zm/n*.06||i==0.) return textureLod(tIc,uv,lod).rgb; } on = false; }
  // resimde görünmeyen yer: aynı odanın eşyasız, bulanık arka planı (alttaki şerit)
  uv = ICUV(zm); if(abs(zm-ICZ(uv))<.22) return textureLod(tIc,uv,lod).rgb; uv = (e+d*zm)*b.w/(b.w+zm)/b.xy+.5; return textureLod(tIc,vec2((float(duk ? no : no+8)+clamp(uv.x,.01,.99))*.0625,clamp(uv.y,.02,.98)*.0625),0.).rgb; }
#endif
#ifndef AGAC
uniform float uYer; uniform vec4 uDeniz;   // semt: zemin haritası (tPano yuvasında) kenarı m; deniz: kot, dalga, köpük, berraklık
vec4 yerOku(vec2 p){ return texture(tPano,p/uYer+.5); }
// dalga eğimi: rüzgâr denizi, üst üste kayan üç ölçek; uzakta küçük dalga ortalamaya karışır
vec2 dalgaEg(vec2 p, float t, float uz){ vec2 e = vec2(0.); float w = .42, a = .046, y = .55; p += (vec2(gur(p*.013+t*.004),gur(p*.013+7.-t*.004))-.5)*8.; for(int i=0;i<9;i++){ float yy = y+sin(float(i)*2.4)*(.55+.10*float(i)); vec2 d = vec2(cos(yy),sin(yy)); float f = dot(p,d)*w+t*sqrt(9.81*w)*.55+float(i)*1.7, k = clamp(1.35-uz*w*.0105,0.,1.); e += d*cos(f+.35*sin(f))*a*k; w *= 1.52; a *= .93; }
  float n1 = clamp(1.-uz*.018,0.,1.); vec2 u = p*1.3+t*.16; float c = gur(u); e += (vec2(gur(u+vec2(.10,0.)),gur(u+vec2(0.,.10)))-c)*.55*n1; return e*(.55+.9*gur(p*.017+t*.006)); }
#endif
vec3 duz(vec3 v){ float l = dot(v,v); return l>1e-20 ? v*inversesqrt(l) : vec3(0.,1.,0.); }   // sıfır uzunlukta normalize NaN verir, ışıma onu parlak noktaya çevirir
void main(){
#ifdef AGAC
  vec2 gx = dFdx(vUV), gy = dFdy(vUV); vec3 px3 = dFdx(vP), py3 = dFdy(vP);   // türevler dallanmadan önce alınır; dal içinde tanımsızdır (Adreno en küçük düzeyi okuyup yaprağı siliyordu)
  if(vK.y>=11){ vec3 c0, w = vec3(vUV,float(vK.x)), V = normalize(vP-uCam.xyz), n = duz(vN); vec4 y = vK.y==11 ? textureGrad(tAgac,w,gx,gy) : vK.y==12 ? vec4(textureGrad(tKabuk,w,gx,gy).rgb,1.) : textureGrad(tYap,w,gx,gy); float gu = yaprakGurG(vUV*2048.,gx*2048.,gy*2048.,vUV.x>=0. ? float(vK.x) : 0.);
    if(vK.y!=12 && vD<2.6 && fract(52.9829189*fract(dot(gl_FragCoord.xy,vec2(.06711056,.00583715))))>smoothstep(.9,2.6,vD)) discard;   // kameraya değen yaprak seyrelir, görüşü kapatmaz
    if(vK.y==11){ float kk = abs(dot(duz(cross(px3,py3)),V));  if(kk<.08+.22*gu) discard; }   // yandan görünen kart çizgi gibi uzamasın
    if(y.a<(vK.y==11 ? kesimYG(gx*2048.,gy*2048.,gu) : .4)) discard;
    float vis = dynShadow(vP+uSun.xyz*(vK.y==11?.14:.06)), ao = clamp(vK.y==11 ? vAO*vAO*1.05 : vAO,0.,1.); vec3 a = y.rgb;
    if(vK.y==12){ vec3 g = duz(cross(dFdx(vP),dFdy(vP))); a *= (vK.x==2 ? .72 : 1.1)*mix(1.,.65,uHava.y); c0 = gokSis(shade(vP,a,n,mix(.9,.5,uHava.y),0.,ao,gokAmbY(n,vP),vis),vP); o = vec4(any(isnan(c0))||any(isinf(c0)) ? a*uUfuk.rgb*.3 : min(c0,vec3(12.)),vD); return; }
    if(vK.y==11) a *= vec3(.39,.43,.36)*(.72+.56*gur(vP.xz*.9+vP.y*.7)); a *= vK.x==0 ? vec3(1.12,1.04,.80) : vK.x==1 ? vec3(.74,.76,.72) : vec3(.60,.66,.70); a *= mix(vec3(.98,1.,.95),vec3(1.22,1.10,.85),vTon)*mix(1.,.8,uHava.y); if(vK.y==13){ vec3 g = duz(cross(dFdx(vP),dFdy(vP))); if(dot(g,V)>0.) g = -g; n = normalize(n+g*.9); }
    a = mix(vec3(dot(a,vec3(.3,.6,.1))),a,.74); vec3 ab = gokAmbY(normalize(n+vec3(0.,.35,0.)),vP); ab = mix(ab,vec3(dot(ab,vec3(.3,.6,.1))),.35);   // yaprak cila değildir: gökyüzünü yansıtmaz, ışığı dağıtır ve biraz geçirir
    vec3 c = a*(ab*uAmb.rgb*ao*1.1+uSunCol.rgb*vis*.85*max(dot(n,uSun.xyz)*.8+.2,0.)+lambaIsik(vP,n)*mix(.5,1.,ao)+farIsik(vP,n)); c += a*vec3(1.05,1.2,.45)*uSunCol.rgb*mix(vis,1.,.18)*(.22+.55*pow(max(dot(V,uSun.xyz)*.5+.5,0.),4.))*(.25+.75*ao)*(vK.y==11 ? .8 : 1.); c0 = gokSis(c,vP); o = vec4(any(isnan(c0))||any(isinf(c0)) ? a*uUfuk.rgb*.3 : min(c0,vec3(12.)),vD); return; }
#endif
  vec3 n = normalize(vN), N = n, V = normalize(vP-uCam.xyz); int k = vK.x, t = vK.y; vec3 alb; float rough = .8, metal = 0., ao = clamp(vAO,0.,1.) /* ince yüzeyde kenar yumuşatma sınırın dışına taşırır */, wet = uHava.y; vec3 ek = vec3(0.); float cam = 0.; vec2 dx, dy, uv; float ks = 1./uKaro[k];
  bool yatay = abs(n.y)>.6||t==16; float gece = uGAyar.w;
  if(t==1||t==2||t==3||t==16||yatay) uv = vec2(vP.x,-vP.z)*ks; else uv = vUV*ks; dx = dFdx(uv); dy = dFdy(uv);
#ifndef AGAC
  if(t==17){ // deniz: derinliğe göre renk, dipteki kum, kıyıya vuran köpük, göğün yansıması
    float kd = (max(abs(vP.x),abs(vP.z))<uYer*.5 ? yerOku(vP.xz).a : 0.)*64.-32., zz = uCam.w, der = clamp(-kd,0.,32.), da = uDeniz.y; vec2 e = dalgaEg(vP.xz,zz,vD); float sig = smoothstep(0.,14.,der); vec3 Nd = normalize(vec3(-e.x*da*mix(.55,1.,sig),1.,-e.y*da*mix(.55,1.,sig)));
    float nv = max(dot(-V,Nd),.02), F = .02+.98*pow(1.-nv,5.)*mix(1.,.62,smoothstep(40.,500.,vD)); vec3 rf = reflect(V,Nd); rf.y = abs(rf.y)+.01; vec3 gk = textureLod(tProbeA,rf,clamp(.6+vD*.012,0.,3.)).rgb; float vis = golgeN(vP+vec3(0.,.1,0.),vec3(0.,1.,0.)); vec3 gun = uSunCol.rgb*vis, amb = gokAmbY(vec3(0.,1.,0.),vP);
    float yol = der*.13/max(nv,.35)*1.6; vec3 em = exp(-vec3(.62,.13,.10)*yol*uDeniz.w); vec2 kuv = vP.xz-V.xz/max(-V.y,.15)*der*.06; vec3 dip = texture(tGA,vec3(kuv*.33+e*.15,1.)).rgb*vec3(1.05,1.,.9); float ca = pow(1.-abs(gur(kuv*.55+zz*.05)-gur(kuv*.61-zz*.043)),14.); dip *= .8+ca*.55*exp(-der*.12); float ot = smoothstep(.55,.72,gur(kuv*.035+4.))*smoothstep(3.,11.,der); dip = mix(dip,vec3(.045,.060,.035),ot*.8);
    vec3 su = mix(vec3(.010,.085,.100),vec3(.004,.030,.058),smoothstep(6.,32.,der)); vec3 c = dip*(amb*.7+gun*.8)*em*.62+su*(amb*.9+gun*.75)*(1.-em);
    c = mix(c,gk,F*.96); vec3 h = normalize(uSun.xyz-V); float pl = pow(max(dot(Nd,h),0.),mix(900.,140.,smoothstep(10.,250.,vD))); c += gun*pl*mix(9.,1.4,smoothstep(10.,250.,vD));
    float w1 = sin(zz*.62+gur(vP.xz*.035)*7.), on = .9+1.1*w1, kg = gur(vP.xz*.55+vec2(zz*.03,0.))*.6+gur(vP.xz*2.1-zz*.05)*.4, kop = smoothstep(.75,.05,abs(der-on*.8-kg*.9))*smoothstep(.40,.62,kg)+smoothstep(.45,.0,der)*smoothstep(.30,.55,kg); float w2 = fract(zz*.055+gur(vP.xz*.02)*1.4), cz = 15.*(1.-w2)+1.; kop += smoothstep(.6,.0,abs(der-cz-kg*2.5))*smoothstep(.44,.66,kg)*smoothstep(1.,.75,w2)*smoothstep(0.,.25,w2)*.8; kop += smoothstep(.80,.93,gur(vP.xz*.11+zz*.02)*.55+gur(vP.xz*.9)*.45)*smoothstep(1.5,2.6,da)*sig; c = mix(c,vec3(.86,.89,.90)*(amb+gun*.85),clamp(kop*uDeniz.z,0.,.92));
    o = vec4(min(gokSis(c,vP),vec3(40.)),vD); return; }
#endif
  vec4 a, r;
  if(k==0||k==1||k==4||k==5||k==10||k==11){ float kk = gur(uv*.31+float(k))*9., i0 = floor(kk), f0 = fract(kk); vec2 o1 = sin(vec2(3.,7.)*(i0+1.)), o2 = sin(vec2(3.,7.)*(i0+2.)); vec4 a1 = textureGrad(tGA,vec3(uv+o1,float(k)),dx,dy), a2 = textureGrad(tGA,vec3(uv+o2,float(k)),dx,dy); float ka = smoothstep(.25,.75,f0-.12*dot(a1.rgb-a2.rgb,vec3(1.))); a = mix(a1,a2,ka); r = mix(textureGrad(tGN,vec3(uv+o1,float(k)),dx,dy),textureGrad(tGN,vec3(uv+o2,float(k)),dx,dy),ka); }
  else { a = textureGrad(tGA,vec3(uv,float(k)),dx,dy); r = textureGrad(tGN,vec3(uv,float(k)),dx,dy); } vec3 rk = vR.rgb*vR.rgb;
  vec3 B = yatay ? vec3(0.,0.,-1.) : vec3(0.,1.,0.), Tg = yatay ? vec3(1.,0.,0.) : normalize(cross(B,n)); 
  if(t<=3||t==5){ // tekrar kırma: büyük ölçekli ton farkı
    vec2 q = yatay ? vP.xz : vec2(vUV.x+vR.a*37.,vP.y); float g = gur(q*.043)*.6+gur(q*.17+7.)*.4; a.rgb *= .86+.28*g; vec2 nm = (r.xy*2.-1.)*1.7; N = normalize(n*1.1+Tg*nm.x+B*nm.y); rough = r.z; ao *= mix(1.,r.w,.8); }
  alb = a.rgb;
#ifndef AGAC
  if(t==16){ // gerçek harita zemini: toprak, kum, seyrek ot, taş yol; sınırlar gürültüyle doğal kırılır
    vec4 y = yerOku(vP.xz); float g1 = gur(vP.xz*.31), g2 = gur(vP.xz*1.9), g3 = gur(vP.xz*.043), nz = (g1*.35+g2*.65)-.5, kd = y.a*64.-32.; vec2 q = vec2(vP.x,-vP.z), dq = dFdx(q), eq = dFdy(q);
    #define KAT(L,s) textureGrad(tGA,vec3(q*(s),L),dq*(s),eq*(s))
    #define KATN(L,s) textureGrad(tGN,vec3(q*(s),L),dq*(s),eq*(s))
    vec4 kA = KAT(1.,.5), oA = KAT(11.,.5), yA = KAT(3.,.42), nT = r, nK = KATN(1.,.5), nY = KATN(3.,.42); a.rgb = mix(a.rgb,KAT(8.,.131).rgb,.45);
    float yol = smoothstep(.492,.508,y.r+nz*.012), kum = smoothstep(.44,.56,y.g+nz*.16), ot = smoothstep(.40,.64,max(y.b,.30)+(g3-.5)*.85+nz*.50)*(1.-kum);
    vec3 top = mix(vec3(dot(a.rgb,vec3(.3,.55,.15))),a.rgb,.42)*(.72+.50*g3+.16*(g1-.5))*vec3(1.12,1.06,.95), ota = oA.rgb*mix(vec3(.62,.60,.30),vec3(.40,.52,.24),g3)*1.15; ota = mix(ota,vec3(.105,.130,.042)*(.70+.60*g2)*(.8+.4*g1),smoothstep(6.,24.,vD)*.75); alb = mix(top,ota,ot); alb = mix(alb,kA.rgb*vec3(1.08,1.02,.92)*(.92+.16*g1),kum); vec4 nm = mix(nT,nK,kum); float bk = (1.-smoothstep(.0,.05,abs(y.r-.475)))*(1.-yol); alb *= 1.-.28*bk;
    vec3 tas = yA.rgb*(1.22+.36*g3)*(.90+.18*g1)*vec3(1.05,1.,.92); tas = mix(tas,top*.9,smoothstep(.535,.50,y.r+nz*.05)*.55); alb = mix(alb,tas,yol); nm = mix(nm,nY,yol); rough = nm.z; ao *= mix(1.,nm.w,.7); vec2 m2 = (nm.xy*2.-1.)*mix(1.3,1.,yol); N = normalize(n+Tg*m2.x+B*m2.y);
    float isl = smoothstep(3.4,.6,kd+nz*1.6-.9*sin(uCam.w*.62+gur(vP.xz*.035)*7.)*.5)*(1.-yol); alb *= mix(1.,.50,isl); rough = mix(rough,.30,isl); if(kd<0.) alb *= mix(vec3(1.),vec3(.45,.75,.75),clamp(-kd*.12,0.,1.)); }
#endif
  if(t==0||t==5){ alb = a.rgb*rk*(k==6||k==7 ? 1. : 1.75); float y = vP.y; float kir = gur(vec2(vUV.x*1.7+vR.a*9.,vP.y*.13))*gur(vec2(vUV.x*6.,vP.y*.35+vR.a*5.)); alb *= mix(.82,1.,smoothstep(.0,.7,kir*2.3+.12))*mix(.62,1.,smoothstep(-.1,1.3,y+gur(vec2(vUV.x*2.,1.))*.8));
    float u = vUV.x+vR.a*31., eski = .35+.65*fract(vR.a*7.31), l1 = gur(vec2(u*.33,y*.41)), ak = smoothstep(.50,.86,gur(vec2(u*4.3,y*.16))*.86+gur(vec2(u*13.,y*.5))*.14); alb *= mix(vec3(1.),vec3(.80,.77,.71),smoothstep(.42,.75,l1)*eski*.5); alb *= mix(vec3(1.),vec3(.62,.58,.52),ak*eski*.32); rough = mix(rough,.95,ak*.5);
    if(uCephe[0].x>0.&&gece>.02&&vR.a<.99&&!yatay){ float se = fract(vR.a*13.37+.11); vec3 rc = se<.30 ? vec3(1.,.74,.46) : se<.42 ? vec3(.42,.66,1.) : se<.50 ? vec3(1.,.42,.70) : vec3(0.); float su = .45+.55*pow(.5+.5*cos(vUV.x*1.9),3.); ek += alb*rc*gece*uUfuk.w*su*(.62*exp(-max(y-3.6,0.)*.15)*smoothstep(3.2,4.6,y)); } }   // merkezde bazı cepheler alttan aydınlatılır
  else if(t==1&&k==11){ alb = a.rgb*mix(vec3(.30,.45,.26),vec3(.44,.52,.29),gur(vP.xz*.03))*(.75+.5*gur(vP.xz*.5)); float uz = smoothstep(90.,320.,vD); alb = mix(alb,mix(vec3(.040,.062,.024),vec3(.120,.118,.058),smoothstep(.42,.62,gur(vP.xz*.009)*.6+gur(vP.xz*.041)*.4))*(.8+.4*gur(vP.xz*.11)),uz*.9); }
  else if(t==8){ alb = rk*(.75+.5*a.a); rough = k==15 ? .42 : .75; metal = 0.; }
  else if(t==1&&(k==2||k==3)){ float l = gur(vP.xz*.37)*.6+gur(vP.xz*2.3)*.4; alb *= mix(vec3(.80),vec3(.94,.92,.90),smoothstep(.28,.70,l)); }
  if(t==2||t==3){ // asfalt: şerit çizgileri, tekerlek izi, yama, su birikintisi
    alb *= k==1 ? .40 : .52; float x = abs(vUV.x), en = float(vE.y)/32., sr = float(vE.x), pk = float(vE.z)/32., top = sr*en, fx = max(fwidth(vUV.x),.004), asin = smoothstep(.28,.62,gur(vP.xz*1.3)*.55+a.a*.45), cz = 0.;
    float st = mod(x,en); if(x<top){ float iz = exp(-pow((abs(st-en*.5)-.82)/.27,2.)); alb *= 1.-.13*iz; rough -= .10*iz; alb *= 1.-.22*exp(-pow((st-en*.5)/.3,2.))*gur(vec2(vUV.x*2.,vP.x*.2+vP.z*.2)); }
    float ym = smoothstep(.71,.725,gur(floor(vP.xz*.18)*.37+.5))*step(.1,fract(vP.x*.18))*step(.1,fract(vP.z*.18)); alb *= 1.-.12*ym; alb *= mix(vec3(.84),vec3(1.08),gur(vP.xz*.11)*.6+gur(vP.xz*.7)*.4); { float yg = smoothstep(.70,.88,gur(vec2(vUV.x*.9,vUV.y*.45)+17.)); alb *= 1.-.2*yg; rough -= .18*yg; vec2 rg = vec2(abs(vUV.x)-en*.5,mod(vUV.y,31.)-9.); float rd = length(rg); if(t==2&&rd<.36){ float iz = step(.30,rd)*step(rd,.325), ku = step(.25,fract(rg.x*11.))*step(.25,fract(rg.y*11.)); alb = vec3(.10,.095,.09)*(iz>.5?.3:.7+.5*ku); rough = .62; metal = .15; } }   // çatlak, yağ izi, rögar
    if(t==2){ float w = .06; if(sr>1.){ cz = smoothstep(w+fx,w,abs(x-.12)); for(int i=1;i<4;i++) if(float(i)<sr) cz = max(cz,smoothstep(w+fx,w,abs(x-float(i)*en))*max(step(mod(vUV.y,9.),3.),float((vE.w&2)>>1))); } else cz = smoothstep(w+fx,w,x)*max(step(mod(vUV.y,9.),3.),float((vE.w&2)>>1)); if(pk>.1) cz = max(cz,smoothstep(.04+fx,.04,abs(x-top))*.8); else cz = max(cz,smoothstep(w+fx,w,abs(x-top+.18))); }
    else cz = smoothstep(.27+fx,.27,abs(mod(vUV.x+.5,1.)-.5))*step(x,top+pk-.15);
    { float yk = smoothstep(16.,3.,vD); if(yk>0.){ vec4 d2 = texture(tGA,vec3(uv*4.3+.37,float(k))); vec2 m2 = texture(tGN,vec3(uv*4.3+.37,float(k))).xy*2.-1.; alb *= mix(1.,clamp(d2.g/.16,.45,1.7),yk*.55); N = normalize(N+(Tg*m2.x+B*m2.y)*yk*.8); } }   // yakında çakıl tanesi
    alb = mix(vec3(dot(alb,vec3(.3,.6,.1))),alb,.45); alb = mix(alb,vec3(.62,.61,.58),cz*(1.-asin*.75)*.92); rough = mix(rough,.6,cz*.6);
  }
  // kullanılmış sokak: oluk çamuru, park yerinde yağ, kaldırımda sakız ve dökülmüş içecek
  if(uKirli>.01&&yatay&&(t==2||(t==1&&(k==2||k==3)))){ float yk = smoothstep(45.,12.,vD), g1 = gur(vP.xz*.55+3.), g2 = gur(vP.xz*3.1); vec3 toz = vec3(.235,.205,.165);
    if(t==2){ float x = abs(vUV.x), ken = float(vE.x)*float(vE.y)/32.+float(vE.z)/32., pk = float(vE.z)/32., d = ken-x; float ol = smoothstep(.75+.5*g1,.0,d)*(.35+.75*g2); alb = mix(alb,toz*.62,clamp(ol,0.,.8)*uKirli); rough = mix(rough,.95,ol*uKirli); alb = mix(alb,toz,.10*smoothstep(.45,.75,g1)*uKirli);
      if(pk>1.){ vec2 q = vec2(d-pk*.5,mod(vUV.y,5.6)-2.8); float h = hash1(floor(vUV.y/5.6)*3.7+sign(vUV.x)); vec2 e = q-vec2((h-.5)*.6,1.1); float yg = smoothstep(.62,.18,length(e*vec2(1.2,.8))+.45*(g2-.5)+.25*(gur(vP.xz*9.)-.5))*step(.35,h); alb *= 1.-.55*yg*uKirli; rough = mix(rough,.42,yg*.7*uKirli); } }
    else { vec2 q = vP.xz*2.6, i = floor(q), f = fract(q)-.5; float h = hash1(dot(i,vec2(1.31,7.17))), h2 = fract(h*57.1); f -= (vec2(fract(h*13.7),fract(h*31.3))-.5)*.7; float sk = step(.58,h)*smoothstep(.05+.045*h2,.02+.03*h2,length(f*vec2(1.,.8+.4*h2)))*yk; alb = mix(alb,vec3(.055,.052,.05)*(1.+h2),sk*.75*uKirli); float dk = smoothstep(.66,.80,gur(vP.xz*.83+31.)*.72+g2*.28); alb *= 1.-.30*dk*uKirli; alb = mix(alb,toz*.8,.22*smoothstep(.4,.8,g1)*uKirli); } }
  float suK = 0.; vec3 suN = n; if((t>=1&&t<=3)&&wet>.02){ // ince su tabakası, tekerlek izinde ve çukurda birikinti
    float bl = gur(vP.xz*.16)*.62+gur(vP.xz*.71)*.38, en = float(vE.y)/32., oluk = t==1 ? 0. : exp(-pow((abs(mod(abs(vUV.x),max(en,1.))-en*.5)-.82)/.42,2.)), su = smoothstep(.70-.24*wet-.09*oluk,.53-.24*wet-.09*oluk,bl+a.a*.10)*step(.3,wet)*(k==11?.12:1.); alb *= mix(1.,k==11 ? .7 : .33,wet); alb *= mix(1.,.55,su); rough = mix(rough,.30,wet*.85); rough = mix(rough,.05,su);
    float yk = smoothstep(26.,5.,vD)*uHLd.w; vec2 hk = yk>.02 ? halka(vP.xz,uCam.w)*yk*(.35+.65*su) : vec2(0.); N = normalize(mix(N,n,su*.96)+vec3(hk.x,0.,hk.y)*.35); suN = N; suK = wet*(k==11 ? .15 : 1.)*mix(.42,1.,su); if(uAyna.z>.5&&yatay&&abs(vP.y-uAyna.w)<.6) rough = max(rough,.62); else suK = 0.; }
  else if(wet>.02){ alb *= mix(1.,.72,wet); rough = mix(rough,.4,wet*.6); }
  // pencereler
  vec2 uvc = vUV, boy = vec2(vE.xy)/32.; float sd = vR.a; bool pencere = t==4||t==7; float kat = 1.;
  if(t==5){ int bi = vE.y>=20 ? vE.y-20 : vE.y; bool vit = vE.y>=20; vec4 pn = uPen[bi]; float bay = float(vE.x)/32., pay = float(vE.w)/100.; vec2 q = vec2(vUV.x-pay,vUV.y); float zh = vUV.y; vec2 h = vec2(floor(q.x/bay),0.); vec2 f; if(vit){ bay *= max(1.,floor(4.2/bay+.5)); h.x = floor(q.x/bay); f = vec2(q.x-h.x*bay,q.y); boy = vec2(bay-.35,2.6); vec2 e = f-vec2(.175,.42); if(all(greaterThan(e,vec2(0.)))&&all(lessThan(e,boy))){ pencere = true; uvc = e; } }
    else { float u0 = mod(zh-3.9,pn.w); h.y = floor((zh-3.9)/pn.w); f = vec2(q.x-h.x*bay,u0); boy = vec2(bay*pn.x,pn.z-pn.y); vec2 e = f-vec2(bay*(1.-pn.x)*.5,pn.y); if(q.x>0.&&all(greaterThan(e,vec2(0.)))&&all(lessThan(e,boy))){ pencere = true; uvc = e; } }
    sd = mod(vit ? float(vE.z)*7.+h.x*31. : float(vE.z)*13.+(h.y+1.)*37.+h.x*91.+5.,256.)/255.; if(vit) t = 7; }
  if(pencere){
    float fw = max(fwidth(uvc.x),fwidth(uvc.y)), ce = .055; vec2 kn = min(uvc,boy-uvc); float cer = 1.-smoothstep(ce,ce+fw,min(kn.x,kn.y)); float ort = t==7 ? abs(mod(uvc.x,max(boy.x/floor(boy.x/1.7+1.),.5))) : abs(uvc.x-boy.x*.5); if(boy.x>1.1&&(t==7||boy.x<3.2)) cer = max(cer,1.-smoothstep(ce*.6,ce*.6+fw,ort)); if(t!=7&&boy.y>1.9) cer = max(cer,1.-smoothstep(ce*.6,ce*.6+fw,abs(uvc.y-boy.y+.55)));
    vec3 Tx = normalize(cross(vec3(0.,1.,0.),n)); vec3 v = vec3(dot(V,Tx),V.y,-dot(V,n)); float yan = 0.; vec3 ic;
    float gun = 1.-gece, kapi = t==7&&boy.y>2.85 ? 1. : 0., lod = clamp(log2(max(fw,1e-5)*240.),0.,5.), h1 = hash1(sd*41.+.17), ayna = h1>.5 ? 1. : -1.; vec3 gun3 = uYukari.rgb, sicak = vec3(1.,.80,.56); float gu = max(dot(n,uSun.xyz),0.);
#ifndef AGAC
    if(t==7){ // dükkân: türü tabelası belirler (aynı tohum); ışıkları gündüz de yanar
      int no = int(uDuk[int(floor(hash1(sd*3.+.37)*31.99))]+.5); ic = icMekan(vec2((uvc.x/boy.x-.5)*4.2,(uvc.y+(kapi>.5 ? 0. : .42))*1.0),vec3(v.x*4.2/boy.x,v.yz),no,true,ayna,lod)*mix(.42,1.05,gece);
      if(kapi>.5){ float kx = abs(uvc.x-boy.x*.5); float kc = max(1.-smoothstep(.045,.045+fw,abs(kx-.56)),(1.-smoothstep(.05,.05+fw,abs(uvc.y-2.2)))); kc = max(kc,step(uvc.y,.12)*step(kx,.56)); float kol = step(abs(kx-.40),.018)*step(abs(uvc.y-1.1),.28)*step(uvc.x,boy.x*.5); cer = max(cer,kc); ic = mix(ic,vec3(.45)*(gun3*.4+.1),kol); } }
    else { // ev ve iş yeri: oda pencereden geniştir, pencere odanın bir parçasını gösterir
      bool ofis = vE.w==3||vE.w==7; float r2 = hash1(sd*7.3+.2), r3 = hash1(sd*17.3+.9), r4 = hash1(sd*31.+.4), g = max(1.,boy.x/3.3), py = uPen[clamp(t==5 ? int(vE.y) : int(vE.w),0,15)].y, yk = max(1.,(boy.y+py)/2.65); int no = int(floor(hash1(sd*13.7+.6)*7.99)); if(ofis) no = 5+int(floor(r2*1.99)); yan = step(1.-gece*(.60-.2*step(.8,r2)),hash1(sd*11.7+.41));
      vec2 op = vec2((uvc.x-boy.x*.5)/g+(r2-.5)*max(0.,3.3-boy.x/g),(uvc.y+min(py,.95))/yk); ic = icMekan(op,vec3(v.x/g,v.y/yk,v.z),no,false,ayna,lod); ic = ic*(gun3*.15*gun+mix(sicak,vec3(.9,.95,1.),step(.8,r4))*yan*gece*.95+.004);
      // perde camın 12 cm arkasında: kendi paralaksı var; kıvrımlar düzensiz, çoğu yanlara toplanmış
      vec2 pp = uvc+v.xy/max(v.z,.12)*.12; float u = pp.x, us = u*6.5+sd*37.; float kv = gur(vec2(us,uvc.y*.35+sd*9.)), kd = gur(vec2(us*2.7+3.,uvc.y*.2)); float kvr = smoothstep(.15,.85,kv*.68+kd*.32); vec3 per = r4<.55 ? mix(vec3(.70,.68,.63),vec3(.62,.56,.46),r2) : r4<.75 ? vec3(.42,.44,.45) : r4<.88 ? vec3(.36,.27,.21) : vec3(.24,.31,.33);
      vec3 pis = per*(gun3*.21+uSunCol.rgb*gu*golgeN(vP,n)*.11+sicak*yan*gece*.30)*(.62+.45*kvr); float ap = 0., se = 1.;
      if(ofis){ float ya = 1.-floor(r3*4.)*.24; ap = step(boy.y*ya,pp.y)*step(.12,r3); pis = vec3(.60,.61,.60)*(gun3*.22+uSunCol.rgb*gu*.07+vec3(.9,.95,1.)*yan*gece*.32)*(.96+.04*gur(vec2(pp.y*30.,1.))); se = .97; ap = max(ap,0.); }
      else if(r3<.26){ ap = 0.; } else if(r3<.62){ float ac = (.16+.26*r2)*boy.x*(1.+.10*sin(uvc.y*1.3+sd*8.)); float k0 = r4<.3 ? step(boy.x-ac*1.3,pp.x) : max(step(pp.x,ac),step(boy.x-ac,pp.x)); ap = k0; }   // iki yana toplanmış
      else if(r3<.80){ ap = 1.; se = .52+.20*kvr; pis = vec3(.78,.78,.75)*(gun3*.17+uSunCol.rgb*gu*golgeN(vP,n)*.08+sicak*yan*gece*.35)*(.8+.25*kvr); }   // tül: arkası seçilir
      else if(r3<.92){ float ya = boy.y*(.35+.5*r2); ap = step(ya,pp.y); pis = per*(gun3*.22+sicak*yan*gece*.32)*(1.-.35*smoothstep(ya+.05,ya,pp.y)); }   // stor
      else { ap = 1.; se = 1.; }   // kapalı perde
      ic = mix(ic,pis,ap*se); }
#else
    ic = gun3*.03; yan = 0.;
#endif
    // cam: göğü ve karşı kaldırımı hafif bulanık yansıtır; düz bakınca %6, eğik bakınca ayna
    float nv = max(dot(-V,n),0.), F = mix(t==7 ? .06 : .085,1.,pow(1.-nv,4.5)); vec3 rf = reflect(V,normalize(n+(hash3(floor(sd*255.)+3.)-.5)*.03+(vec3(gur(vP.xy*.7+vP.z),gur(vP.zy*.7+vP.x),0.)-.5)*.010)); vec3 gk = textureLod(tProbeA,rf,1.).rgb; float el = rf.y/max(length(rf.xz),.001), yon = atan(rf.x,rf.z), cat = .52+.34*smoothstep(.3,.7,gur(vec2(yon*2.2,2.)))-vP.y*.026, ufk = smoothstep(cat-.05,cat+.05,el); vec3 bin = (gun3*.24+uSunCol.rgb*.05)*mix(vec3(.50,.46,.42),vec3(.36,.37,.40),smoothstep(.4,.6,gur(vec2(yon*2.,7.)))); bin = mix(bin*.55,bin,smoothstep(-.12,.02,el)); gk = mix(bin,gk*.9,ufk);
    float vis = golgeN(vP,n); vec3 h = normalize(uSun.xyz-V); vec3 c = ic*(1.-F)*.85+gk*F*1.05+uSunCol.rgb*vis*pow(max(dot(n,h),0.),900.)*6.; c = mix(c*vec3(.92,.97,.95),vec3(.09,.09,.1)*(gokAmbY(n,vP)*ao+uSunCol.rgb*vis*max(dot(n,uSun.xyz),0.)+lambaIsik(vP,n)),cer); o = vec4(min(gokSis(c,vP),vec3(40.)),vD); return;
  }
#ifndef AGAC   // ağaç çizimi bu dokuları kullanmaz: telefonda gölgelendirici başına 16 doku sınırı var
  if(t==14){ // fotoğraf cepheli kule: renk ve normal dokudan, ışığı yanan pencereler hücre hücre seçilir (karo tekrarı görünmez)
    vec4 cd = uCephe[vE.x]; float toh = float(vE.y), ka = float(vE.x); vec2 cu = vUV/cd.x+vec2(floor(toh*.37)/cd.y,floor(toh*.61)/cd.z)+(cd.w>0. ? .5/cd.yz : vec2(0.)), h = cu*cd.yz+cd.w, fh = fwidth(h), hu = floor(h); float mz = max(fh.x,fh.y);
    vec4 ca = texture(tCA,vec3(cu,ka)), cn = texture(tCN,vec3(cu,ka)); vec3 ce = texture(tCE,vec3(cu,ka)).rgb; ca.rgb = mix(ca.rgb,vec3(dot(ca.rgb,vec3(.3,.5,.2))),smoothstep(.0,.06,min(ca.r,ca.b)-ca.g)); /* taranmış dokudaki mor pervaz */ vec2 nm = (cn.xy*2.-1.)*1.3; vec3 Tc = normalize(cross(vec3(0.,1.,0.),n));
    float r1 = hash1(hu.x*1.71+hu.y*37.3+toh*3.1), r2 = hash1(hu.y*5.3+toh*7.7), r3 = hash1(floor(hu.x*.34)*9.1+hu.y*13.7+toh), or = float(vE.z)/255.; float es = or*(.45+1.1*r2)*(.55+.9*step(.4,r3)), ya = step(r1,es)*(.45+.85*hash1(r1*91.7+hu.y)); ya = mix(ya,or*.78,smoothstep(.55,1.6,mz)); // uzakta hücre bir pikselden küçülünce ortalama ışığa geçer, titremez
    vec3 rn = mix(vec3(1.,.70,.40),vec3(.80,.92,1.10),smoothstep(.35,.65,fract(r2*3.7+toh*.013))); rn = mix(rn,mix(vec3(1.,.62,.34),vec3(1.05,.95,.80),hash1(r1*17.3)),.55); rn = mix(rn,vec3(.95,.80,.62),smoothstep(.8,2.,mz)); float camd = smoothstep(.45,.2,cn.z); // pürüzsüz yer camdır
    vec2 pt = (vec2(hash1(r1*7.1),hash1(r1*3.3))-.5)*.030*(1.-smoothstep(.3,1.,mz)); vec3 Nc = normalize(n+Tc*(nm.x*(1.-camd)+pt.x)+vec3(0.,1.,0.)*(nm.y*(1.-camd)+pt.y)); alb = ca.rgb*mix(rk*1.55,vec3(1.),camd*.6)*(.86+.28*gur(vec2(vUV.x*.05+toh,vP.y*.03))); float vis = dot(n,uSun.xyz)>0. ? golgeN(vP,n) : 0.; vec3 am = gokAmbY(n,vP);
    vec3 c = shade(vP,alb,Nc,max(cn.z,.06),cn.w*.55,ao,am,vis); vec3 rf = reflect(V,Nc); float nv = max(dot(-V,n),0.), F = mix(.10,1.,pow(1.-nv,4.))*camd; vec3 gk = textureLod(tProbeA,rf,1.).rgb; vec2 bu = vec2(atan(rf.x,rf.z)*7.+toh,rf.y*22.); float sil = .08+.30*gur(vec2(bu.x*.45,toh*.1)), bina = 1.-smoothstep(sil,sil+.10,rf.y); vec3 bg = uUfuk.rgb*.22+gece*vec3(1.,.70,.42)*.11*smoothstep(.55,.85,gur(vec2(bu.x*1.3,bu.y*.35+toh))); // karşı binaların camdaki silueti
    c = c*(1.-F*.6)+mix(gk,bg,bina)*F*.85; vec3 od = vec3(1.); if(vD<110.&&camd>.3){ vec2 cb = cd.x/cd.yz, fr = fract(h); vec3 vi = vec3(dot(V,Tc),V.y,-dot(V,n)); float y = smoothstep(110.,70.,vD); od = icMekan(vec2((fr.x-.5)*min(cb.x,3.3),fr.y*2.6),vi,int(hash1(r1*41.3+.7)*7.99),false,r2>.5 ? 1. : -1.,clamp(log2(max(fwidth(vUV.x),1e-5)*240.),0.,5.)); c = mix(c,od*uYukari.rgb*.15*(1.-gece)+c*.45,camd*y*(1.-F)*.7*step(.35,r1)); od = mix(vec3(1.),od*1.9+.05,y); }   // yakındaki kule camının arkasında da oda var
    c += ce*rn*od*ya*gece*uUfuk.w*(1.-F*.5)*1.45; { float se = fract(toh*.0713); vec3 rc = se<.34 ? vec3(1.,.76,.5)*.7 : se<.46 ? vec3(.20,.27,.36) : vec3(0.); c += alb*(1.-camd)*rc*gece*uUfuk.w*(.75*exp(-vUV.y*.11)); } o = vec4(min(gokSis(c,vP),vec3(40.)),vD); return; }
#endif
#ifndef AGAC
  if(t==15){ int no = vE.x; vec2 q = clamp(vUV,.004,.996), a0 = vec2(0.), b0 = vec2(1.); if(no<8){ a0 = vec2(float(no&1)*.25,float(no>>1)*.25); b0 = vec2(.25,.25); } else if(no<16){ int i = no-8; a0 = vec2(.5+float(i&3)*.125,float(i>>2)*.5); b0 = vec2(.125,.5); }
    vec3 im; if(no<16) im = textureGrad(tPano,a0+vec2(q.x,1.-q.y)*b0,dFdx(vUV)*b0*vec2(1.,-1.),dFdy(vUV)*b0*vec2(1.,-1.)).rgb; else { // dikey neon tabela: çerçeve ve üst üste işaretler
      vec3 nr = vR.rgb*vR.rgb; vec2 z = vec2(q.x-.5,fract(q.y*4.)-.5); float s = fract(sin(dot(vec2(floor(q.y*4.),float(no)),vec2(12.9,78.2)))*437.5), d1 = abs(length(z)-.24), d2 = min(abs(z.y-.13+abs(z.x)*.8),abs(z.y+.11+abs(z.x)*.8))*.78+step(.27,abs(z.x)), d3 = min(abs(z.x),abs(z.y))+step(.3,max(abs(z.x),abs(z.y))), d = s<.35 ? d1 : s<.7 ? d2 : d3, w = max(fwidth(q.y*4.),.01); float cz = 1.-smoothstep(.035,.035+w,d), kn = 1.-smoothstep(.05,.05+w,min(min(q.x,1.-q.x),min(q.y,1.-q.y)*4.)); im = nr*.10+nr*kn*.9+mix(nr,vec3(1.),.65)*cz; }
    float yn = .92+.08*sin(uCam.w*1.7+float(vE.y)); vec2 fl = vUV*(no<8 ? vec2(150.,75.) : vec2(75.,150.)); float led = mix(.80+.28*step(.25,fract(fl.x))*step(.25,fract(fl.y)),1.,smoothstep(.2,.6,max(fwidth(fl.x),fwidth(fl.y)))); vec3 c = im*(gokAmbY(n,vP)*.25+uSunCol.rgb*.03+vec3(mix(.55,1.9,gece)))*yn*led; o = vec4(min(gokSis(c,vP),vec3(12.)),vD); return; }
#endif
  if(t==6){ float on = uUfuk.w; o = vec4(gokSis(mix(vec3(.5,.5,.48)*gokAmb(n),vR.rgb*vR.rgb*(uAyna.z<-.5 ? 3.2 : 14.),on),vP),vD); return; }
  if(t==10){ float d = length(vUV); vec4 s = uIsik[clamp(vE.x,0,63)]; float me = float(vE.y), re = float(vE.z); bool yan = abs(s.x-me)<.5 ? abs(s.y-re)<.5 : re<.5; vec3 c = vR.rgb*vR.rgb; if(d>1.) { o = vec4(gokSis(vec3(.01)*gokAmb(n),vP),vD); return; } float par = .75+.25*sin(vUV.x*30.)*sin(vUV.y*30.); o = vec4(gokSis(yan ? c*(6.+4.*gece)*par*(1.1-d*.45) : c*.03*gokAmb(n)+.01,vP),vD); return; }
  if(t==9){ alb = rk*1.; vec2 b = vec2(float(vE.x)/32.,float(vE.y)/100.); vec2 q = (vUV-b*.5)/b.y; float yz = 0.; { float no = floor(hash1(sd*3.+.37)*31.99); vec2 g = vec2(q.x/7.2+.5,.5-q.y/.9); if(all(greaterThan(g,vec2(0.02)))&&all(lessThan(g,vec2(.98)))) yz = textureGrad(tTabela,(g+vec2(mod(no,2.),floor(no*.5)))*vec2(.5,.0625),dFdx(q)/14.4,dFdy(q)/14.4).r; } vec3 yk = dot(alb,vec3(.33))>.45 ? vec3(.08,.08,.1) : vec3(.95); alb = mix(alb,yk,yz); rough = .35; ek = alb*gece*1.5*step(.25,sd); }
  vec3 amb = gokAmbY(N,vP); float vis = dot(n,uSun.xyz)>0. ? golgeN(vP,n) : 0.; float bl = blobAO(vP,n); if(yatay&&vP.y<.6) bl *= altKaranlik(vP.xz); ao *= bl;
  vec3 c = shade(vP,alb,N,rough,metal,ao,amb,vis)+ek; float alt = n.y>.8 ? mix(.16,1.,smoothstep(.05,.85,bl)) : 1.;   // araç altı: sokak lambası da oraya girmez
#ifndef AGAC
  if(suK>.01){ float nv = max(dot(-V,n),.02), F = .035+.965*pow(1.-nv,4.2), pr = clamp(1.25-1.2*suK,.03,.75); vec2 e = vec2(dot(suN.xz-n.xz,vec2(uVP[0][0],uVP[2][0])),dot(suN.xz-n.xz,vec2(uVP[0][1],uVP[2][1])))*.045; c = c*(1.-F*suK)+aynaOku(e,pr,vD)*F*suK*.95; }
#endif
  c *= alt;
  c = gokSis(c,vP); o = vec4(any(isnan(c)) ? uUfuk.rgb*.3 : min(c,vec3(40.)),vD);
 }
