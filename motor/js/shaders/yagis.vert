#define KOSE
// havada süzülen tanecikler: 0 kar, 1 kül ve kor, 2 toz, 3 yaprak. Kutunun içinde döner durur; kamerayla kayar, bölümün boyu önemsizdir
uniform vec4 uYg, uYr, uYk; out vec2 vQ; out vec4 vC; out float vD; flat out float vT; // tür, güç, iri, zaman | renk, ışıma | kutu merkezi
float h1(float n){ return fract(sin(n*127.1)*43758.5453); }
void main(){ vec2 q = vec2(gl_VertexID&1,(gl_VertexID>>1)&1)*2.-1.; vQ = q; vT = uYg.x; float id = float(gl_InstanceID), t = uYg.w, a = h1(id+.9), b = h1(id+.13);
  vec3 B = vec3(uYk.w*2.2,uYk.w*1.3,26.), r = vec3(h1(id),h1(id+.37),h1(id+.71))*B; float dus = uYg.x<.5 ? -(.9+1.3*a) : uYg.x<1.5 ? .35+.6*a : uYg.x<2.5 ? .03*sin(t*.3+id) : -(.45+.4*a);
  r += vec3((uWind.x*uWind.z*1.6+(uYg.x<.5?-.7:.25))*t*(.7+.6*b)+sin(t*(.5+a)+id*3.)*(uYg.x>2.5?1.:.35),dus*t,cos(t*(.4+b)+id)*.3);
  vec3 c = vec3(uYk.xy,-5.), p = c+mod(r-c,B)-B*.5; float boy = uYg.z*(uYg.x<.5 ? .016+.034*a*a : uYg.x<1.5 ? .012+.02*a : uYg.x<2.5 ? .008+.012*a : .05+.05*a); if(uYg.x<.5&&p.z>4.) boy *= 1.6;
  if(uYg.x>2.5){ float f = t*(1.+a*2.)+id; q.x *= abs(cos(f))+.15; q = mat2(cos(f*.7),sin(f*.7),-sin(f*.7),cos(f*.7))*q; }
  vec3 R = normalize(vec3(uVP[0][0],uVP[1][0],uVP[2][0])), F = normalize(vec3(uVP[0][3],uVP[1][3],uVP[2][3])), U = cross(R,F); p += (R*q.x+U*q.y)*boy;
  float yan = uYr.w>0. ? .35+.65*pow(.5+.5*sin(t*(1.5+3.*a)+id*7.),2.) : 1.; vC = vec4(uYr.rgb*(1.+uYr.w*12.*yan)*(.7+.5*b),(uYg.x>1.5&&uYg.x<2.5 ? .35 : .85)*step(h1(id+.55),uYg.y)*yan);
  gl_Position = uVP*vec4(p,1.); vD = gl_Position.w; }
