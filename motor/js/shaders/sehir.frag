#ifdef YB3
#define MRK
#else
#define MRK centroid
#endif
centroid in vec3 vP; centroid in vec3 vN; MRK in vec2 vUV; centroid in float vD; centroid in float vAO; flat in vec4 vR; flat in ivec4 vE; flat in ivec2 vK; layout(location=0) out vec4 o;
uniform sampler2DArray tGA, tGN; uniform float uKaro[16]; uniform sampler2D tTabela; uniform vec4 uPen[16]; uniform vec4 uIsik[64]; // uIsik: trafik ışıkları (evre, renk)
#include "gurultu.glsl"
uniform sampler2DArray tCA, tCE, tCN; uniform sampler2D tPano; uniform vec4 uCephe[16]; // fotoğraf cephe: karo boyu (m), sütun, kat, yarım hücre kayması
uniform sampler2D tAyna; uniform vec4 uAyna;   // düzlem aynası: 1/ekran boyu, açık mı, yolun kotu
// yağmur damlalarının su yüzünde açtığı halkalar (eğim)
vec2 halka(vec2 p, float t){ vec2 r = vec2(0.); for(int k=0;k<2;k++){ vec2 q = p*(2.6+float(k)*1.9)+float(k)*13.7, i = floor(q), f = fract(q)-.5; float h = fract(sin(dot(i,vec2(127.1,311.7)))*43758.5453), z = t*(1.1+.5*h)+h*7., ph = fract(z), h2 = fract(h*57.3+floor(z)*.619); f -= (vec2(h2,fract(h2*31.7))-.5)*.55; float d = length(f), y = ph*.42; r += f/max(d,.02)*sin((d-y)*70.)*smoothstep(.055,0.,abs(d-y))*(1.-ph)*(1.-ph); } return r; }
// ıslak yüzeyde görüntü bakış yönünde uzar: birikintide keskin, ince suda dağınık
vec3 aynaOku(vec2 e, float pur, float uz){ vec3 c = vec3(0.); vec2 u = gl_FragCoord.xy*uAyna.xy+e; float yay = pur*mix(.04,.10,smoothstep(40.,4.,uz)), l = .6+pur*3.6, w = 0., jt = fract(52.9829189*fract(dot(gl_FragCoord.xy,vec2(.06711056,.00583715)))); for(int i=0;i<6;i++){ float k = (float(i)+jt)/6.*2.-1., g = 1.-.75*k*k; c += min(textureLod(tAyna,u+vec2(k*yay*.10*(mod(float(i),2.)*2.-1.),k*yay),l).rgb,vec3(3.2))*g; w += g; } return c/w; }
#ifdef AGAC
uniform sampler2DArray tAgac, tKabuk, tYap; in float vTon;
#endif
// bir odanın içi: camın arkasında ışınla bulunan sahte duvarlar
vec3 oda(vec2 uv, vec2 boy, vec3 v, float sd, float gece, out float yan){
  vec3 b = vec3(boy.x+1.1,2.75,3.6); vec3 p = vec3(uv.x+.55,uv.y+(2.75-boy.y)*.45,0.); vec3 d = vec3(v.x,v.y,max(v.z,.05)); vec3 t = (step(0.,d)*b-p)/d; float m = min(min(t.x,t.y),t.z); vec3 q = p+d*m; float r1 = hash1(sd+.13), r2 = hash1(sd*3.1+.7), r3 = hash1(sd*7.3+.2);
  vec3 duv = mix(vec3(.62,.55,.45),mix(vec3(.5,.56,.55),vec3(.66,.42,.33),r2),r1*.8); vec3 c = duv; if(t.y<=m) c = d.y>0. ? vec3(.7) : vec3(.27,.18,.12); else if(t.z<=m){ vec2 z = q.xy; c *= .85; float tb = step(abs(z.x-b.x*(.3+.4*r3)),.42)*step(abs(z.y-1.65),.3); c = mix(c,hash3(sd*5.)*vec3(.6,.45,.4)+.08,tb); float mb = step(abs(z.x-b.x*(.65-.3*r3)),.75)*step(z.y,.85); c = mix(c,vec3(.16,.12,.1)+.2*r2,mb); } 
  float kos = min(min(q.x,b.x-q.x),min(q.y,b.y-q.y)); c *= .55+.45*smoothstep(0.,.5,kos); yan = step(1.-gece*(.62-.25*step(.8,r2)),hash1(sd*11.7+.41)); vec3 is = mix(vec3(1.,.72,.42),vec3(.85,.93,1.),step(.78,r3)); float la = 1.4/(1.+.6*dot(q-vec3(b.x*.5,2.4,1.8),q-vec3(b.x*.5,2.4,1.8))); return c*(uYukari.rgb*.16*exp(-q.z*.45)+is*yan*gece*(.35+la)*.75);
}
vec3 duz(vec3 v){ float l = dot(v,v); return l>1e-20 ? v*inversesqrt(l) : vec3(0.,1.,0.); }   // sıfır uzunlukta normalize NaN verir, ışıma onu parlak noktaya çevirir
void main(){
#ifdef AGAC
  if(vK.y>=11){ vec3 c0, w = vec3(vUV,float(vK.x)), V = normalize(vP-uCam.xyz), n = duz(vN); vec4 y = vK.y==11 ? texture(tAgac,w) : vK.y==12 ? vec4(texture(tKabuk,w).rgb,1.) : texture(tYap,w); float gu = yaprakGur(vUV*2048.,vUV.x>=0. ? float(vK.x) : 0.);
#ifdef YA3
    if(vK.y==11){ o = vec4(abs(vUV),vTon,vD); return; }
#endif
    if(vK.y==11){ float kk = abs(dot(duz(cross(dFdx(vP),dFdy(vP))),V)); if(kk<.08+.22*gu) discard; }   // yandan görünen kart çizgi gibi uzamasın
    if(y.a<(vK.y==11 ? kesimY(vUV*2048.,gu) : .4)) discard;
    float vis = dynShadow(vP+uSun.xyz*(vK.y==11?.14:.06)), ao = clamp(vK.y==11 ? vAO*vAO*1.05 : vAO,0.,1.); vec3 a = y.rgb;
    if(vK.y==12){ vec3 g = duz(cross(dFdx(vP),dFdy(vP))); a *= (vK.x==2 ? .72 : 1.1)*mix(1.,.65,uHava.y); c0 = gokSis(shade(vP,a,n,mix(.9,.5,uHava.y),0.,ao,gokAmbY(n,vP),vis),vP); o = vec4(any(isnan(c0))||any(isinf(c0)) ? a*uUfuk.rgb*.3 : min(c0,vec3(12.)),vD); return; }
    if(vK.y==11) a *= vec3(.39,.43,.36)*(.72+.56*gur(vP.xz*.9+vP.y*.7)); a *= vK.x==0 ? vec3(1.12,1.04,.80) : vK.x==1 ? vec3(.74,.76,.72) : vec3(.60,.66,.70); a *= mix(vec3(.98,1.,.95),vec3(1.22,1.10,.85),vTon)*mix(1.,.8,uHava.y); if(vK.y==13){ vec3 g = duz(cross(dFdx(vP),dFdy(vP))); if(dot(g,V)>0.) g = -g; n = normalize(n+g*.9); }
    a = mix(vec3(dot(a,vec3(.3,.6,.1))),a,.74); vec3 ab = gokAmbY(normalize(n+vec3(0.,.35,0.)),vP); ab = mix(ab,vec3(dot(ab,vec3(.3,.6,.1))),.35);   // yaprak cila değildir: gökyüzünü yansıtmaz, ışığı dağıtır ve biraz geçirir
    vec3 c = a*(ab*uAmb.rgb*ao*1.1+uSunCol.rgb*vis*.85*max(dot(n,uSun.xyz)*.8+.2,0.)+lambaIsik(vP,n)*mix(.5,1.,ao)+farIsik(vP,n)); c += a*vec3(1.05,1.2,.45)*uSunCol.rgb*vis*(.10+.35*pow(max(dot(V,uSun.xyz),0.),5.))*ao*(vK.y==11 ? .55 : 1.); c0 = gokSis(c,vP); o = vec4(any(isnan(c0))||any(isinf(c0)) ? a*uUfuk.rgb*.3 : min(c0,vec3(12.)),vD); return; }
#endif
  vec3 n = normalize(vN), N = n, V = normalize(vP-uCam.xyz); int k = vK.x, t = vK.y; vec3 alb; float rough = .8, metal = 0., ao = clamp(vAO,0.,1.) /* ince yüzeyde kenar yumuşatma sınırın dışına taşırır */, wet = uHava.y; vec3 ek = vec3(0.); float cam = 0.; vec2 dx, dy, uv; float ks = 1./uKaro[k];
  bool yatay = abs(n.y)>.6; float gece = uGAyar.w;
  if(t==1||t==2||t==3||yatay) uv = vec2(vP.x,-vP.z)*ks; else uv = vUV*ks; dx = dFdx(uv); dy = dFdy(uv);
  vec4 a, r;
  if(k==0||k==1||k==4||k==5||k==10||k==11){ float kk = gur(uv*.31+float(k))*9., i0 = floor(kk), f0 = fract(kk); vec2 o1 = sin(vec2(3.,7.)*(i0+1.)), o2 = sin(vec2(3.,7.)*(i0+2.)); vec4 a1 = textureGrad(tGA,vec3(uv+o1,float(k)),dx,dy), a2 = textureGrad(tGA,vec3(uv+o2,float(k)),dx,dy); float ka = smoothstep(.25,.75,f0-.12*dot(a1.rgb-a2.rgb,vec3(1.))); a = mix(a1,a2,ka); r = mix(textureGrad(tGN,vec3(uv+o1,float(k)),dx,dy),textureGrad(tGN,vec3(uv+o2,float(k)),dx,dy),ka); }
  else { a = textureGrad(tGA,vec3(uv,float(k)),dx,dy); r = textureGrad(tGN,vec3(uv,float(k)),dx,dy); } vec3 rk = vR.rgb*vR.rgb;
  vec3 B = yatay ? vec3(0.,0.,-1.) : vec3(0.,1.,0.), Tg = yatay ? vec3(1.,0.,0.) : normalize(cross(B,n)); 
  if(t<=3||t==5){ // tekrar kırma: büyük ölçekli ton farkı
    vec2 q = yatay ? vP.xz : vec2(vUV.x+vR.a*37.,vP.y); float g = gur(q*.043)*.6+gur(q*.17+7.)*.4; a.rgb *= .86+.28*g; vec2 nm = (r.xy*2.-1.)*1.7; N = normalize(n*1.1+Tg*nm.x+B*nm.y); rough = r.z; ao *= mix(1.,r.w,.8); }
  alb = a.rgb;
  if(t==0||t==5){ alb = a.rgb*rk*(k==6||k==7 ? 1. : 1.75); float y = vP.y; float kir = gur(vec2(vUV.x*1.7+vR.a*9.,vP.y*.13))*gur(vec2(vUV.x*6.,vP.y*.35+vR.a*5.)); alb *= mix(.82,1.,smoothstep(.0,.7,kir*2.3+.12))*mix(.62,1.,smoothstep(-.1,1.3,y+gur(vec2(vUV.x*2.,1.))*.8));
    float u = vUV.x+vR.a*31., eski = .35+.65*fract(vR.a*7.31), l1 = gur(vec2(u*.33,y*.41)), ak = smoothstep(.50,.86,gur(vec2(u*4.3,y*.16))*.86+gur(vec2(u*13.,y*.5))*.14); alb *= mix(vec3(1.),vec3(.80,.77,.71),smoothstep(.42,.75,l1)*eski*.5); alb *= mix(vec3(1.),vec3(.62,.58,.52),ak*eski*.32); rough = mix(rough,.95,ak*.5);
    if(uCephe[0].x>0.&&gece>.02&&vR.a<.99&&!yatay){ float se = fract(vR.a*13.37+.11); vec3 rc = se<.30 ? vec3(1.,.74,.46) : se<.42 ? vec3(.42,.66,1.) : se<.50 ? vec3(1.,.42,.70) : vec3(0.); float su = .45+.55*pow(.5+.5*cos(vUV.x*1.9),3.); ek += alb*rc*gece*uUfuk.w*su*(.62*exp(-max(y-3.6,0.)*.15)*smoothstep(3.2,4.6,y)); } }   // merkezde bazı cepheler alttan aydınlatılır
  else if(t==1&&k==11){ alb = a.rgb*mix(vec3(.30,.45,.26),vec3(.44,.52,.29),gur(vP.xz*.03))*(.75+.5*gur(vP.xz*.5)); float uz = smoothstep(90.,320.,vD); alb = mix(alb,mix(vec3(.040,.062,.024),vec3(.120,.118,.058),smoothstep(.42,.62,gur(vP.xz*.009)*.6+gur(vP.xz*.041)*.4))*(.8+.4*gur(vP.xz*.11)),uz*.9); }
  else if(t==8){ alb = rk*(.75+.5*a.a); rough = k==15 ? .42 : .75; metal = 0.; }
  else if(t==1&&(k==2||k==3)){ float l = gur(vP.xz*.37)*.6+gur(vP.xz*2.3)*.4; alb *= mix(vec3(.80),vec3(.94,.92,.90),smoothstep(.28,.70,l)); }
  if(t==2||t==3){ // asfalt: şerit çizgileri, tekerlek izi, yama, su birikintisi
    alb *= k==1 ? .66 : .86; float x = abs(vUV.x), en = float(vE.y)/32., sr = float(vE.x), pk = float(vE.z)/32., top = sr*en, fx = max(fwidth(vUV.x),.004), asin = smoothstep(.28,.62,gur(vP.xz*1.3)*.55+a.a*.45), cz = 0.;
    float st = mod(x,en); if(x<top){ float iz = exp(-pow((abs(st-en*.5)-.82)/.27,2.)); alb *= 1.-.13*iz; rough -= .10*iz; alb *= 1.-.22*exp(-pow((st-en*.5)/.3,2.))*gur(vec2(vUV.x*2.,vP.x*.2+vP.z*.2)); }
    float ym = smoothstep(.71,.725,gur(floor(vP.xz*.18)*.37+.5))*step(.1,fract(vP.x*.18))*step(.1,fract(vP.z*.18)); alb *= 1.-.12*ym; alb *= mix(vec3(.84),vec3(1.08),gur(vP.xz*.11)*.6+gur(vP.xz*.7)*.4); { float yg = smoothstep(.70,.88,gur(vec2(vUV.x*.9,vUV.y*.45)+17.)); alb *= 1.-.2*yg; rough -= .18*yg; vec2 rg = vec2(abs(vUV.x)-en*.5,mod(vUV.y,31.)-9.); float rd = length(rg); if(t==2&&rd<.36){ float iz = step(.30,rd)*step(rd,.325), ku = step(.25,fract(rg.x*11.))*step(.25,fract(rg.y*11.)); alb = vec3(.10,.095,.09)*(iz>.5?.3:.7+.5*ku); rough = .5; metal = .6; } }   // çatlak, yağ izi, rögar
    if(t==2){ float w = .06; if(sr>1.){ cz = smoothstep(w+fx,w,abs(x-.12)); for(int i=1;i<4;i++) if(float(i)<sr) cz = max(cz,smoothstep(w+fx,w,abs(x-float(i)*en))*max(step(mod(vUV.y,9.),3.),float((vE.w&2)>>1))); } else cz = smoothstep(w+fx,w,x)*max(step(mod(vUV.y,9.),3.),float((vE.w&2)>>1)); if(pk>.1) cz = max(cz,smoothstep(.04+fx,.04,abs(x-top))*.8); else cz = max(cz,smoothstep(w+fx,w,abs(x-top+.18))); }
    else cz = smoothstep(.27+fx,.27,abs(mod(vUV.x+.5,1.)-.5))*step(x,top+pk-.15);
    { float yk = smoothstep(16.,3.,vD); if(yk>0.){ vec4 d2 = texture(tGA,vec3(uv*4.3+.37,float(k))); vec2 m2 = texture(tGN,vec3(uv*4.3+.37,float(k))).xy*2.-1.; alb *= mix(1.,clamp(d2.g/.16,.45,1.7),yk*.55); N = normalize(N+(Tg*m2.x+B*m2.y)*yk*.8); } }   // yakında çakıl tanesi
    alb = mix(vec3(dot(alb,vec3(.3,.6,.1))),alb,.45); alb = mix(alb,vec3(.62,.61,.58),cz*(1.-asin*.75)*.92); rough = mix(rough,.6,cz*.6);
  }
  float suK = 0.; vec3 suN = n; if((t>=1&&t<=3)&&wet>.02){ // ince su tabakası, tekerlek izinde ve çukurda birikinti
    float bl = gur(vP.xz*.16)*.62+gur(vP.xz*.71)*.38, en = float(vE.y)/32., oluk = t==1 ? 0. : exp(-pow((abs(mod(abs(vUV.x),max(en,1.))-en*.5)-.82)/.42,2.)), su = smoothstep(.70-.24*wet-.09*oluk,.53-.24*wet-.09*oluk,bl+a.a*.10)*step(.3,wet)*(k==11?.12:1.); alb *= mix(1.,k==11 ? .7 : .33,wet); alb *= mix(1.,.55,su); rough = mix(rough,.30,wet*.85); rough = mix(rough,.05,su);
    float yk = smoothstep(26.,5.,vD)*uHLd.w; vec2 hk = yk>.02 ? halka(vP.xz,uCam.w)*yk*(.35+.65*su) : vec2(0.); N = normalize(mix(N,n,su*.96)+vec3(hk.x,0.,hk.y)*.35); suN = N; suK = wet*(k==11 ? .15 : 1.)*mix(.42,1.,su); if(uAyna.z>.5&&yatay&&abs(vP.y-uAyna.w)<.6) rough = max(rough,.62); else suK = 0.; }
  else if(wet>.02){ alb *= mix(1.,.72,wet); rough = mix(rough,.4,wet*.6); }
  // pencereler
  vec2 uvc = vUV, boy = vec2(vE.xy)/32.; float sd = vR.a; bool pencere = t==4||t==7; float kat = 1.;
  if(t==5){ int bi = vE.y>=20 ? vE.y-20 : vE.y; bool vit = vE.y>=20; vec4 pn = uPen[bi]; float bay = float(vE.x)/32., pay = float(vE.w)/100.; vec2 q = vec2(vUV.x-pay,vUV.y); float zh = vUV.y; vec2 h = vec2(floor(q.x/bay),0.); vec2 f; if(vit){ bay *= max(1.,floor(4.2/bay+.5)); h.x = floor(q.x/bay); f = vec2(q.x-h.x*bay,q.y); boy = vec2(bay-.35,2.6); vec2 e = f-vec2(.175,.42); if(all(greaterThan(e,vec2(0.)))&&all(lessThan(e,boy))){ pencere = true; uvc = e; } }
    else { float u0 = mod(zh-3.9,pn.w); h.y = floor((zh-3.9)/pn.w); f = vec2(q.x-h.x*bay,u0); boy = vec2(bay*pn.x,pn.z-pn.y); vec2 e = f-vec2(bay*(1.-pn.x)*.5,pn.y); if(q.x>0.&&all(greaterThan(e,vec2(0.)))&&all(lessThan(e,boy))){ pencere = true; uvc = e; } }
    sd = fract(hash1(h.x*3.7+h.y*17.3+float(vE.z)*.37)); if(vit) t = 7; }
  if(pencere){
    float fw = max(fwidth(uvc.x),fwidth(uvc.y)), ce = .055; vec2 kn = min(uvc,boy-uvc); float cer = 1.-smoothstep(ce,ce+fw,min(kn.x,kn.y)); float ort = t==7 ? abs(mod(uvc.x,max(boy.x/floor(boy.x/1.7+1.),.5))) : abs(uvc.x-boy.x*.5); if(boy.x>1.1&&(t==7||boy.x<3.2)) cer = max(cer,1.-smoothstep(ce*.6,ce*.6+fw,ort)); if(t!=7&&boy.y>1.9) cer = max(cer,1.-smoothstep(ce*.6,ce*.6+fw,abs(uvc.y-boy.y+.55)));
    vec3 Tx = normalize(cross(vec3(0.,1.,0.),n)); vec3 v = vec3(dot(V,Tx),V.y,-dot(V,n)); float yan; vec3 ic;
    if(t==7){ vec3 vv = v; ic = oda(uvc,vec2(boy.x,2.6),vv,sd,max(gece,.0),yan); vec2 raf = uvc+vv.xy/max(vv.z,.1)*.8; vec3 isk = uYukari.rgb*.3+vec3(1.,.86,.66)*(.25+gece); float cesit = hash1(sd*41.+.17);
      if(cesit<.38){ float no = floor(raf.x*7.), fx = fract(raf.x*7.), bo = .62+.35*hash1(no*2.3+sd*9.), bos = step(.16,hash1(no*5.1+sd*3.)); vec3 kr = hash3(floor(no*.5)*3.+sd*77.); kr = mix(vec3(dot(kr,vec3(.33))),kr,.28); float el = bos*smoothstep(0.,.1,min(fx,1.-fx))*step(raf.y,1.72)*step(1.72-bo,raf.y)*smoothstep(1.72,1.62,raf.y+.12*abs(fx-.5)); ic = mix(ic,kr*kr*isk*(.75+.25*sin(fx*9.)),el*.92); ic = mix(ic,vec3(.25)*isk,step(abs(raf.y-1.74),.015)); float m = abs(mod(raf.x+sd*3.,2.6)-1.3); vec2 mq = vec2(m,raf.y-.35); float man = max(step(length((mq-vec2(0.,1.42))/vec2(.09,.12)),1.),step(mq.y,1.22)*step(0.,mq.y)*step(m,mix(.10,.21,smoothstep(.0,1.15,mq.y))-.07*smoothstep(.65,.8,mq.y)*(1.-smoothstep(.8,1.,mq.y)))); vec3 mk = mix(vec3(.62,.58,.52),kr*.8,step(mq.y,1.2)); ic = mix(ic,mk*mk*isk*1.2,man); }   // giyim: askı ve mankenler
      else if(cesit<.78){ float tez = step(raf.y,1.02); ic = mix(ic,vec3(.20,.12,.07)*isk,tez*.9); ic = mix(ic,vec3(.62,.6,.56)*isk,step(abs(raf.y-1.04),.025)); vec2 lp = vec2(mod(raf.x+sd,1.15)-.575,raf.y-2.02); ic = mix(ic,vec3(.05),step(abs(lp.x),.008)*step(0.,lp.y)); ic += vec3(1.,.72,.38)*(.35+1.8*gece)*(smoothstep(.10,.07,length(lp*vec2(1.,1.3)))+.22*exp(-dot(lp,lp)*9.)); float ks = mod(raf.x*1.0+sd*7.,1.7)-.85; float ki = max(step(length((vec2(ks,raf.y-1.52))/vec2(.095,.125)),1.),step(abs(ks),.21-.05*smoothstep(1.2,1.4,raf.y))*step(raf.y,1.4)*step(.9,raf.y)); ic = mix(ic,hash3(floor(raf.x+sd*7.)+sd*13.)*.22*isk,ki*step(.45,hash1(floor((raf.x+sd*7.)/1.7)+sd*29.))); }   // kafe: tezgâh, sarkan lambalar, kara tahta
      else { float l = fract(uvc.y*14.); ic = mix(ic,vec3(.62,.58,.5)*(uYukari.rgb*.34+vec3(1.,.8,.55)*gece*.35)*(.7+.3*smoothstep(0.,.5,l)),step(1.05-.5*hash1(sd*5.),uvc.y)*step(.12,l)); }   // yarı kapalı jaluzi
      ic += vec3(1.,.85,.62)*(.10+gece*.55)*smoothstep(3.,0.,length(raf-vec2(boy.x*.5,2.4)))*.45; ic *= mix(.42,1.,gece); }
    else { ic = oda(uvc,boy,v,sd,gece,yan); float pr = hash1(sd*17.3+.9); vec3 per = hash3(sd*23.)*.55+.2; per = mix(vec3(.72,.68,.6),mix(vec3(dot(per,vec3(.33))),per,.38),step(.7,hash1(sd*31.))); float ac = pr<.35 ? .5 : pr<.7 ? .22 : .06, z = abs(uvc.x-boy.x*.5)/(boy.x*.5); float pm = smoothstep(1.-ac*2.-.02,1.-ac*2.+.02,z); float kv = .72+.28*sin(uvc.x*42.+sd*9.); ic = mix(ic,per*kv*(uYukari.rgb*.32+uSunCol.rgb*max(dot(n,uSun.xyz),0.)*.10+vec3(1.,.72,.42)*yan*gece*.35),pm); if(pr>.86){ float st = step(uvc.y,boy.y*1.)*step(boy.y*(1.-hash1(sd*3.3)),uvc.y); ic = mix(ic,vec3(.5)*(.8+.2*step(.3,fract(uvc.y*18.)))*(uYukari.rgb*.4),st); } }
    float nv = max(dot(-V,n),0.), F = mix(t==7 ? .16 : .10,1.,pow(1.-nv,4.)); vec3 rf = reflect(V,normalize(n+(hash3(floor(sd*255.)+3.)-.5)*.05+(vec3(gur(vP.xy*.9+vP.z),gur(vP.zy*.9+vP.x),0.)-.5)*.012)); vec3 gk = textureLod(tProbeA,rf,.5).rgb; gk = mix(gk,vec3(dot(gk,vec3(.3,.6,.1))),.45); float ufk = smoothstep(.02,.16,rf.y+gur(vec2(atan(rf.x,rf.z)*9.,sd*.0))*.12-.06); vec3 bin = (uUfuk.rgb*.30+uSunCol.rgb*.08)*vec3(.62,.56,.5); gk = mix(bin,gk,ufk); float vis = dynShadow(vP+n*.05); vec3 h = normalize(uSun.xyz-V); vec3 c = ic*(1.-F)*.85+gk*F*1.05+uSunCol.rgb*vis*pow(max(dot(n,h),0.),900.)*6.; c = mix(c*vec3(.92,.97,.95),vec3(.09,.09,.1)*(gokAmbY(n,vP)*ao+uSunCol.rgb*vis*max(dot(n,uSun.xyz),0.)+lambaIsik(vP,n)),cer); o = vec4(min(gokSis(c,vP),vec3(40.)),vD); return;
  }
#ifndef AGAC   // ağaç çizimi bu dokuları kullanmaz: telefonda gölgelendirici başına 16 doku sınırı var
  if(t==14){ // fotoğraf cepheli kule: renk ve normal dokudan, ışığı yanan pencereler hücre hücre seçilir (karo tekrarı görünmez)
    vec4 cd = uCephe[vE.x]; float toh = float(vE.y), ka = float(vE.x); vec2 cu = vUV/cd.x+vec2(floor(toh*.37)/cd.y,floor(toh*.61)/cd.z)+(cd.w>0. ? .5/cd.yz : vec2(0.)), h = cu*cd.yz+cd.w, fh = fwidth(h), hu = floor(h); float mz = max(fh.x,fh.y);
    vec4 ca = texture(tCA,vec3(cu,ka)), cn = texture(tCN,vec3(cu,ka)); vec3 ce = texture(tCE,vec3(cu,ka)).rgb; vec2 nm = (cn.xy*2.-1.)*1.3; vec3 Tc = normalize(cross(vec3(0.,1.,0.),n));
    float r1 = hash1(hu.x*1.71+hu.y*37.3+toh*3.1), r2 = hash1(hu.y*5.3+toh*7.7), r3 = hash1(floor(hu.x*.34)*9.1+hu.y*13.7+toh), or = float(vE.z)/255.; float es = or*(.45+1.1*r2)*(.55+.9*step(.4,r3)), ya = step(r1,es)*(.45+.85*hash1(r1*91.7+hu.y)); ya = mix(ya,or*.78,smoothstep(.55,1.6,mz)); // uzakta hücre bir pikselden küçülünce ortalama ışığa geçer, titremez
    vec3 rn = mix(vec3(1.,.70,.40),vec3(.80,.92,1.10),smoothstep(.35,.65,fract(r2*3.7+toh*.013))); rn = mix(rn,mix(vec3(1.,.62,.34),vec3(1.05,.95,.80),hash1(r1*17.3)),.55); rn = mix(rn,vec3(.95,.80,.62),smoothstep(.8,2.,mz)); float camd = smoothstep(.45,.2,cn.z); // pürüzsüz yer camdır
    vec2 pt = (vec2(hash1(r1*7.1),hash1(r1*3.3))-.5)*.030*(1.-smoothstep(.3,1.,mz)); vec3 Nc = normalize(n+Tc*(nm.x*(1.-camd)+pt.x)+vec3(0.,1.,0.)*(nm.y*(1.-camd)+pt.y)); alb = ca.rgb*mix(rk*1.55,vec3(1.),camd*.6)*(.86+.28*gur(vec2(vUV.x*.05+toh,vP.y*.03))); float vis = dot(n,uSun.xyz)>0. ? dynShadow(vP+n*(.03+vD*.0009)) : 0.; vec3 am = gokAmbY(n,vP);
    vec3 c = shade(vP,alb,Nc,max(cn.z,.06),cn.w*.55,ao,am,vis); vec3 rf = reflect(V,Nc); float nv = max(dot(-V,n),0.), F = mix(.10,1.,pow(1.-nv,4.))*camd; vec3 gk = textureLod(tProbeA,rf,1.).rgb; vec2 bu = vec2(atan(rf.x,rf.z)*7.+toh,rf.y*22.); float sil = .08+.30*gur(vec2(bu.x*.45,toh*.1)), bina = 1.-smoothstep(sil,sil+.10,rf.y); vec3 bg = uUfuk.rgb*.22+gece*vec3(1.,.70,.42)*.11*smoothstep(.55,.85,gur(vec2(bu.x*1.3,bu.y*.35+toh))); // karşı binaların camdaki silueti
    c = c*(1.-F*.6)+mix(gk,bg,bina)*F*.85; c += ce*rn*ya*gece*uUfuk.w*(1.-F*.5)*1.45; { float se = fract(toh*.0713); vec3 rc = se<.34 ? vec3(1.,.76,.5) : se<.60 ? vec3(.38,.62,1.) : vec3(0.); c += alb*rc*gece*uUfuk.w*(.75*exp(-vUV.y*.11)); } o = vec4(min(gokSis(c,vP),vec3(40.)),vD); return; }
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
  vec3 amb = gokAmbY(N,vP); float vis = dot(n,uSun.xyz)>0. ? dynShadow(vP+n*(.03+vD*.0009)) : 0.; float bl = blobAO(vP,n); ao *= bl;
  vec3 c = shade(vP,alb,N,rough,metal,ao,amb,vis)+ek; float alt = n.y>.8 ? mix(.16,1.,smoothstep(.05,.85,bl)) : 1.;   // araç altı: sokak lambası da oraya girmez
#ifndef AGAC
  if(suK>.01){ float nv = max(dot(-V,n),.02), F = .035+.965*pow(1.-nv,4.2), pr = clamp(1.25-1.2*suK,.03,.75); vec2 e = vec2(dot(suN.xz-n.xz,vec2(uVP[0][0],uVP[2][0])),dot(suN.xz-n.xz,vec2(uVP[0][1],uVP[2][1])))*.045; c = c*(1.-F*suK)+aynaOku(e,pr,vD)*F*suK*.95; }
#endif
  c *= alt;
  c = gokSis(c,vP); o = vec4(any(isnan(c)) ? uUfuk.rgb*.3 : min(c,vec3(40.)),vD);
}
