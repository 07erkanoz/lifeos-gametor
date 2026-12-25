#define HQADIM 16
#include "sahne.glsl"
in vec3 vP; in vec3 vN; in vec2 vUV; in float vD; in vec4 vG; flat in int vK; layout(location=0) out vec4 o; uniform sampler2DArray tGA, tGN; uniform float uAyna; uniform sampler2D tW;
void main(){
  if(uAyna>.5&&vP.y<uSu.x) discard; vec3 n = normalize(vN), k3 = vec3(vUV,float(vK)); vec4 a = texture(tGA,k3), t = texture(tGN,k3); vec2 d = t.xy*2.-1.;
  vec3 dx = dFdx(vP), dy = dFdy(vP); vec2 ux = dFdx(vUV), uy = dFdy(vUV); vec3 px = cross(dy,n), py = cross(n,dx), T = px*ux.x+py*uy.x, B = px*ux.y+py*uy.y; float im = inversesqrt(max(max(dot(T,T),dot(B,B)),1e-20)); vec3 N = normalize((T*d.x+B*d.y)*im*.95+n*sqrt(max(1.-dot(d,d),.05)));
  float rough = clamp(t.z,.12,1.), ao = t.w*vG.x, metal = vK==4 ? .55 : 0.; vec3 alb = a.rgb*(.35+vG.y*1.3); if(vK==4) alb *= .75;
  // büyük lekeler, suya yakın ıslaklık ve yosun
  float l1 = texture(tGA,vec3(vP.xy*.031+vP.z*.05,7.)).a, l2 = texture(tGA,vec3(vP.yx*.11+vP.z*.07,2.)).a; alb *= mix(.62,1.18,smoothstep(.2,.8,l1*.6+l2*.4));
  if(uSu.y>.5){ float h = vP.y-uSu.x, y = (1.-smoothstep(.0,1.5,h-l1*1.3))*step(0.,h+3.); vec3 ys = texture(tGA,vec3(vUV,7.)).rgb*vec3(.62,.80,.45); alb = mix(alb,ys*.8,y*smoothstep(.35,.62,l2+N.y*.25)*.8); float is = 1.-smoothstep(.1,1.1,h-l2*.7); alb *= mix(1.,.5,is); rough = mix(rough,.16,is*.8); }
  float gol = smoothstep(.62,.72,l1)*smoothstep(.75,.95,n.y)*.8; rough = mix(rough,.10,gol); alb *= 1.-.35*gol; N = normalize(mix(N,n,gol*.7)); // taş üstünde ince su
  // Dünya koordinatlarında nem izi. Metal ve ahşap taşın mineral rengini almaz.
  float yansi = 0.;
  if (uSu.y > .5 && uOrtU.w > 0. && vK != 3 && vK != 4) {
    float h = max(0.,vP.y-uSu.x);
    vec2 uv = vec2(vP.x+.73*vP.z,h);
    float iz = textureLod(tGA,vec3(uv*vec2(.43,.047),7.),1.).a;
    float nem = uOrtU.w*(1.-smoothstep(.15,3.6,h-iz*1.9))*(1.-abs(n.y));
    alb *= mix(vec3(1.),vec3(.52,.66,.57),nem);
    rough = mix(rough,min(rough,.23),nem);
    // Aynı iki dalga katmanını duvar üstüne taşı, ışığı su çizgisinden uzaklaştıkça söndür.
    vec2 a = textureLod(tW,uv*vec2(.16,.30)+uSu.z*vec2(.010,.021),1.).xy;
    vec2 b = textureLod(tW,uv*vec2(.37,.62)-uSu.z*vec2(.017,.012),1.).xy;
    float dalga = 1.-smoothstep(.01,.18,abs(a.x+b.y-1.));
    yansi = nem*exp(-h*.72)*(.35+dalga*1.7);
  }
  // Ayak ve sandık altında kenar vurgusu temas gölgesini örtmesin.
  float temas = blobAO(vP,n);
  vec3 c = sahneIsik(vP,alb,N,n,rough,metal,ao*temas,0.);
  c += yansi*alb*ao*(ortam(N)+c)*vec3(.42,.82,1.);
  c += temas*vG.z*vec3(1.,.64,.32)*.15*smoothstep(-.08,.72,n.y+n.z*.34)*(.6+.8*l2);
  o = vec4(sahneSis(c,vP),vD);
}
