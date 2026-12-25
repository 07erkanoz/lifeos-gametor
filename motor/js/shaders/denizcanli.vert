layout(location=0) in vec3 aPos; layout(location=1) in vec2 aRM; layout(location=2) in vec4 aNrm; layout(location=3) in vec2 aUV; uniform float uExt;
#ifdef SKIN
layout(location=4) in uvec4 aJ; layout(location=5) in vec4 aW; uniform highp sampler2D tBone; uniform int uRow; uniform mat4 uModel; uniform vec4 uTint; uniform float uGlow;
#include "skin.glsl"
#else
layout(location=4) in vec4 iP; layout(location=5) in vec4 iQ; layout(location=6) in vec4 iE; layout(location=7) in vec4 iR;
#include "canli.glsl"
#endif
vec3 dq(vec4 q, vec3 v){ return v+2.*cross(q.xyz,cross(q.xyz,v)+q.w*v); }
#ifndef GOLGE
out vec3 vP; out vec3 vN; out vec2 vUV; out float vD; flat out vec4 vR;
#endif
void main(){ vec3 l = aPos*uExt, n = aNrm.xyz, p;
#ifdef SKIN
  mat3x4 B = skinMat(); p = (uModel*vec4(vec4(l,1.)*B,1.)).xyz; n = mat3(uModel)*(vec4(n,0.)*B); vec4 r = vec4(uTint.rgb,uGlow);
#else
  kivir(l,n,iE,iP.w,iP.xyz); p = iP.xyz+dq(iQ,l*iP.w); n = dq(iQ,n); vec4 r = iR;
  if(uTur==5&&iP.y<-.6){ float st = max(-2.,iP.y), en = -.5-st, ex = p.y-st; if(ex>0.){ float y = en*(1.-exp(-ex/en)); p.y = st+y; p.x += (ex-y)*.8; } } // uzun bitki yüzeyi delmez: ucu suyun altında akıntıyla yatar
#endif
#ifdef GOLGE
  gl_Position = uShadowM*vec4(p,1.); gl_Position.xyz = gl_Position.xyz*2.-1.;
#else
  vP = p; vN = n; vUV = aUV; vR = r; gl_Position = uVP*vec4(p,1.); vD = gl_Position.w;
#endif
}
