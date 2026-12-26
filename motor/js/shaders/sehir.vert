layout(location=0) in vec3 aPos; layout(location=1) in uvec2 aKT; layout(location=2) in vec4 aNrm; layout(location=3) in vec2 aUV; layout(location=4) in vec4 aRenk; layout(location=5) in uvec4 aEk;
uniform vec4 uParca;
#ifdef AGAC
layout(location=6) in vec4 iYer; layout(location=7) in vec4 iEk; uniform float uZaman, uRuz; out float vTon;
vec3 yerles(vec3 p, out vec3 nn){ float c = cos(iEk.x), s = sin(iEk.x); mat3 R = mat3(c,0.,-s, 0.,1.,0., s,0.,c); vec3 l = R*(p*iEk.z)*iYer.w; p *= iEk.z*256.; float h = max(l.y-1.5,0.); float f = uZaman*1.3+iYer.x*.35+iYer.z*.27; l.xz += vec2(sin(f),cos(f*.83))*h*h*.0035*uRuz; if(aKT.y==11u||aKT.y==13u){ l += vec3(sin(uZaman*4.1+p.x*.013+p.y*.021),sin(uZaman*3.3+p.z*.017),cos(uZaman*3.7+p.y*.019))*.014*uRuz; } nn = R*aNrm.xyz; return iYer.xyz+l; }
#endif
#ifdef AGAC
#define MRK   /* yaprak dokusu türevle ölçeklenir: centroid türevi Adreno'da bozuyor */
#else
#define MRK centroid
#endif
#ifdef GOLGE
uniform mat4 uGolge;
#ifdef AGAC
out vec2 vUV; flat out ivec2 vKt;
#endif
void main(){ 
#ifdef AGAC
  vec3 nn; vec3 p = yerles(aPos,nn); vUV = aUV*iEk.w; vKt = ivec2(aKT);
#else
  vec3 p = vec3(uParca.x,0.,uParca.y)+aPos*uParca.z;
#endif
  gl_Position = uGolge*vec4(p,1.); }
#else
centroid out vec3 vP; centroid out vec3 vN; MRK out vec2 vUV; centroid out float vD; centroid out float vAO; flat out vec4 vR; flat out ivec4 vE; flat out ivec2 vK;
void main(){ 
#ifdef AGAC
  vP = yerles(aPos,vN); vTon = iEk.y;
#else
  vP = vec3(uParca.x,0.,uParca.y)+aPos*uParca.z; vN = aNrm.xyz;
#endif
  vAO = aNrm.w*.5+.5;
#ifdef AGAC
  vUV = aUV*iEk.w;   // taranmış ağaçta öznitelik normalize gelir (iEk.w = 1): 1/32767 gibi küçük çarpanı Adreno sıfıra yuvarlıyor, yapraklar siliniyordu
#else
  vUV = aUV*(1./256.);
#endif
  vR = aRenk; vE = ivec4(aEk); vK = ivec2(aKT); gl_Position = uVP*vec4(vP,1.); vD = gl_Position.w; }
#endif
