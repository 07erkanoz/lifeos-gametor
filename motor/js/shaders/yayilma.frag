#define HQADIM 6
#include "sahne.glsl"
in vec2 vUV; out vec4 o; uniform highp sampler2D tOnce; uniform vec4 uY; // 1/boy, tazeleme
void main(){ vec2 e = uY.xy, p = vUV*uBol.xy; float s = sdf2(p); vec3 L = vec3(0.); float w = 0.; for(int i=0;i<4;i++){ vec2 k = i<2 ? vec2(float(i)*2.-1.,0.) : vec2(0.,float(i)*2.-5.); vec2 q = vUV+k*e; float a = sdf2(q*uBol.xy)<-.05 ? .30 : 1.; L += textureLod(tOnce,q,0.).rgb*a; w += 1.; } L = L/w*.985; if(s<-.1) L *= .55;
  int m = int(uBol.z+.5); for(int i=0;i<ISIK_SINIR;i++){ if(i>=m) break; vec2 d = p-uIK[i].xy; float z = uIK[i].z-uDilim.x; float r = dot(d,d); if(r>6.) continue; float g = uIY[i].w<-1.5 ? exp(-r*2.2) : exp(-r*2.2)*.25; L += uIR[i].rgb*g*.030*exp(-max(abs(z)-2.,0.)*.5); } o = vec4(min(L,vec3(40.)),1.); }
