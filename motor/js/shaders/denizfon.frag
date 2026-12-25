#include "deniz.glsl"
in vec3 vR; layout(location=0) out vec4 o;
void main(){ vec3 r = normalize(vR); float t = (uDz.x-uCam.z)/min(r.z,-1e-3); vec3 a = uCam.xyz+r*t; float su = step(a.y,dalga(a.xz).x);
  if(su>.5){ float y = min(a.y+r.y*31.5,-.05); o = vec4(suRenk(y,r),200.); } else { vec3 c = gokR(r,textureSize(tEnv,0).x>3000 ? 0. : 0.); o = vec4(mix(c,uDm.rgb,exp(-max(r.y,0.)*22.)*.55),200.); } }
