// tek saçılmalı gökyüzü (Rayleigh + Mie + ozon); çoklu saçılma katsayıyla eklenir. Aynı hesabın JS eşi: gok.js
const float YR = 6371e3, AR = 6431e3; const vec3 BR = vec3(5.8e-6,13.5e-6,33.1e-6), OZ = vec3(.65e-6,1.88e-6,.085e-6);
float kure(vec3 p, vec3 d, float r){ float b = dot(p,d), c = dot(p,p)-r*r, h = b*b-c; return h<0. ? -1. : -b+sqrt(h); }
vec3 gokRenk(vec3 r, vec3 s, float pus){
  r.y = max(r.y,-.02); r = normalize(r); vec3 p = vec3(0.,YR+200.,0.); float L = kure(p,r,AR), ds = L/14., odR = 0., odM = 0.; vec3 tR = vec3(0.), tM = vec3(0.); float mu = dot(r,s), bm = 8e-6*pus;
  for(int i=0;i<14;i++){ float t = (float(i)+.5)*ds; vec3 q = p+r*t; float h = length(q)-YR, hr = exp(-h/8000.)*ds, hm = exp(-h/1200.)*ds; vec3 e = (BR+OZ*3.4)*hr+vec3(bm*1.1)*hm, oR = (BR+OZ*3.4)*odR+vec3(bm*1.1)*odM; odR += hr; odM += hm; float gl = kure(q,s,AR), lR = 0., lM = 0.; bool gol = false; for(int j=0;j<5;j++){ vec3 w = q+s*gl*(float(j)+.5)/5.; float lh = length(w)-YR; if(lh<-800.){ gol = true; break; } lh = max(lh,0.); lR += exp(-lh/8000.); lM += exp(-lh/1200.); } if(gol) continue; lR *= gl/5.; lM *= gl/5.; vec3 at = exp(-oR-(BR+OZ*3.4)*lR-vec3(bm*1.1)*lM)*(1.-exp(-e))/max(e,1e-6);   /* adımın kendi sönümü adım içinde tümlenir: yoksa ufuk sarı çıkar */ tR += at*hr; tM += at*hm; }
  float pr = .0596831*(1.+mu*mu), g = .76, pm = .1193662*((1.-g*g)*(1.+mu*mu))/((2.+g*g)*pow(1.+g*g-2.*g*mu,1.5)); return 20.*(tR*BR*(pr+.045)+tM*bm*(pm+.02));
}
