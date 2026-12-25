#include "inst.glsl"
out vec3 vP; out vec3 vN; out vec2 vUV; out float vD; flat out vec4 vLi; out float vH;
#ifdef SKIN
layout(location=4) in uvec4 aJ; layout(location=5) in vec4 aW; uniform highp sampler2D tBone; uniform int uRow;
#include "skin.glsl"
#endif
uniform vec4 uLi; uniform float uFade;
void main(){
#ifdef INST
  float s = iSR.x*4.25; mat3 R = instRot(iYaw*6.2831853,iTilt); vec3 b = iPos*(1./256.); vec3 l = aPos*uExt; vP = b + R*l*s; vN = R*aNrm.xyz; vLi = vec4(iLi.rgb*iLi.rgb*4.,iLi.a); vH = l.y*s;
#elif defined(SKIN)
  vec4 q = vec4(aPos*uExt,1.); mat3x4 B = skinMat(); vP = (uModel*vec4(q*B,1.)).xyz; vN = normalize(mat3(uModel)*(vec4(aNrm.xyz,0.)*B)); vLi = uLi; vH = 9.;
#else
  vP = (uModel*vec4(aPos*uExt,1.)).xyz; vN = mat3(uModel)*aNrm.xyz; vLi = vec4(uLi.rgb*uLi.rgb*4.,uLi.a); vH = 9.;
#endif
#ifdef DYN
  vLi = uLi; // ışığın örnekleneceği dünya konumu
#endif
  vUV = aUV; gl_Position = uVP*vec4(vP,1.); vD = gl_Position.w;
}
