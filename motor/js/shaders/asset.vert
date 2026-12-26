#include "inst.glsl"
out vec3 vP; out vec3 vN; out vec2 vUV; out float vD; flat out vec4 vLi; out float vH;
#ifdef SKIN
layout(location=4) in uvec4 aJ; layout(location=5) in vec4 aW; uniform highp sampler2D tBone; uniform int uRow;
#include "skin.glsl"
#endif
#if defined(DYN) && defined(GOK) && !defined(SKIN)
#define HASAR
// göçükler (hasar.js): xyz yer, w yarıçap; xyz itilme yönü, w derinlik. Uzunluklar metre, araç uzayında.
uniform int uHasN; uniform vec4 uHasY[10], uHasD[10]; out vec4 vHas;   /* xyz araç uzayında yer, w hasar */
void ezil(inout vec3 l, inout vec3 n){ vHas = vec4(l,0.); if(uHasN==0) return; vec3 it = vec3(0.), eg = vec3(0.);
  vec3 a = l*vec3(11.,13.,9.)+l.zxy*5., kv = sin(a)*sin(a.yzx*1.7+1.3); float kir = kv.x+kv.y*.6;   // sac katlanması
  for(int i=0;i<10;i++){ if(i>=uHasN) break; vec3 d = l-uHasY[i].xyz; d.y *= .8; float r = uHasY[i].w, w = exp(-dot(d,d)/(r*r)), k = uHasD[i].w*w; it += uHasD[i].xyz*k*(1.+.32*kir); eg += k*(-2.*d/(r*r)+cos(a)*3.2)*dot(uHasD[i].xyz,n); vHas.w = max(vHas.w,w*smoothstep(.0,.16,uHasD[i].w)); }
  l += it; n = normalize(n-eg*.9); }
#endif
uniform vec4 uLi; uniform float uFade;
void main(){
#ifdef INST
  float s = iSR.x*4.25; mat3 R = instRot(iYaw*6.2831853,iTilt); vec3 b = iPos*(1./256.); vec3 l = aPos*uExt; vP = b + R*l*s; vN = R*aNrm.xyz; vLi = vec4(iLi.rgb*iLi.rgb*4.,iLi.a); vH = l.y*s;
#elif defined(SKIN)
  vec4 q = vec4(aPos*uExt,1.); mat3x4 B = skinMat(); vP = (uModel*vec4(q*B,1.)).xyz; vN = normalize(mat3(uModel)*(vec4(aNrm.xyz,0.)*B)); vLi = uLi; vH = q.y;   // duruş pozunda yerden yükseklik: kıyafet boyama üstü alttan ayırır
#else
  vec3 yl = aPos*uExt, yn = aNrm.xyz;
#ifdef HASAR
  ezil(yl,yn);
#endif
  vP = (uModel*vec4(yl,1.)).xyz; vN = mat3(uModel)*yn; vLi = vec4(uLi.rgb*uLi.rgb*4.,uLi.a); vH = 9.;
#endif
#ifdef DYN
  vLi = uLi; // ışığın örnekleneceği dünya konumu
#endif
  vUV = aUV; gl_Position = uVP*vec4(vP,1.); vD = gl_Position.w;
}
