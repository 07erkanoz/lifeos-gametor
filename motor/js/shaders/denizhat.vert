// kesit camındaki su çizgisi
out vec2 vU; out vec3 vP; out float vD;
#define KOSE
#include "deniz.glsl"
void main(){ float x = uCam.x+(float(gl_VertexID>>1)/240.-.5)*90.; float k = float(gl_VertexID&1); float w = dalga(vec2(x,uDz.x)).x; vP = vec3(x,w+mix(-.20,.045,k),uDz.x+.02); vU = vec2(x,k); gl_Position = uVP*vec4(vP,1.); vD = gl_Position.w; }
