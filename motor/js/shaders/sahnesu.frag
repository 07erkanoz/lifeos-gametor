#define HQADIM 10
#include "sahne.glsl"
in vec3 vP; in float vD; layout(location=0) out vec4 o; uniform sampler2D tW, tRefl; uniform vec4 uEk; uniform vec4 uHalka[12]; uniform vec4 uSuR; // uEk: 1/ekran, yansıma açık | uHalka: x, z, doğduğu an, güç
void main(){ float t = uSu.z; vec2 p = vP.xz; float halka=0.; vec2 d = (texture(tW,p*vec2(.16,.30)+t*vec2(.010,.021)).xy*2.-1.)*.55+(texture(tW,p*vec2(.37,.62)-t*vec2(.017,.012)).xy*2.-1.)*.35;
  for(int i=0;i<12;i++){ vec4 h = uHalka[i]; float y = t-h.z; if(h.w<=0.||y<0.||y>3.5) continue; vec2 q = p-h.xy; float r = length(q)+1e-3, w = r-y*.91;
    float genlik = h.w*exp(-y*1.45)*smoothstep(.0,.065,y);
    float dalga = sin(w*28.)*exp(-w*w*22.)*genlik;
    d += q/r*dalga*1.9;
    halka += max(0.,dalga); }
  float uz = distance(uCam.xyz,vP); d *= .075/(1.+uz*.012); vec3 N = normalize(vec3(d.x,1.,d.y)), v = normalize(uCam.xyz-vP); float nv = clamp(dot(N,v),0.,1.), F = fresnelSchlick(vec3(.0204),nv).x;
  vec3 r = reflect(-v,N); vec3 rc = sisRenk(vP+r*20.);
  if(uEk.z>.5){ vec2 s = gl_FragCoord.xy*uEk.xy; vec4 y = vec4(0.); for(int i=0;i<3;i++){ vec2 q = s+vec2(d.x*.55,d.y*1.6)*(1.+float(i)*.55); y += textureLod(tRefl,clamp(q,.002,.998),0.); } rc = y.rgb/3.; }
  vec3 c = rc*F; // ışıkların suda uzayan izi
  int m = int(uBol.z+.5); for(int i=0;i<ISIK_SINIR;i++){ if(i>=m) break; vec3 L = uIK[i].xyz-vP; float l = length(L); if(l<1e-4||l>uIK[i].w*2.2) continue; L /= l; float g = koni(i,L); if(g<=0.) continue; vec3 H = normalize(L+v); float x = H.x/max(H.y,.05)-N.x*1.0, z = H.z/max(H.y,.05)-N.z*1.0; // Geniş ışıkların izi yayılırken tepe parlaklığı düşer.
    float gen = 1.+pow(9.*uIR[i].w/l,2.);
    float iz = exp(-(x*x*900.+z*z*70.)/gen)/gen; float s = izgaraGolge(vP+vec3(0.,.05,0.),L,l,.3,HQADIM); s *= g*(1.-smoothstep(uIK[i].w*1.1,uIK[i].w*2.2,l)); c += uIR[i].rgb*s*(iz*.55/(1.+l*l*.03)+zayif(i,l)*max(L.y,0.)*.012); }
  c += (1.-F)*(yayilan(vP,vec3(0.,1.,0.))+ortam(vec3(0.,1.,0.)))*uSuR.rgb; if(uSuR.w>0.){ float k = texture(tW,p*vec2(.05,.09)+t*vec2(.004,.009)).z*texture(tW,p*vec2(.13,.21)-t*vec2(.011,.005)).z; c += uSuR.rgb*uSuR.w*(.25+4.*k*k); } c += halka*(.065*vec3(.47,.76,.89)+.65*c);
  o = vec4(sahneSis(c,vP),vD); }
