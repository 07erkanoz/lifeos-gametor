// su içinde güneş huzmeleri: bakış ışını boyunca yüzeydeki mercek ışığı toplanır
#include "deniz.glsl"
in vec2 vUV; layout(location=0) out vec4 o; uniform sampler2D tC; uniform vec4 uTan; uniform vec4 uX, uY, uZ;
void main(){ float dz = min(texture(tC,vUV).a,95.); vec2 n = vUV*2.-1.; vec3 r = uZ.xyz+uX.xyz*n.x*uTan.x+uY.xyz*n.y*uTan.y; float rl = length(r); vec3 e = uCam.xyz; float t0 = (uDz.x-e.z)/min(r.z,-1e-3), t1 = min(dz,t0+58.); if(t1<=t0){ o = vec4(0.); return; }
  float j = fract(52.9829189*fract(dot(gl_FragCoord.xy,vec2(.06711056,.00583715)))+uTan.z*.618); vec3 s = vec3(0.); float dt = (t1-t0)/float(ADIM); 
  for(int i=0;i<ADIM;i++){ float t = t0+(float(i)+j)*dt; vec3 p = e+r*t; if(p.y>-.05) continue; float d = -p.y; vec2 q = p.xz+uLs.xz/uLs.y*d; float k = kostikH(q,.34); k = smoothstep(.35,2.3,k*1.2); s += k*exp(-uAb.rgb*d*1.4)*exp(-uGo.rgb*(t-t0)*rl*.9)*smoothstep(.05,1.5,d)*exp(-d*.022); }
  float f = .35+1.5*pow(max(dot(normalize(r),uLs.xyz),0.),2.); o = vec4(s*dt*rl*uSunCol.rgb*uS0.rgb*uDt.w*f,1.); }
