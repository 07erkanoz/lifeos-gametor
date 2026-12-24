layout(location=0) in vec4 aPos; layout(location=2) in vec4 aNrm; out vec3 vP; out vec2 vF; out float vDp; out float vD;
void main(){ vP = aPos.xyz*vec3(uProbe.y/61440.,1./1024.,uProbe.y/61440.); vF = aNrm.xy*1.2; vDp = aPos.w/4096.; gl_Position = uVP*vec4(vP,1.); vD = gl_Position.w; }
