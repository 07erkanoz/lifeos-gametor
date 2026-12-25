precision highp float; in vec2 vUV; out vec4 o; uniform sampler2D tC; uniform vec2 uPx;
#include "coc.glsl"
void main(){ vec4 s = vec4(0.); float w = 0., c0 = 0., mn = 99.; for(int i=0;i<4;i++){ vec4 c = texture(tC,vUV+(vec2(i&1,i>>1)-.5)*uPx); if(any(isnan(c.rgb))||any(isinf(c.rgb))) c.rgb = vec3(0.); /* tek bozuk piksel ışımada parlak lekeye dönmesin */ float k = coc(c.a); float l = 1./(1.+max(c.r,max(c.g,c.b))*.25); s.rgb += c.rgb*l; w += l; c0 += k; mn = min(mn,k); } c0*=.25; if(mn<-1.) c0 = mn; o = vec4(s.rgb/w, c0); }
