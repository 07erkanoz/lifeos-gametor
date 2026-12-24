precision highp float; in vec2 vUV; out vec4 o; uniform sampler2D tC, tD, tB; uniform vec2 uPx; uniform vec4 uG; // pozlama, zaman, vinyet, doygunluk
uniform vec4 uL; // sıcaklık, damla
#include "coc.glsl"
vec3 aces(vec3 c){ return clamp((c*(2.51*c+.03))/(c*(2.43*c+.59)+.14),0.,1.); }
vec3 T(vec2 u){ return texture(tC,u).rgb; }
void main(){ vec2 uv = vUV;
#ifdef FXAA
  vec4 m = texture(tC,uv); vec3 lw = vec3(.3,.59,.11); float M = dot(min(m.rgb,4.),lw), a = dot(min(T(uv+uPx*vec2(-1,-1)),4.),lw), b = dot(min(T(uv+uPx*vec2(1,-1)),4.),lw), c = dot(min(T(uv+uPx*vec2(-1,1)),4.),lw), d = dot(min(T(uv+uPx*vec2(1,1)),4.),lw); vec2 dir = vec2(-((a+b)-(c+d)),(a+c)-(b+d)); float rd = max((a+b+c+d)*.03,.008); dir = clamp(dir/(min(abs(dir.x),abs(dir.y))+rd),-8.,8.)*uPx; vec3 A = .5*(T(uv+dir*(-1./6.))+T(uv+dir*(1./6.))); vec3 B = A*.5+.25*(T(uv-dir*.5)+T(uv+dir*.5)); float lb = dot(min(B,4.),lw); vec3 col = (lb<min(M,min(min(a,b),min(c,d)))||lb>max(M,max(max(a,b),max(c,d))))?A:B;
#else
  vec4 m = texture(tC,uv); vec3 col = m.rgb;
#endif
#ifdef SHARP
  vec3 bl = (T(uv+uPx*vec2(1,0))+T(uv-uPx*vec2(1,0))+T(uv+uPx*vec2(0,1))+T(uv-uPx*vec2(0,1)))*.25; col = max(col+(col-bl)*.22,0.);
#endif
#ifdef DOF
  vec4 d4 = texture(tD,uv); float k = max(abs(coc(m.a))*.5,d4.a); col = mix(col,d4.rgb,smoothstep(.35,1.3,k));
#endif
  col += texture(tB,uv).rgb*.085; col *= uG.x; col *= mix(vec3(1.),vec3(1.06,1.,.90),uL.x);
  vec2 q = uv-.5; col *= 1.-dot(q,q)*uG.z; col = aces(col); float l = dot(col,vec3(.3,.59,.11)); col = mix(vec3(l),col,uG.w);
  col = pow(col,vec3(1./2.2)); col = mix(col,col*col*(3.-2.*col),.12);
  float n = fract(sin(dot(gl_FragCoord.xy+uG.y*61.,vec2(12.9898,78.233)))*43758.5453); col += (n-.5)*.018; o = vec4(col,1.); }
