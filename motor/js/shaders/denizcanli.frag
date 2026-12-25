#ifdef GOLGE
void main(){}
#else
#define KALIN .35 // canlılar ve eşya zeminden öne çıksın
#include "deniz.glsl"
in vec3 vP; in vec3 vN; in vec2 vUV; in float vD; flat in vec4 vR; layout(location=0) out vec4 o; uniform sampler2D tA, tN; uniform float uTen;
void main(){ vec4 a = texture(tA,vUV), t = texture(tN,vUV);
#ifdef SKIN
  if(a.a<.045) discard;
#endif
  vec3 n = normalize(vN); if(!gl_FrontFacing) n = -n; vec2 d = t.xy*2.-1.; vec3 dx = dFdx(vP), dy = dFdy(vP); vec2 ux = dFdx(vUV), uy = dFdy(vUV); vec3 px = cross(dy,n), py = cross(n,dx); vec3 T = px*ux.x+py*uy.x, B = px*ux.y+py*uy.y; float im = inversesqrt(max(max(dot(T,T),dot(B,B)),1e-20)); vec3 N = normalize((T*d.x+B*d.y)*im+n*sqrt(max(1.-dot(d,d),.04)));
  float metal = clamp(a.a*2.-1.,0.,1.), em = clamp(1.-a.a*2.,0.,1.), rough = clamp(t.z,.06,1.), ao = t.w, su; vec3 alb = a.rgb*vR.rgb; if(em>.1) metal = 0.;
  vec3 c = denizIsik(vP,alb,N,n,rough,metal,ao,uTen,golgeAl(vP,n),su); c += alb*em*max(vR.w,0.); float kn = 1.-max(dot(n,normalize(uCam.xyz-vP)),0.); c += uS0.rgb*alb*kn*kn*kn*su*exp(vP.y*.05)*1.1;
  if(vR.w<0.){ vec3 v = normalize(uCam.xyz-vP); c += alb*uSunCol.rgb*-vR.w*(.35+.65*clamp(dot(N,normalize(v+vec3(0.,.9,0.))),0.,1.)+.9*kn*kn); } // kahraman dolgusu: seçilsin diye kameradan yumuşak ışık
  o = vec4(denizSis(c,vP,su),vD); }
#endif
