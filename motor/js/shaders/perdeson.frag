// gölge perdesi: karakterin, arkadaki pusa ve duvara büyüyerek düşen yumuşak gölgesi. uK.x 1: son birleştirme (çarpma), 0: bulanıklaştırma
precision highp float; in vec2 vUV; out vec4 o; uniform sampler2D tH, tC; uniform vec4 uP, uRenk; uniform vec4 uK; // uP: adım | uK: tür, perdenin derinliği, geçiş, su çizgisi
void main(){
  if(uK.x>.5){ float m = textureLod(tH,vUV,0.).r; o = vec4(mix(vec3(1.),uRenk.rgb,clamp(m,0.,1.)),1.); return; }
  float s = 0., w = 0.; for(int i=-6;i<=6;i++){ float k = exp(-float(i*i)*.055); s += textureLod(tH,vUV+uP.xy*float(i),0.).r*k; w += k; } s /= w;
  if(uK.y>0.) s *= smoothstep(uK.y,uK.y+uK.z,textureLod(tC,vUV,0.).a); o = vec4(s,0.,0.,1.); }
