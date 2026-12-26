out vec2 vUV;
#ifdef GUNES
uniform sampler2D tC; uniform vec4 uGn, uGr; flat out float vGun; // güneş dairesinin görünen payı (0..1): yaprak, çatı ve bulut örter
float gunPay(){ if(uGn.w<=0.) return 0.; float s = 0.; for(int i=0;i<16;i++){ float a = float(i)*2.39996, r = sqrt((float(i)+.5)/16.)*uGr.w; vec2 u = uGn.xy+vec2(cos(a)/uGn.z,sin(a))*r; if(any(greaterThan(abs(u-.5),vec2(.5)))) continue; vec4 c = textureLod(tC,u,0.); s += step(abs(c.a-900.),1.)*smoothstep(.12,.5,max(c.r,max(c.g,c.b))/min(60.,22.*max(uGr.r,1e-3))); } return s/16.; }
#endif
void main(){
#ifdef GUNES
  vGun = gunPay();
#endif
  vUV = vec2((gl_VertexID<<1)&2,gl_VertexID&2);
#ifdef ARKA
  gl_Position = vec4(vUV*2.-1.,1.,1.); // en arkada: yalnız boş kalan yer boyanır
#else
  gl_Position = vec4(vUV*2.-1.,0.,1.);
#endif
}
