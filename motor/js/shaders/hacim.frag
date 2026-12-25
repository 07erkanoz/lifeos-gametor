precision highp float; precision highp sampler2D; in vec2 vUV; out vec4 o; // ışık hacmi: her göz için rastgele ışınlar yükseklik haritasında yürür; boşluğa çıkan gök görür, duvara/yere çarpan oranın ışığını toplar
uniform sampler2D tYuk; uniform vec4 uKat, uGunes, uGunC, uGokY, uGokU; // uKat: yükseklik (m), dünya boyu, kare tohumu, kapalılık | tYuk: renk, yükseklik/64
#define YUK(p) (textureLod(tYuk,(p)/uKat.y+.5,0.).a*64.)
float h1(vec3 p){ p = fract(p*vec3(.1031,.1030,.0973)); p += dot(p,p.yzx+33.33); return fract((p.x+p.y)*p.z); }
float gunes(vec3 p){ if(uGunes.y<.02) return 0.; float t = 1.2; for(int i=0;i<14;i++){ vec3 q = p+uGunes.xyz*t; if(q.y>46.) break; if(YUK(q.xz)>q.y) return 0.; t *= 1.27; } return 1.; }
void main(){ vec3 p = vec3((vUV.x-.5)*uKat.y,uKat.x,(vUV.y-.5)*uKat.y); vec3 L = vec3(0.); float gok = 0., gw = 0.; float r0 = h1(vec3(gl_FragCoord.xy,uKat.z)), r1 = h1(vec3(gl_FragCoord.yx,uKat.z+7.)); const int N = 12; bool icte = YUK(p.xz)>p.y;
  for(int i=0;i<N;i++){ float z = 1.-2.*(float(i)+r0)/float(N), a = 2.39996*float(i)+6.2832*r1, s = sqrt(max(0.,1.-z*z)); vec3 d = vec3(cos(a)*s,z,sin(a)*s); float t = .5, st = 1.; bool bitti = false, ic = icte; vec3 q = p, qo = p; float hq = 0.;
    for(int j=0;j<18;j++){ qo = q; q = p+d*t; if(q.y>46.||t>110.) break; hq = YUK(q.xz); if(q.y<.02||(hq>q.y&&!ic)){ bitti = true; break; } if(hq<=q.y) ic = false; t += st; st *= 1.23; }
    if(!bitti){ if(z>0.){ gok += z; } else L += uGokU.rgb*.12; if(z>0.) gw += z; continue; } if(z>0.) gw += z;
    vec3 n; if(q.y<.02||(d.y<0.&&qo.y>=hq)){ q = p+d*((q.y<.02 ? p.y-.02 : p.y-hq-.05)/max(-d.y,1e-3)); n = vec3(0.,1.,0.); } else { q = qo; float e = uKat.y/512.*1.5; vec2 g = vec2(YUK(q.xz-vec2(e,0.))-YUK(q.xz+vec2(e,0.)),YUK(q.xz-vec2(0.,e))-YUK(q.xz+vec2(0.,e))); n = length(g)>.1 ? normalize(vec3(g.x,0.,g.y)) : -d; }
    vec3 al = textureLod(tYuk,(q.xz+(n.y>.5 ? vec2(0.) : d.xz*1.2))/uKat.y+.5,0.).rgb; al *= al; vec3 gi = uGunC.rgb*max(dot(n,uGunes.xyz),0.); if(dot(gi,gi)>1e-5) gi *= gunes(q+n*.6); gi += mix(uGokU.rgb,uGokY.rgb,n.y)*(n.y>.5 ? .55 : .30); L += al*gi*1.25; }   // 1,25: ikinci sekmenin payı
  o = vec4(L/float(N),gw>0. ? gok/gw : 1.); }
