#define HQADIM 9
#include "sahne.glsl"
in vec2 vUV; out vec4 o; uniform sampler2D tC, tW; uniform vec4 uTan, uX, uZ, uIl, uH; // uTan: tan*en, tan, kare, yoğunluk | kamera eksenleri
// havadaki ışık: bakış ışını boyunca adım adım, duvarların gölgesiyle
void main(){ float uz = textureLod(tC,vUV,0.).a; vec2 q = (vUV*2.-1.)*uTan.xy; vec3 r = uIl.xyz+uX.xyz*q.x+uZ.xyz*q.y; vec3 e = uCam.xyz; // yalnız oyun düzleminin çevresi; çıplak alevin havası kişinin arkasında kalır ki siluet karanlık dursun
  float zn = 1., zf = -9., t0 = max((zn-e.z)/min(r.z,-1e-3),0.), t1 = min((zf-e.z)/min(r.z,-1e-3),uz); if(t1<=t0){ o = vec4(0.); return; } const int N = 18; float j = fract(52.9829189*fract(dot(gl_FragCoord.xy,vec2(.06711056,.00583715)))+uTan.z*.618), dt = (t1-t0)/float(N), len = length(r); vec3 c = vec3(0.); int m = int(uBol.z+.5); 
  for(int i=0;i<ISIK_SINIR;i++){ if(i>=m) break; vec3 K = uIK[i].xyz; float R = uIK[i].w*1.2; vec3 ec = K-e; float tc = dot(ec,r)/dot(r,r); vec3 ya = e+r*tc-K; if(dot(ya,ya)>R*R||uH.w<=0.) continue; float yk = uIY[i].w<-1.5 ? .22*uIY[i].x : 1.1; vec3 s = vec3(0.); for(int k=0;k<N;k++){ float t = t0+dt*(float(k)+j); vec3 p = e+r*t; if(p.z>uH.x&&uIY[i].w<-1.5) continue; vec3 L = K-p; float l = length(L); if(l<1e-4||l>R) continue; L /= l; float g = koni(i,L); if(g<.004) continue; float at = uIY[i].w<-1.5 ? 1./(l*l+.35) : 1./(l*1.6+.5); at *= max(1.-l/R,0.); g *= at; if(g*yk<.0015) continue; float toz = .55+.9*textureLod(tW,p.xy*.09+vec2(uSu.z*.013,-uSu.z*.007)+p.z*.13,1.).z; s += g*toz*izgaraGolge(p,L,l,.12,HQADIM); } c += uIR[i].rgb*s*yk*dt*len; }
  // İki farklı derinlikte, dünyaya sabit, rüzgârla kayan ince sis tabakası.
  vec3 isik = c*uTan.w;
  float tul = 0.;
  for(int j=0;j<2;j++){
    float z = -1.2-4.*float(j);
    float t = (z-e.z)/min(r.z,-.001);
    vec3 p = e+r*t;
    vec2 uv = vec2(p.x-uSu.z*uH.y*(.7+.45*float(j)),p.y);
    float a = textureLod(tW,uv*vec2(.038,.35)+float(j)*.37,2.).z;
    float b = textureLod(tW,uv*vec2(.097,.58)+vec2(-uSu.z*.006,.31),1.).z;
    float h = uSu.y>.5 ? 1.-smoothstep(1.,10.,p.y-uSu.x) : .45;
    tul += smoothstep(0.,1.2,uz-t)*smoothstep(.29,.75,.65*a+.35*b)*(.24+.76*h);
  }
  float par = dot(isik,vec3(.3,.59,.11));
  float sis = uH.z*min(tul,1.)*smoothstep(.0001,.017,par)*.36;
  o = vec4(isik*(1.+sis*.42)+vec3(.08,.088,.096)*sis,sis); }
