precision highp float; in vec2 vUV; out vec4 o; uniform sampler2D tC, tD, tB; uniform vec2 uPx; uniform vec4 uG; // pozlama, zaman, vinyet, doygunluk
uniform sampler2D tE; uniform float uPoz; uniform vec4 uRenk; // renk işleme: karşıtlık, doygunluk, gölge/ışık ayrımı (0: kapalı)
uniform vec4 uL; // sıcaklık, uyarlamalı ayrıntı
#include "coc.glsl"
vec3 aces(vec3 c){ return clamp((c*(2.51*c+.03))/(c*(2.43*c+.59)+.14),0.,1.); }
#ifdef AGX
// film eğrisi (AgX, Troy Sobotka; yaklaşık polinom Benjamin Wrensch, MIT): parlak yer beyaza yumuşak gider, gölge kapanmaz
vec3 agx(vec3 v){ v = mat3(.842479062253094,.0423282422610123,.0423756549057051,.0784335999999992,.878468636469772,.0784336,.0792237451477643,.0791661274605434,.879142973793104)*v; v = clamp(log2(max(v,1e-10)),-12.47393,4.026069); v = (v+12.47393)/16.5; vec3 x2 = v*v, x4 = x2*x2; v = 15.5*x4*x2-40.14*x4*v+31.96*x4-6.868*x2*v+.4298*x2+.1191*v-.00232;
  float l = dot(v,vec3(.2126,.7152,.0722)); v = pow(max(v,0.),vec3(1.1)); v = mix(vec3(l=dot(v,vec3(.2126,.7152,.0722))),v,max(1.2,uG.w)); v = mat3(1.19687900512017,-.0528968517574562,-.0529716355144438,-.0980208811401368,1.15190312990417,-.0980434501171241,-.0990297440797205,-.0989611768448433,1.15107367264116)*v; return clamp(v,0.,1.); }
uniform sampler2D tAO;
#endif
vec3 T(vec2 u){ return texture(tC,u).rgb; }
// Ek tampon gerekmez. Pozlanmış doğrusal parlaklığı kullan, siyahı sabit tut.
const vec3 luma = vec3(.2126,.7152,.0722);
vec3 tonDenge(vec3 renk) {
  float y = dot(renk,luma);
  float golge = 1.-smoothstep(.002,.12,y);
  float kazanc = 1.+.46*golge;
  // Çok parlak kaynakları film eğrisinin beyaza kırptığı aralığa girmeden sıkıştır.
  float tepe = max(max(renk.r,renk.g),renk.b);
  float fazla = max(tepe-.8,0.);
  kazanc *= (min(tepe,.8)+fazla/(1.+.25*fazla))/max(tepe,1e-7);
  return renk*mix(1.,kazanc,uL.y);
}
#ifdef GUNES
uniform sampler2D tHz; uniform vec4 uGn, uGr, uMr; flat in float vGun; // uGn: güneşin ekrandaki yeri, en/boy, güç | uGr: güneş rengi, dairenin yarıçapı | uMr: ışıma, ışın, mercek izi
float altigen(vec2 p){ p = abs(p); return max(p.x*.866+p.y*.5,p.y); }
vec3 gunes(vec2 uv){ if(uGn.w<=0.) return vec3(0.); vec2 h = 1.5*uPx; float hz = (texture(tHz,uv+vec2(h.x,0.)).r+texture(tHz,uv-vec2(h.x,0.)).r+texture(tHz,uv+vec2(0.,h.y)).r+texture(tHz,uv-vec2(0.,h.y)).r)*.25;
  vec3 c = uGr.rgb*hz*uMr.x; if(vGun<.004) return c; vec2 as = vec2(uGn.z,1.), d = (uv-uGn.xy)*as; float r = length(d), a = atan(d.y,d.x), g = vGun*uGn.w;
  c += uGr.rgb*g*uMr.x*(2.6/(1.+r*r*2600.)+.07*exp(-r*6.));   // gözde ve mercekte dağılan ışık
  float is = pow(abs(cos(a*3.+.35)),90.)+.45*pow(abs(cos(a*4.+1.3)),140.)+.25*pow(.5+.5*sin(a*23.+sin(a*7.)*2.),6.); c += uGr.rgb*g*uMr.y*is*(.55*exp(-r*11.)+.05*exp(-r*3.5));
  if(uMr.z>0.){ vec2 e = (vec2(.5)-uGn.xy)*as, p = (uv-.5)*as; vec3 m = vec3(0.);   // mercek içi yansımalar: ekran ortasına göre karşıya dizilir
    m += vec3(.20,.55,.34)*smoothstep(.052,.044,altigen(p-e*.42))*(.5+9.*altigen(p-e*.42)); m += vec3(.55,.34,.16)*smoothstep(.026,.021,altigen(p-e*.68)); m += vec3(.22,.34,.62)*smoothstep(.10,.085,altigen(p-e*1.18))*(.25+5.*altigen(p-e*1.18)); m += vec3(.50,.26,.40)*smoothstep(.034,.0,length(p-e*-.35))*1.2; m += vec3(.30,.45,.50)*smoothstep(.17,.150,altigen(p-e*1.75))*.45;
    float q = length(p-e*1.); vec3 hl = exp(-pow((vec3(q)-vec3(.345,.330,.315))/.011,vec3(2.))); m += hl*.16*smoothstep(-.2,.9,dot(normalize(p-e+1e-4),normalize(e+1e-4)));
    c += m*uGr.rgb*g*uMr.z*.040*smoothstep(.02,.16,length(e)); } return c; }
#endif
#ifdef HIZ
uniform vec4 uHiz; // kaçış noktası, hız bulanıklığı
#endif
#ifdef SUALTI
uniform vec4 uSu; // su çizgisinin ekrandaki yeri, eğimi, kırılma dalgası (piksel oranı), kenar koyuluğu
#endif
void main(){ vec2 uv = vUV;
#ifdef SUALTI
  // su altında görüntü hafifçe dalgalanır ve kenarlara doğru koyulaşır
  float sa = smoothstep(0.,.12,uSu.x+uSu.y*(uv.x-.5)-uv.y); float st = uG.y;
  uv += sa*uSu.z*vec2(sin(uv.y*21.+st*1.795)+.6*sin(uv.y*47.-uv.x*13.-st*2.693),.7*sin(uv.x*17.+uv.y*9.+st*1.795));
#endif
#ifdef FXAA
  vec4 m = texture(tC,uv); vec3 lw = vec3(.3,.59,.11); float M = dot(min(m.rgb,4.),lw), a = dot(min(T(uv+uPx*vec2(-1,-1)),4.),lw), b = dot(min(T(uv+uPx*vec2(1,-1)),4.),lw), c = dot(min(T(uv+uPx*vec2(-1,1)),4.),lw), d = dot(min(T(uv+uPx*vec2(1,1)),4.),lw); vec2 dir = vec2(-((a+b)-(c+d)),(a+c)-(b+d)); float rd = max((a+b+c+d)*.03,.008); dir = clamp(dir/(min(abs(dir.x),abs(dir.y))+rd),-8.,8.)*uPx; vec3 A = .5*(T(uv+dir*(-1./6.))+T(uv+dir*(1./6.))); vec3 B = A*.5+.25*(T(uv-dir*.5)+T(uv+dir*.5)); float lb = dot(min(B,4.),lw); vec3 col = (lb<min(M,min(min(a,b),min(c,d)))||lb>max(M,max(max(a,b),max(c,d))))?A:B;
#else
  vec4 m = texture(tC,uv); vec3 col = m.rgb;
#endif
#ifdef SHARP
  vec3 bl = (T(uv+uPx*vec2(1,0))+T(uv-uPx*vec2(1,0))+T(uv+uPx*vec2(0,1))+T(uv-uPx*vec2(0,1)))*.25;
  // Lamba ve siluet sınırlarında keskinleştirme taşmasın. Düz yüzeyde dokuyu koru.
  float y = dot(col,luma), komsu = dot(bl,luma);
  float fark = (y-komsu)/(y+komsu+.002);
  float detay = clamp(fark*.91,-.16,.16)*(1.-smoothstep(.28,.78,abs(fark)));
  col = mix(max(col+(col-bl)*.22,0.),col*(1.+detay),uL.y);
#endif
#ifdef DOF
  vec4 d4 = texture(tD,uv); float k = max(abs(coc(m.a))*.5,d4.a); col = mix(col,d4.rgb,smoothstep(.35,1.3,k));
#endif
#ifdef HIZ
  { vec2 hd = uv-uHiz.xy; float hk = uHiz.z*smoothstep(.20,.72,length(hd*vec2(1.,.75))); if(hk>.002){ float jt = fract(52.9829189*fract(dot(gl_FragCoord.xy,vec2(.06711056,.00583715)))); vec3 tp = col; for(int i=0;i<10;i++) tp += min(T(uv-hd*hk*(float(i)+jt)*.1),vec3(30.)); col = tp/11.; } }
#endif
#ifdef AGX
  { float a = 0., w = 0.; for(int j=0;j<2;j++) for(int i=0;i<2;i++){ vec4 s = texture(tAO,uv+(vec2(i,j)*2.-1.)*uPx*2.); a += s.r; w += 1.; } a /= w; col *= mix(vec3(1.),vec3(a),.85); }
#endif
#ifdef GUNES
  col += gunes(uv);
#endif
  col += texture(tB,uv).rgb*.085; col *= uG.x*(uPoz>.5 ? texelFetch(tE,ivec2(0),0).r : 1.); col *= mix(vec3(1.),vec3(1.06,1.,.90),uL.x);
  vec2 q = uv-.5; col *= 1.-dot(q,q)*uG.z;
#ifdef SUALTI
  col *= mix(vec3(1.),vec3(.45,.72,.86),sa*uSu.w*smoothstep(.10,.62,dot(q,q)));
#endif
  col = tonDenge(max(col,0.));
#ifdef AGX
  col = agx(col*1.42);
#else
  col = aces(col); float l = dot(col,vec3(.3,.59,.11)); col = mix(vec3(l),col,uG.w); col = pow(col,vec3(1./2.2)); col = mix(col,col*col*(3.-2.*col),.12);
#endif

  if(uRenk.x+uRenk.y+uRenk.z>.001){ float l = dot(col,vec3(.2126,.7152,.0722)); col = max(mix(vec3(l),col,1.+uRenk.y),0.); vec3 s = col*col*(3.-2.*col), e = mix(col,s,uRenk.x); col = mix(e,pow(e,vec3(1.18)),uRenk.x*.6); col += uRenk.z*(vec3(-.022,.000,.040)*(1.-smoothstep(0.,.42,l))+vec3(.045,-.004,-.018)*smoothstep(.35,.95,l)); col = clamp(col,0.,1.); }
  float n = fract(sin(dot(gl_FragCoord.xy+uG.y*61.,vec2(12.9898,78.233)))*43758.5453); col += (n-.5)*.008; o = vec4(col,1.); }
