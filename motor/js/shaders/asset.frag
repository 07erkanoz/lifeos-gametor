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
#ifdef SKIN
uniform vec4 uKumas; uniform vec3 uKumU, uKumA; uniform vec2 uGiy;   // kıyafet: üstün yeni rengi, altın parlaklığı (0: dokudaki hâli); dokudaki üst ve alt kumaşın baskın rengi (kök). Ten, yüz, saç ve ayrıntı değişmez
float kumFark(vec3 a, vec3 b){ float x = dot(a,vec3(.3,.6,.1)), y = dot(b,vec3(.3,.6,.1)); return length((a-x)-(b-y))*2.4+abs(x-y)*.7; }
#endif
#if defined(DYN)&&defined(GOK)&&!defined(SKIN)
#define CILA
in vec4 vHas;
float hg(vec2 p){ vec2 i = floor(p), f = fract(p); f = f*f*(3.-2.*f); vec4 h = fract(sin(vec4(dot(i,vec2(12.99,78.23)),dot(i+vec2(1.,0.),vec2(12.99,78.23)),dot(i+vec2(0.,1.),vec2(12.99,78.23)),dot(i+1.,vec2(12.99,78.23))))*43758.55); return mix(mix(h.x,h.y,f.x),mix(h.z,h.w,f.x),f.y); }
uniform samplerCube tCevre; uniform float uCila, uKupN; uniform vec3 uKup[6];   // araçla gezen çevre küpü; 1: boya cilası açık
// Küpün her yüzü ayrı karede çizilir. Işını yüzün çekildiği yerden ~15 m uzaktaki çevreyle kesiştirince yansıma
// yüz yenilenene dek yerinde donmaz, araçla birlikte akar.
vec3 kupYon(vec3 r){ vec3 a = abs(r); int i = a.x>=a.y&&a.x>=a.z ? (r.x>0.?0:1) : a.y>=a.z ? (r.y>0.?2:3) : (r.z>0.?4:5); vec3 o = vP-uKup[i]; float R = r.y<-.25 ? 5. : 15., b = dot(o,r), k = b*b-dot(o,o)+R*R; return k>0. ? o+r*(sqrt(k)-b) : r; }
#endif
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
  vec3 alb; float fren = 0., boya = 0.;
  if(uTint.a>.5){ float mn = min(a.r,min(a.g,a.b)), mx = max(a.r,max(a.g,a.b)), k = smoothstep(.02,.13,mn)*(1.-smoothstep(.12,.3,(mx-mn)/max(mx,.01)))*(1.-smoothstep(.15,.5,metal))*(1.-step(.03,em)); alb = a.rgb*mix(vec3(1.),uTint.rgb*1.15,k); boya = k; fren = (uTint.a-1.)*smoothstep(1.6,2.6,a.r/max(a.g,.02)); } // araç boyası: yalnız açık ve renksiz yerler boyanır, cam ve farlar kalır; a-1: fren lambası
  else alb = a.rgb*uTint.rgb;
#ifdef CILA
  if(vHas.w>.02&&uTint.a>.5){ vec3 l = vHas.xyz; float hs = vHas.w; vec2 q = abs(n.y)>.75 ? l.zx : vec2(l.z+l.x*.8,l.y);   // sürtünme çizikleri aracın boyunca uzanır
    float bolge = hg(q*vec2(3.1,5.)+3.), ince = hg(q*vec2(9.,150.))*.65+hg(q*vec2(31.,420.))*.35, k = smoothstep(.0,.16,ince-1.02+hs*.50*(.45+1.1*bolge))*step(.1,boya+em), sac = smoothstep(.10,.22,ince-1.02+hs*.50*(.45+1.1*bolge));
    if(boya<.1&&t.z<.12&&max(a.r,max(a.g,a.b))<.12&&em<.03){ vec2 c = q*9.+hg(q*14.)*1.6; float cat = 1.-smoothstep(.0,.05,abs(hg(c)-.5)), g = cat*smoothstep(.2,.5,hs); alb = mix(alb,vec3(.5),g); rough = mix(rough,.8,g); }   // çatlak cam
    else { alb = mix(alb,mix(vec3(.035,.036,.04),vec3(.34,.35,.37),sac),k); rough = mix(rough,.5,k); boya *= 1.-k; float kir = hs*(.25+.45*bolge); alb *= 1.-kir; ao *= 1.-.4*kir; } if(hs>.55) em *= .06; }
#endif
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
#ifdef GOK
  vis *= golgeN(vP,n);
#else
  vis *= dynShadow(vP+n*.035);
#endif
#ifndef DYN
  ao *= blobAO(vP,n);
#endif
#ifdef SKIN
  float ten = smoothstep(.34,.44,alb.g/max(alb.r,.01))*smoothstep(.80,.68,alb.g/max(alb.r,.01))*smoothstep(.14,.24,alb.b/max(alb.r,.01))*smoothstep(.72,.58,alb.b/max(alb.r,.01))*smoothstep(.09,.20,alb.r)*step(-.5,uTint.a); if(uKumas.w>0.){ vec3 kc = sqrt(max(alb/max(uTint.rgb,.01),0.)); float dU = kumFark(kc,uKumU), dA = uKumA.x<0. ? 9. : kumFark(kc,uKumA), k = (1.-smoothstep(0.,.35,ten))*smoothstep(uGiy.y,uGiy.y-.03,vH), us = smoothstep(-.03,.03,dA-dU)*step(uGiy.x,vH); float lu = dot(alb,vec3(.25,.65,.10))/max(dot(uKumU*uKumU,vec3(.25,.65,.10)),.02); alb = mix(alb,uKumas.rgb*clamp(lu,.12,1.9)*uTint.rgb*1.2,k*us*smoothstep(.62,.36,dU)); alb *= mix(1.,uKumas.w,k*(1.-us)*smoothstep(.62,.36,dA)); } { float gz = fract(sin(dot(floor(vUV*2048.),vec2(12.9898,78.233)))*43758.5453); alb = mix(alb,alb*vec3(.90,.84,.82)*(.94+.12*gz),ten); rough = mix(max(rough,.7),.46+.1*gz,ten); alb *= mix(.88+.24*gz,1.,max(ten,smoothstep(6.,14.,vD))); }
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
#ifdef CILA
  vec3 cil = vec3(0.); if(uCila>.5&&uTint.a>.5){ // iki kat boya: altta pullu metalik renk, üstte çevreyi yansıtan cila. Camda yalnız yansıma.
    vec3 v = normalize(uCam.xyz-vP); float koyu = 1.-smoothstep(.05,.16,max(a.r,max(a.g,a.b))), cam = (1.-smoothstep(.08,.20,t.z))*koyu*(1.-boya), par = max(boya,cam), so = mix(.35,1.,ao)*step(em,.1);
    vec3 nc = normalize(mix(N,n,max(boya*.85,cam))), rf = reflect(-v,nc); float nv = max(dot(nc,v),0.), Fr = mix(.09+.09*boya,1.,pow(1.-nv,5.));
    float yay = length(fwidth(rf))*uKupN*.5, lod = max(log2(max(yay,1.)),max(rough*4.-.3,cam*1.2));   // eğri yüzeyde örnek aralığı kadar bulanık: kıvılcımlanmaz
    float dam = 0.; if(uSunCol.w>.2&&boya>.1){ vec2 q = vUV*230.; vec2 i = floor(q), f = fract(q)-.5; float h = fract(sin(dot(i,vec2(12.9898,78.233)))*43758.5453); f -= (vec2(h,fract(h*17.3))-.5)*.5; float r = .08+.14*fract(h*7.7); dam = step(.6,h)*smoothstep(r,r*.4,length(f))*smoothstep(5.,2.,vD); rf = normalize(rf+(T*f.x+B*f.y)*im*dam*1.4); }   // boya üstünde su damlası, yalnız yakında
    vec3 y1 = min(textureLod(tCevre,kupYon(rf),lod).rgb,vec3(12.)); cil = y1*(Fr*par*mix(1.,.8,cam)+max(metal,0.)*.4*(1.-par))*so;
    vec3 pul = textureLod(tCevre,kupYon(reflect(-v,normalize(N+n*2.))),4.).rgb; cil += pul*alb*boya*so*(.10+.95*nv*nv*nv); alb *= mix(1.,.34,boya); }   // pul: karşıdan parlak, kenara doğru koyu
#endif
  vec3 c = shade(vP, alb, N, rough, metal, ao, amb, vis);
#ifdef CILA
  c += cil;
#endif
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
