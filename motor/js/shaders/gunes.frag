precision highp float; in vec2 vUV; out vec4 o; uniform sampler2D tC; uniform vec4 uGn; // güneşin ekrandaki yeri, en/boy, güç
// ışık huzmesi: pikselden güneşe doğru yürünür; açık gök gören pay kadar ışık gelir. Ağaç, sütun ve çatı arasından süzülür
void main(){ vec2 d = uGn.xy-vUV; float r = length(d*vec2(uGn.z,1.)), j = fract(52.9829189*fract(dot(gl_FragCoord.xy,vec2(.06711056,.00583715)))), s = 0., w = 0.; d *= min(1.,.75/max(r,1e-4));
  for(int i=0;i<24;i++){ float t = (float(i)+j)/24.; vec2 u = vUV+d*t; if(any(greaterThan(abs(u-.5),vec2(.5)))) break; float a = textureLod(tC,u,0.).a, k = .35+t; s += (1.-step(1.,abs(a-900.)))*k; w += k; }
  float f = w>0. ? s/w : 1.; o = vec4(f*f*(.40*exp(-r*7.)+.075*exp(-r*2.4))*uGn.w,0.,0.,1.); }
