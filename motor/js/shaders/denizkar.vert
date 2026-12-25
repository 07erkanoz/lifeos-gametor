// 0: parçacık (iS.z: 0 damla/köpük, 1 kabarcık, 2 ışıltı, 3 mürekkep) 1: suda asılı zerrecik
uniform int uKind; uniform float uSay; layout(location=0) in vec4 iP; layout(location=1) in vec4 iC; layout(location=2) in vec4 iS; out vec2 vQ; out vec4 vC; out vec3 vP; out float vD; flat out float vT;
#define KOSE
#include "deniz.glsl"
float h1(float n){ return fract(sin(n*127.1)*43758.5453); }
void main(){ vec2 q = vec2(gl_VertexID&1,(gl_VertexID>>1)&1)*2.-1.; vQ = q; vec3 R = normalize(vec3(uVP[0][0],uVP[1][0],uVP[2][0])), F = normalize(vec3(uVP[0][3],uVP[1][3],uVP[2][3])), U = cross(R,F); vec3 p; float id = float(gl_InstanceID);
  if(uKind==0){ float c = cos(iS.x), s = sin(iS.x); if(iS.z>.5&&iS.z<1.5){ c = 1.; s = 0.; } q = mat2(c,s,-s,c)*q; p = iP.xyz+(R*q.x+U*q.y)*iP.w; vC = iC; vT = iS.z; }
  else { vec3 B = vec3(44.,26.,30.), r = vec3(h1(id),h1(id+.37),h1(id+.71))*B+vec3(sin(uDz.y*.21+id),-uDz.y*.12+sin(uDz.y*.33+id*2.)*.4,cos(uDz.y*.17+id))*.9; vec3 c = vec3(uCam.x,uCam.y,uDz.x-B.z*.5+1.); p = c+mod(r-c,B)-B*.5; float iri = pow(h1(id+.9),5.), b = (.011+.050*iri)*uSa.z; p += (R*q.x+U*q.y)*b; float su = step(p.y,dalga(p.xz).x-.15); vC = vec4((uS0.rgb*2.6+uSunCol.rgb*.10*kostik(p))*isikSon(max(-p.y,0.)),su*mix(.62,.24,iri)*step(h1(id+.13),uSay)); vT = 4.; }
  vP = p; gl_Position = uVP*vec4(p,1.); vD = gl_Position.w; }
