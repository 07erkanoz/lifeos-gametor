layout(location=0) in vec3 aPos; layout(location=1) in vec3 aNrm; layout(location=2) in vec2 aUV; layout(location=3) in vec4 aPar;
#ifdef GOLGE
uniform mat4 uGolge; void main(){ gl_Position = uGolge*vec4(aPos,1.); }
#else
out vec3 vP; out vec3 vN; out vec2 vUV; out float vD; out vec4 vG; flat out int vK;
void main(){ vP = aPos; vN = aNrm; vUV = aUV; vK = int(aPar.x*255.+.5); vG = vec4(aPar.yz,aPar.w,0.); gl_Position = uVP*vec4(aPos,1.); vD = gl_Position.w; }
#endif
