layout(location=0) in vec3 aPos; layout(location=1) in vec3 aNrm; layout(location=2) in vec2 aUV; layout(location=3) in vec4 aPar;
uniform mat4 uMd; // esya ağı (S.esya); durağan bölümde birim
uniform vec4 uSal; // sallanan zincir: bağlı olduğu y, tutulduğu y, üst açı, alt açı
vec3 sal(vec3 p){ p.x += uSal.z*(uSal.x-max(p.y,uSal.y))*step(p.y,uSal.x)+uSal.w*max(uSal.y-p.y,0.); return p; }
#ifdef GOLGE
uniform mat4 uGolge; void main(){ gl_Position = uGolge*uMd*vec4(sal(aPos),1.); }
#else
out vec3 vP; out vec3 vN; out vec2 vUV; out float vD; out vec4 vG; flat out int vK;
void main(){ vP = (uMd*vec4(sal(aPos),1.)).xyz; vN = mat3(uMd)*aNrm; vUV = aUV; vK = int(aPar.x*255.+.5); vG = vec4(aPar.yz,aPar.w,0.); gl_Position = uVP*vec4(vP,1.); vD = gl_Position.w; }
#endif
