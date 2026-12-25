#define HQADIM 8
#include "sahne.glsl"
in vec3 vP; in vec3 vN; in vec2 vUV; in float vD; in vec4 vG; flat in int vK; layout(location=0) out vec4 o; uniform vec4 uRenk; uniform float uAyna; // kumaş şerit: atkı, flama
void main(){ if(uAyna>.5&&vP.y<uSu.x) discard; vec3 n = normalize(vN), v = normalize(uCam.xyz-vP); if(dot(n,v)<0.) n = -n; float r = abs(fract(vUV.x*7.)-.5)*2., ip = abs(fract(vUV.y*46.)-.5); vec3 a = uRenk.rgb*(.72+.34*r)*(.86+.28*ip); vec3 c = sahneIsik(vP,a,n,n,.9,0.,.92,.6); o = vec4(sahneSis(c,vP),vD); }
