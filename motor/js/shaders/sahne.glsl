// kapalı mekân ışığı: en çok 40 canlı ışık, ızgara uzaklık alanından yumuşak gölge, ilk dördüne gölge haritası, köşelerden yayılan ışık
precision highp sampler2DArrayShadow; uniform sampler2DArrayShadow tIsikG; uniform highp sampler3D tOrtam; uniform highp sampler2D tSdf, tYayi;
const int ISIK_SINIR = 40;
layout(std140) uniform Sahne { mat4 uIM[4]; vec4 uIK[ISIK_SINIR]; vec4 uIR[ISIK_SINIR]; vec4 uIY[ISIK_SINIR]; vec4 uBol; vec4 uDilim; vec4 uSisA, uSisU, uOrtU, uOrtA; vec4 uSu, uGolgePay; vec4 uGun, uGunR, uUfuk, uTepe; };
// uGun: güneşe ya da aya doğru yön, haritalı gölgesinin dilimi (-1 yok) | uGunR: renk*güç, var mı | uUfuk/uTepe: açık göğün rengi (uUfuk.w: gök açık mı, uTepe.w: uzaktaki en çok pus)
// uIK: konum, menzil | uIR: renk*güç, ışığın yarıçapı | uIY: yön, koni kosinüsü (-2: her yön; x: havadaki parlaklık) | uBol: en, boy, ışık sayısı, haritalı ışık sayısı | uDilim: z orta, yarı kalınlık, 1/harita boyu, yayılan ışık gücü
// uSisA/uSisU: alt ve üst sis rengi, (yoğunluk, başlangıç) | uOrtU/uOrtA: yukarıdan ve arkadan gelen ortam (uOrtU.w su yansısı) | uSu: su kotu, var mı, zaman, sis geçiş yüksekliği
float sdf2(vec2 p){ return textureLod(tSdf,p/uBol.xy,0.).r; }
float izgaraGolge(vec3 p, vec3 L, float l, float boy, int adim){ float t = .10, r = 1.; for(int i=0;i<adim;i++){ if(t>l-.12) break; vec3 q = p+L*t; float s = max(sdf2(q.xy),abs(q.z-uDilim.x)-uDilim.y); r = min(r,.5+.5*s/(boy*t/l+.02)); if(r<=.02) return 0.; t += clamp(abs(s),.09,1.4); } return r*r*(3.-2.*r); }
float haritaGolge(int i, vec3 p){ vec4 c = uIM[i]*vec4(p,1.); if(c.w<.05) return 1.; vec3 q = c.xyz/c.w; vec2 k = abs(q.xy-.5); if(q.z<0.||q.z>1.||max(k.x,k.y)>.495) return 1.; float d = c.w; q.z -= .00035/max(d*.25,.2);
  float a0 = fract(52.9829189*fract(dot(gl_FragCoord.xy,vec2(.06711056,.00583715))))*6.2832, s = 0., R = (1.4+uIR[i].w*7./max(d*.35,.6))*uDilim.z;
#ifdef HQ
  const int N = 10;
#else
  const int N = 5;
#endif
  for(int j=0;j<N;j++){ float a = a0+float(j)*2.4, m = sqrt((float(j)+.5)/float(N))*R; s += texture(tIsikG,vec4(q.xy+vec2(cos(a),sin(a))*m,float(i),q.z)); } return mix(1.,s/float(N),uGolgePay[i]*(1.-smoothstep(.415,.495,max(k.x,k.y)))); }
float zayif(int i, float l){ float k = l/uIK[i].w; k *= k; k = max(1.-k*k,0.); return k*k/(l*l+.45); }
float koni(int i, vec3 L){ float c = uIY[i].w; return c<-1.5 ? 1. : smoothstep(c,c+(1.-c)*.85,dot(-L,uIY[i].xyz)); }
vec3 sisRenk(vec3 p){ if(uUfuk.w>.5) return mix(uUfuk.rgb,uTepe.rgb,1.-exp(-max((p.y-uCam.y)/max(distance(uCam.xyz,p),1.)+.03,0.)*4.2)); return mix(uSisA.rgb,uSisU.rgb,smoothstep(uSu.x,uSu.w,p.y)); }
vec3 yayilan(vec3 p, vec3 n){ vec2 q = (p.xy+n.xy*.55)/uBol.xy; return textureLod(tYayi,q,0.).rgb*uDilim.w*(.62-.34*n.z)*exp(-max(abs(p.z-uDilim.x)-1.6,0.)*.16); }
vec3 ortam(vec3 n){ float u = n.y*.5+.5; vec3 c = mix(uOrtA.rgb*.30,uOrtU.rgb,u); float ar = max(-n.z*.72+.28,0.); return c+uOrtA.rgb*ar*ar*2.2; } // arkadaki parlak pus: kenarlar aydınlık, bize bakan yüz karanlık
vec3 dolayli(vec3 p,vec3 n){
  vec3 q = p+n*.62;
  vec3 k = textureLod(tOrtam,vec3(q.xy/uBol.xy,(q.z+36.)/42.),0.).rgb;
  return k*k*.46;
}
// yönlü ışığın eşya ve kişi gölgesi: dik izdüşüm, kenarda ızgara gölgesine karışır
float gunHarita(vec3 p){ if(uGun.w<-.5) return 1.; int i = int(uGun.w+.5); vec3 q = (uIM[i]*vec4(p,1.)).xyz; vec2 k = abs(q.xy-.5); float kn = max(k.x,k.y); if(kn>.495||q.z>1.||q.z<0.) return 1.; q.z -= .0012;
  float a0 = fract(52.9829189*fract(dot(gl_FragCoord.xy,vec2(.06711056,.00583715))))*6.2832, s = 0.; for(int j=0;j<5;j++){ float a = a0+float(j)*2.4; s += texture(tIsikG,vec4(q.xy+vec2(cos(a),sin(a))*sqrt((float(j)+.5)/5.)*1.7*uDilim.z,float(i),q.z)); } return mix(s/5.,1.,smoothstep(.40,.495,kn)); }
// yönlü ışığın ızgara gölgesi: dilim ön yüzün gerisinde kalır ki girintili kaya kendi üstüne leke düşürmesin
float gunIzgara(vec3 p, vec3 L){ float t = .10, r = 1.; for(int i=0;i<HQADIM;i++){ if(t>13.) break; vec3 q = p+L*t; float s = max(sdf2(q.xy),abs(q.z+.95)-.85); r = min(r,.5+.5*s/(.055*t+.02)); if(r<=.02) return 0.; t += clamp(abs(s),.09,1.4); } return r*r*(3.-2.*r); }
vec3 sahneIsik(vec3 wp, vec3 alb, vec3 n, vec3 ng, float rough, float metal, float ao, float gecir){
  vec3 v = normalize(uCam.xyz-wp); float nv = max(dot(n,v),.04), a = max(filtreliAlfa(n,rough),.03); vec3 f0 = mix(vec3(.04),alb,metal), dif = alb*(1.-metal), c = dif*(ortam(n)+yayilan(wp,n)+dolayli(wp,ng))*ao; int m = int(uBol.z+.5), h = int(uBol.w+.5);
  for(int i=0;i<ISIK_SINIR;i++){ if(i>=m) break; vec3 d = uIK[i].xyz-wp; float d2 = dot(d,d); if(d2<1e-8||d2>uIK[i].w*uIK[i].w) continue; float l = sqrt(d2); vec3 L = d/l; float g = zayif(i,l)*koni(i,L); if(g*max(uIR[i].r,max(uIR[i].g,uIR[i].b))<.002) continue; float nl = dot(n,L), sar = mix(max(nl,0.),max((nl+.5)/1.5,0.),gecir); if(sar<=0.&&gecir<=0.) continue;
    float s = izgaraGolge(wp+ng*.07,L,l,uIR[i].w+.05,HQADIM); if(s<=.01) continue; if(i<h) s *= haritaGolge(i,wp+ng*.03); vec3 H = L+v;
    H *= inversesqrt(max(dot(H,H),1e-8));
    vec3 F = fresnelSchlick(f0,dot(v,H));
    // Yakın, geniş bir kaynak daha yayvan yansır.
    float alpha = min(1., a + .5*uIR[i].w/l);
    float spec = min(ggx(max(dot(n,H),0.),max(nl,.02),nv,alpha),24.);
    c += uIR[i].rgb*g*s*((1.-F)*dif*sar*mix(ao,1.,.5)+F*spec*max(nl,0.));
  }
  if(uGunR.w>0.){ vec3 L = uGun.xyz; float nl = dot(n,L), sar = mix(max(nl,0.),max((nl+.5)/1.5,0.),gecir); if(sar>0.){ float s = gunHarita(wp+ng*.05); if(s>.01&&abs(wp.z-uDilim.x)<14.) s *= gunIzgara(wp+ng*.09,L);
    if(s>.01){ vec3 H = normalize(L+v), F = fresnelSchlick(f0,max(dot(v,H),0.)); c += uGunR.rgb*s*((1.-F)*dif*sar*mix(ao,1.,.4)+F*min(ggx(max(dot(n,H),0.),max(nl,.02),nv,max(a,.06)),16.)*max(nl,0.)); } } }
  vec3 r = reflect(-v,n); c += sisRenk(wp+r*9.)*envBRDF(f0,rough,nv)*ao*max(.35-r.z*.65,.05)*(.5+.5*metal); return c; }
vec3 sahneSis(vec3 c, vec3 wp){ float d = distance(uCam.xyz,wp), k = 1.-exp(-max(d-uSisU.w,0.)*uSisA.w); if(uUfuk.w>.5){ float x = max(d-uSisU.w,0.)*uSisA.w*.30; k = min(x/(1.+x),1.)*uTepe.w; } return mix(c,sisRenk(wp),k); }
