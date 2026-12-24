#include "inst.glsl"
out vec3 vP; out vec3 vN; out vec2 vUV; out float vD; flat out vec4 vLi; out vec2 vAO;
uniform vec3 uFadeD; // yakın, uzak, ezilme
uniform vec4 uLi;
void main(){
  vec3 l = aPos*uExt;
#ifdef INST
  float s = iSR.x*4.25, rnd = iSR.y; vec3 b = iPos*(1./256.); float dc = distance(b.xz,uCam.xz); s *= 1.-smoothstep(uFadeD.x,uFadeD.y,dc+rnd*(uFadeD.y-uFadeD.x)*.5);
  mat3 R = instRot(iYaw*6.2831853,iTilt); vLi = vec4(iLi.rgb*iLi.rgb*4.,iLi.a);
#else
  float s = length(uModel[1].xyz), rnd = .5; vec3 b = uModel[3].xyz; mat3 R = mat3(uModel)/s; vLi = vec4(uLi.rgb*uLi.rgb*4.,uLi.a);
#endif
  vP = b + R*l*s; vN = R*aNrm.xyz; float sw = aCol.y;
  // rüzgar: büyük dalga + yaprak titremesi
  float ph = dot(b.xz,vec2(.13,.17)), g = sin(uCam.w*1.1+ph*1.7)*.5+sin(uCam.w*2.3+ph*3.1+rnd*4.)*.3; float fl = sin(uCam.w*7.+rnd*40.+l.x*5.+l.z*4.)*.12;
  vP.xz += uWind.xy*(.35+g)*sw*uWind.z*.32*s; vP.y += fl*sw*uWind.z*.16*s;
  // araç bitkileri iter ve ezer
  vec2 dt = vP.xz-uHero.xz; float q = length((uHeroInv*vec4(vP.x,uHero.y,vP.z,1.)).xz*vec2(.45,.5775)/max(uProbe.zw,vec2(.2))); float pu = smoothstep(1.35,.35,q)*uFadeD.z*step(abs(b.y-uHero.y),2.5); vP.xz += normalize(dt+1e-3)*pu*min(l.y*s,.8)*.8; vP.y -= pu*max(vP.y-b.y,0.)*.72;
  vUV = aUV; vAO = vec2(aCol.x,rnd); gl_Position = uVP*vec4(vP,1.); vD = gl_Position.w;
}
