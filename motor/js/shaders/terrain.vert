layout(location=0) in vec4 aPos; layout(location=2) in vec4 aNrm;
out vec3 vP; out vec3 vN; out float vD; out float vM;
float h2(vec2 p){ p=fract(p*vec2(.3183,.3678)+.1); p*=17.; return fract(p.x*p.y*(p.x+p.y)); }
float vn(vec2 p){ vec2 i=floor(p),f=p-i; f=f*f*(3.-2.*f); return mix(mix(h2(i),h2(i+vec2(1,0)),f.x),mix(h2(i+vec2(0,1)),h2(i+vec2(1,1)),f.x),f.y); }
void main(){ vP = aPos.xyz*vec3(uProbe.y/61440.,1./1024.,uProbe.y/61440.); vN = aNrm.xyz; gl_Position = uVP*vec4(vP,1.); vD = gl_Position.w; vM = vn(vP.xz*.11)*.6+vn(vP.xz*.27+7.)*.4; }
