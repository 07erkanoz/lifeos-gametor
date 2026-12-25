in vec3 vR; layout(location=0) out vec4 o;
#include "atmosfer.glsl"
uniform vec4 uGece; // ay yönü, geceleyin 1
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
float bul(vec2 p, int n){ float s = texture(tGur,p).r*.55; s += texture(tGur,p*2.13+.37).g*.25; if(n>2){ s += texture(tGur,p*4.7+.11).b*.13; s += texture(tGur,p*11.3).a*.07; } else s += .1; return s; }
vec4 bulutlar(vec3 r, int n){
  if(r.y<.015) return vec4(0.); vec2 u = r.xz/(r.y+.09)*.045+ZMN*vec2(.0022,.0009)*.4; float k = mix(.74,.24,BLT), e = bul(u,n), d = smoothstep(k,k+.17,e); if(d<.01) return vec4(0.);
  vec2 sy = normalize(SUN.xz+1e-4)*.013*(1.2-abs(SUN.y)); float g = smoothstep(k,k+.30,bul(u+sy,n))*1.1+smoothstep(k,k+.30,bul(u+sy*2.4,2))*.7; float mu = max(dot(r,SUN),0.); float is = exp(-g*1.9)*(.72+.8*pow(mu,6.)+1.8*pow(mu,40.)*(1.-d)); vec3 c = uAk*is*1.05+uYukariB()*(.62-.28*d);
  return vec4(c,d*smoothstep(.015,.16,r.y));
}
void main(){
  vec3 r = normalize(vR);
#ifdef KUP
  vec3 c = gokRenk(r,SUN,uB.y); float yb = 1.-smoothstep(-.02,-.25,r.y); vec3 gri = vec3(dot(uYukariB(),vec3(.33)))*vec3(.92,.98,1.05)*(.85+.3*max(r.y,0.)); c = mix(c,gri,BLT*BLT*BLT*.92); vec4 b = bulutlar(r,2); c = mix(c,b.rgb,b.a*.92); c += uGece.w*(vec3(.0035,.006,.013)*(1.-BLT*.6)+vec3(.05,.028,.012)*exp(-max(r.y,0.)*7.)); c = mix(uYerB(),c,smoothstep(-.12,-.01,r.y)); o = vec4(min(c,vec3(60.)),1.);
#else
  vec3 c = textureLod(tProbeA,r,0.).rgb; float ac = 0.;
  if(uGece.w>.02&&r.y>0.){ vec3 q = r*190.; vec3 id = floor(q); float h = fract(sin(dot(id,vec3(12.9898,78.233,45.164)))*43758.5453); vec3 f = fract(q)-.5; float y = step(.9965,h)*smoothstep(.32,.0,length(f))*(.6+.4*sin(uCam.w*3.+h*900.)); ac = y*smoothstep(.02,.25,r.y); c += vec3(.9,.95,1.)*ac*.35*uGece.w; float m = dot(r,uGece.xyz); c += vec3(.95,.93,.85)*uGece.w*(smoothstep(.99985,.99990,m)*2.2*(.7+.3*texture(tGur,r.xy*6.).r)+.012*pow(max(m,0.),300.)); }
  vec4 b = bulutlar(r,4); float mu = dot(r,uSunG.xyz); vec3 disk = uAk*(smoothstep(.99994,.99997,mu)*40.+.35*pow(max(mu,0.),1800.))*(1.-BLT); c += disk; c = mix(c,b.rgb,b.a); c = mix(c,textureLod(tProbeA,vec3(r.x,.03,r.z),2.5).rgb,exp(-max(r.y,0.)*mix(26.,7.,min(uFog.w*160.,1.)))*.9); o = vec4(min(c,vec3(60.)),900.);
#endif
}
