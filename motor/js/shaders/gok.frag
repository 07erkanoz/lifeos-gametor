in vec3 vR; layout(location=0) out vec4 o;
#include "atmosfer.glsl"
uniform vec4 uGece; uniform vec2 uGok2; // ay yönü, geceleyin 1
#ifdef KUP
uniform vec3 uS, uAk; uniform vec4 uB; // güneş yönü, bulut ışığı, (bulut, pus, zaman, sis)
#define SUN uS
#define BLT uB.x
#define ZMN uB.z
#else
#define SUN uSunG.xyz
#define BLT uHava.x
#define ZMN uHava.z
uniform vec4 uSunG; uniform vec3 uAk;
#endif
#ifdef KUP
uniform vec3 uYk, uYr;
vec3 uYukariB(){ return uYk; } vec3 uYerB(){ return uYr; }
#else
vec3 uYukariB(){ return uYukari.rgb; } vec3 uYerB(){ return uYerIsik.rgb; }
#endif
uniform sampler2D tBulA, tBulB; uniform vec4 uKub; // hacimli bulut haritaları (bulut.js): geçiş, yaşları, şimşek
vec4 bulOku(sampler2D t, vec3 r, float yas){ vec2 k = vec2(16.,7.)*yas/1900.*r.y; vec3 d = normalize(vec3(r.x+k.x,max(r.y,.0),r.z+k.y)); float yk = asin(clamp(d.y,0.,1.)); return textureLod(t,normalize(d.xz+1e-6)*(1.-yk/1.5707963)*.5+.5,0.); }
vec4 bulutlar(vec3 r){ if(r.y<=0.) return vec4(0.,0.,0.,1.); return mix(bulOku(tBulB,r,uKub.z),bulOku(tBulA,r,uKub.y),uKub.x); }
void main(){
  vec3 r = normalize(vR);
#ifdef KUP
  vec3 c = gokRenk(r,SUN,uB.y); float yb = 1.-smoothstep(-.02,-.25,r.y); vec3 gri = vec3(dot(uYukariB(),vec3(.33)))*vec3(.92,.98,1.05)*(.85+.3*max(r.y,0.)); c = mix(c,gri,BLT*BLT*BLT*.92); vec4 b = bulutlar(r); c = c*b.a+b.rgb; c += uGece.w*(vec3(.0035,.006,.013)*(1.-BLT*.6)+vec3(.030,.021,.016)*exp(-max(r.y,0.)*7.)); c = mix(uYerB(),c,smoothstep(-.12,-.01,r.y)); o = vec4(min(c,vec3(60.)),1.);
#else
  vec3 c = textureLod(tProbeA,r,0.).rgb; float ac = 0.;
  if(uGece.w>.02&&r.y>0.){ vec3 q = r*190.; vec3 id = floor(q); float h = fract(sin(dot(id,vec3(12.9898,78.233,45.164)))*43758.5453); vec3 f = fract(q)-.5; float y = step(.9965,h)*smoothstep(.32,.0,length(f))*(.6+.4*sin(uCam.w*3.+h*900.)); ac = y*smoothstep(.02,.25,r.y); c += vec3(.9,.95,1.)*ac*.35*uGece.w; float m = dot(r,uGece.xyz); c += vec3(.95,.93,.85)*uGece.w*(smoothstep(.99985,.99990,m)*2.2*(.7+.3*texture(tGur,r.xy*6.).r)+.012*pow(max(m,0.),300.)); }
  vec4 b = bulutlar(r); float mu = dot(r,uSunG.xyz); vec3 disk = uAk*(smoothstep(.99994,.99997,mu)*40.+.35*pow(max(mu,0.),1800.)); c = (c+disk)*b.a+b.rgb*(1.+uKub.w*2.2*smoothstep(.25,.8,texture(tGur,r.xz*.6+floor(ZMN)*.37).r));
  { float ka = degrees(acos(clamp(-mu,-1.,1.))), g = uGok2.x*(1.-uGece.w); if(g>.01&&r.y>0.){ vec3 x = vec3(ka)-vec3(42.2,41.3,40.4); c += uGok2.y*g*(exp(-x*x*1.6)*vec3(1.,.85,1.1)+exp(-pow(vec3(ka)-vec3(50.6,51.9,53.2),vec3(2.))*.8)*.28+.10*step(ka,40.6))*(1.-smoothstep(.3,.6,r.y)); } } /* gökkuşağı: güneşin tam karşısında, çevresinde 42 derece */ c = mix(c,textureLod(tProbeA,vec3(r.x,.03,r.z),2.5).rgb,exp(-max(r.y,0.)*mix(26.,7.,min(uFog.w*160.,1.)))*.9); o = vec4(min(c,vec3(60.)),900.);
#endif
}
