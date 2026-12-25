#include "inst.glsl"
#ifdef SKIN
layout(location=4) in uvec4 aJ; layout(location=5) in vec4 aW; uniform highp sampler2D tBone; uniform int uRow;
#include "skin.glsl"
#endif
#ifdef GOK
uniform mat4 uGolge;
#define uShadowM uGolge
#endif
void main(){
#ifdef INST
  gl_Position = uShadowM*vec4(iPos/256.+instRot(iYaw*6.2831853,iTilt)*(aPos*uExt)*iSR.x*4.25,1.);
#elif defined(SKIN)
  gl_Position = uShadowM*(uModel*vec4(vec4(aPos*uExt,1.)*skinMat(),1.));
#else
  gl_Position = uShadowM*(uModel*vec4(aPos*uExt,1.));
#endif
#ifndef GOK
  gl_Position.xyz = gl_Position.xyz*2.-1.;
#endif
}
