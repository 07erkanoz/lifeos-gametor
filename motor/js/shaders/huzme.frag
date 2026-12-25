#define HQADIM 9
#include "sahne.glsl"
in vec2 vUV; out vec4 o; uniform sampler2D tC, tW; uniform vec4 uTan, uX, uZ, uIl, uH; // uTan: tan*en, tan, kare, yoğunluk | kamera eksenleri
// havadaki ışık: bakış ışını boyunca adım adım, duvarların gölgesiyle
void main(){ float uz = textureLod(tC,vUV,0.).a; vec2 q = (vUV*2.-1.)*uTan.xy; vec3 r = uIl.xyz+uX.xyz*q.x+uZ.xyz*q.y; vec3 e = uCam.xyz; // yalnız oyun düzleminin çevresi; çıplak alevin havası kişinin arkasında kalır ki siluet karanlık dursun
  float zn = 1., zf = -9., t0 = max((zn-e.z)/min(r.z,-1e-3),0.), t1 = min((zf-e.z)/min(r.z,-1e-3),uz); if(t1<=t0){ o = vec4(0.); return; } const int N = 18; float j = fract(52.9829189*fract(dot(gl_FragCoord.xy,vec2(.06711056,.00583715)))+uTan.z*.618), dt = (t1-t0)/float(N), len = length(r); vec3 c = vec3(0.); int m = int(uBol.z+.5); 
  for(int i=0;i<16;i++){ if(i>=m) break; vec3 K = uIK[i].xyz; float R = uIK[i].w*1.2; vec3 ec = K-e; float tc = dot(ec,r)/dot(r,r); vec3 ya = e+r*tc-K; if(dot(ya,ya)>R*R||uH.w<=0.) continue; float yk = uIY[i].w<-1.5 ? .22*uIY[i].x : 1.1; vec3 s = vec3(0.); for(int k=0;k<N;k++){ float t = t0+dt*(float(k)+j); vec3 p = e+r*t; if(p.z>uH.x&&uIY[i].w<-1.5) continue; vec3 L = K-p; float l = length(L); if(l>R) continue; L /= l; float g = koni(i,L); if(g<.004) continue; float at = uIY[i].w<-1.5 ? 1./(l*l+.35) : 1./(l*1.6+.5); at *= max(1.-l/R,0.); g *= at; if(g*yk<.0015) continue; float toz = .55+.9*textureLod(tW,p.xy*.09+vec2(uSu.z*.013,-uSu.z*.007)+p.z*.13,1.).z; s += g*toz*izgaraGolge(p,L,l,.12,HQADIM); } c += uIR[i].rgb*s*yk*dt*len; }
  o = vec4(c*uTan.w,1.); }
