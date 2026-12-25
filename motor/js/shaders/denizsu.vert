layout(location=0) in vec2 aQ; out vec3 vP; out float vD; out vec4 vK;
#define KOSE
#include "deniz.glsl"
void main(){ float z = uDz.x-aQ.y, x = uCam.x+aQ.x*(1.+aQ.y*.02); vec4 w = dalga(vec2(x,z)); vP = vec3(x,w.x,z); vK = w; gl_Position = uVP*vec4(vP,1.); vD = gl_Position.w; }
