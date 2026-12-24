#include "inst.glsl"
void main(){
#ifdef INST
  gl_Position = uShadowM*vec4(iPos/256.+instRot(iYaw*6.2831853,iTilt)*(aPos*uExt)*iSR.x*4.25,1.);
#else
  gl_Position = uShadowM*(uModel*vec4(aPos*uExt,1.));
#endif
  gl_Position.xyz = gl_Position.xyz*2.-1.;
}
