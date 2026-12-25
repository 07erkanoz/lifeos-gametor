#include "deniz.glsl"
in vec2 vU; in vec3 vP; in float vD; layout(location=0) out vec4 o; uniform sampler2D tW;
void main(){ if(tabanY(vec2(vP.x,uDz.x-.5))>vP.y+.1) discard; float n = texture(tW,vec2(vU.x*.07+uDz.y*.02,uDz.y*.013)).z, k = vU.y; float a = smoothstep(0.,.75,k)*smoothstep(1.,.86,k); float u = smoothstep(.70,.82,k)*smoothstep(1.,.92,k); vec3 c = mix(uS0.rgb*1.3,gokR(vec3(0.,.6,-.8),5.)*1.2,a*.5)+uSunCol.rgb*u*(.10+.35*n*n); float al = a*(.35+.35*n)+u*.35; o = vec4(c*al,al); }
