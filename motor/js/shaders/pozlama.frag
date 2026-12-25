precision highp float; in vec2 vUV; out vec4 o; uniform sampler2D tC, tO; uniform vec4 uK; // göz uyumu: hız, en az, en çok, anahtar parlaklık
void main(){ float s = 0., w = 0.; for(int j=0;j<8;j++) for(int i=0;i<8;i++){ vec2 u = (vec2(i,j)+.5)/8.; float a = exp(-dot(u-.5,u-.5)*3.5); vec3 c = min(texture(tC,u).rgb,vec3(12.)); s += log(max(dot(c,vec3(.3,.59,.11)),.0015))*a; w += a; }
  float h = clamp(pow(uK.w/exp(s/w),.72),uK.y,uK.z), e = texelFetch(tO,ivec2(0),0).r; o = vec4(e<=0.||uK.x>=1. ? h : mix(e,h,uK.x)); }
