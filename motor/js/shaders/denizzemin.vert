layout(location=0) in vec3 aPos; layout(location=1) in vec3 aNrm; layout(location=2) in vec2 aUV; layout(location=3) in vec4 aPar; out vec3 vP; out vec3 vN; out vec4 vW; out float vD;
void main(){ vP = aPos; vN = aNrm; vW = aPar; gl_Position = uVP*vec4(vP,1.); vD = gl_Position.w; }
