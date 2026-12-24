precision highp float; in vec2 vUV; out vec4 o; uniform sampler2D tC; uniform vec2 uPx; uniform float uR;
// yarım çözünürlükte altın açı spirali toplama; ön plan bulanıklığı komşulara taşar
#ifndef TAPS
#define TAPS 22
#endif
void main(){ vec4 c0 = texture(tC,vUV); float self = abs(c0.a)*.5; vec3 s = c0.rgb; float w = 1., fg = c0.a<0.? self : 0.; float jitter = fract(52.98*fract(dot(gl_FragCoord.xy,vec2(.0671,.00584))))*6.283;
  for(int i=1;i<TAPS;i++){ float r = sqrt(float(i)/float(TAPS))*uR, a = float(i)*2.39996+jitter*.35; vec4 c = texture(tC,vUV+vec2(cos(a),sin(a))*r*uPx); float k = abs(c.a)*.5; if(c.a>c0.a+.5&&c0.a>=-.5) k = min(k,self*1.6); float m = smoothstep(r-1.,r+1.,k); s += c.rgb*m*(1.+min(dot(c.rgb,vec3(.3)),4.)*.10); w += m*(1.+min(dot(c.rgb,vec3(.3)),4.)*.10); if(c.a<0.) fg = max(fg,k*m); }
  o = vec4(s/w, max(self,fg)); }
