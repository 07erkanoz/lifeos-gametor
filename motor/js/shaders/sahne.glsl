// kapalı mekân ışığı: en çok 40 canlı ışık, ızgara uzaklık alanından yumuşak gölge, ilk dördüne gölge haritası, köşelerden yayılan ışık
precision highp sampler2DArrayShadow; uniform sampler2DArrayShadow tIsikG; uniform highp sampler3D tOrtam; uniform highp sampler2D tSdf, tYayi;
const int ISIK_SINIR = 40;
layout(std140) uniform Sahne { mat4 uIM[4]; vec4 uIK[ISIK_SINIR]; vec4 uIR[ISIK_SINIR]; vec4 uIY[ISIK_SINIR]; vec4 uBol; vec4 uDilim; vec4 uSisA, uSisU, uOrtU, uOrtA; vec4 uSu, uGolgePay; };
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
vec3 sisRenk(vec3 p){ return mix(uSisA.rgb,uSisU.rgb,smoothstep(uSu.x,uSu.w,p.y)); }
vec3 yayilan(vec3 p, vec3 n){ vec2 q = (p.xy+n.xy*.55)/uBol.xy; return textureLod(tYayi,q,0.).rgb*uDilim.w*(.62-.34*n.z)*exp(-max(abs(p.z-uDilim.x)-1.6,0.)*.16); }
vec3 ortam(vec3 n){ float u = n.y*.5+.5; vec3 c = mix(uOrtA.rgb*.30,uOrtU.rgb,u); float ar = max(-n.z*.72+.28,0.); return c+uOrtA.rgb*ar*ar*2.2; } // arkadaki parlak pus: kenarlar aydınlık, bize bakan yüz karanlık
vec3 dolayli(vec3 p,vec3 n){
  vec3 q = p+n*.62;
  vec3 k = textureLod(tOrtam,vec3(q.xy/uBol.xy,(q.z+36.)/42.),0.).rgb;
  return k*k*.46;
}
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
  vec3 r = reflect(-v,n); c += sisRenk(wp+r*9.)*envBRDF(f0,rough,nv)*ao*max(.35-r.z*.65,.05)*(.5+.5*metal); return c; }
vec3 sahneSis(vec3 c, vec3 wp){ float d = distance(uCam.xyz,wp), k = 1.-exp(-max(d-uSisU.w,0.)*uSisA.w); return mix(c,sisRenk(wp),k); }
