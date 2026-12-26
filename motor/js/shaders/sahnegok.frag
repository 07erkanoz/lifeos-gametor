#define HQADIM 1
#include "sahne.glsl"
// açık gök: ufuktan tepeye renk, güneş ya da ay, yıldız, ince bulut kuşakları, aşağıda bulut denizi. Dağlar gerçek ağdır (yerler.js uzakDag)
in vec2 vUV; out vec4 o; uniform sampler2D tW;
uniform vec4 uTan, uX, uZ, uIl; // tan*en, tan, yansıma mı | kamera eksenleri
uniform vec4 uDisk, uDiskR, uGk, uBlt, uBd; // yön, yarıçap | renk, hale | yıldız, bulut, rüzgâr, ay mı | bulut rengi | bulut denizi: renk, kot (w<-900 yok)
float gur(vec2 p){ return textureLod(tW,p,0.).z; }
float yig(vec2 p){ return gur(p)*.55+gur(p*2.13+.37)*.28+gur(p*4.7+.11)*.17; }
void main(){ vec2 q = (vUV*2.-1.)*uTan.xy; vec3 r = normalize(uIl.xyz+uX.xyz*q.x+uZ.xyz*q.y); if(uTan.z>.5) r.y = -r.y;
  float az = atan(r.x,-r.z), y = r.y; vec3 c = mix(uUfuk.rgb,uTepe.rgb,1.-exp(-max(y+.03,0.)*4.2));
  float d = length(r-uDisk.xyz), R = max(uDisk.w,1e-4); c += uDiskR.rgb*uDiskR.w*(.050*exp(-d*3.2)+.10*exp(-d*11.));
  float b = 0., on = 0.;
  if(uGk.y>0.){ vec2 u = vec2(az*.42+uSu.z*uGk.z*.0009,y*1.75); float a = yig(u), w = yig(u*1.9+vec2(.21,.03)-uSu.z*uGk.z*.0005); b = smoothstep(.50,.86,a*.68+w*.40)*uGk.y*smoothstep(-.02,.10,y); vec2 yn = normalize(vec2(uDisk.x,uDisk.y)-r.xy+1e-4)*.022; on = clamp((a-yig(u+yn*vec2(.42,1.75)))*7.+.35,0.,1.); }
  if(uGk.x>0.){ vec2 h = vec2(az,y)*46., i = floor(h), f = fract(h)-.5; float s = fract(sin(dot(i,vec2(127.1,311.7)))*43758.5453), s2 = fract(s*57.31); vec2 k = f-(vec2(s2,fract(s*91.7))-.5)*.7; float p = step(.80,s)*exp(-dot(k,k)*mix(900.,340.,s2*s2))*(.35+1.5*s2*s2*s2); c += vec3(.80,.88,1.)*p*uGk.x*(.75+.25*sin(uSu.z*(1.+s2*3.)+s*40.))*smoothstep(.0,.16,y)*(1.-b); }
  if(uDisk.w>0.){ float k = smoothstep(R,R*.965,d); vec3 g = uDiskR.rgb; if(uGk.w>.5&&k>0.){ vec2 m = (r.xy-uDisk.xy)/R; float l = yig(m*.17+.3), z = sqrt(max(1.-dot(m,m),0.)); g *= mix(.52,1.12,smoothstep(.34,.62,l))*(.72+.28*z); } c = mix(c,g,k); }
  c = mix(c,uBlt.rgb*(.42+.95*on)+uDiskR.rgb*on*exp(-d*3.)*.16,b*.82);
  if(uBd.w>-900.){ float t = (uBd.w-uCam.y)/min(r.y,-1e-4), v = smoothstep(.012,-.016,y); vec2 p = (uCam.xz+r.xz*min(t,900.))*.0085; float n = yig(p+vec2(uSu.z*uGk.z*.0011,0.)), n2 = yig(p+uGun.xz*.05); float a = clamp((n-n2)*5.+.55,0.,1.); vec3 k = mix(uBd.rgb*.45,uBd.rgb*1.25,a*(.55+.9*n)); c = mix(c,mix(k,uUfuk.rgb,smoothstep(20.,420.,t)),v); }
  else c = mix(c,uUfuk.rgb*.8,smoothstep(0.,-.12,y));
  o = vec4(c,90.); }
