#include "deniz.glsl"
in vec3 vP; in vec3 vN; in vec4 vW; in float vD; layout(location=0) out vec4 o; uniform sampler2DArray tGA, tGN; // 0 kum 1 kaya 2 çakıl 3 mercan döküntüsü
void kat(vec2 uv, float i, out vec4 a, out vec4 n){ a = texture(tGA,vec3(uv,i)); n = texture(tGN,vec3(uv,i)); }
void main(){ vec3 g = normalize(vN), gg = abs(normalize(cross(dFdx(vP),dFdy(vP)))); vec2 uv = (gg.y<.45&&vP.z>uDz.x-.6 ? vP.xy : vec2(vP.x,-vP.z))*.25; vec4 w = vW; w /= max(dot(w,vec4(1.)),.01); vec4 A[4], R[4]; float gr = texture(tKos,vP.xz*.013).b; // büyük leke
  vec4 b; kat(uv*.9,0.,A[0],R[0]); b = texture(tGA,vec3(uv.yx*.31+.4,0.)); A[0].rgb *= mix(vec3(1.),b.rgb/max(dot(b.rgb,vec3(.33)),.03),.5)*(.72+.62*gr); A[0].rgb = mix(A[0].rgb,vec3(dot(A[0].rgb,vec3(.33)))*vec3(1.12,1.02,.84),.45)*1.35;
  vec3 k = abs(g); k = pow(k,vec3(3.)); k /= k.x+k.y+k.z; vec4 y0 = texture(tGA,vec3(uv,1.)), y1 = texture(tGA,vec3(vP.xy*.25,1.)), y2 = texture(tGA,vec3(vP.zy*.25,1.)); A[1] = y0*k.y+y1*k.z+y2*k.x; vec4 m0 = texture(tGN,vec3(uv,1.)), m1 = texture(tGN,vec3(vP.xy*.25,1.)), m2 = texture(tGN,vec3(vP.zy*.25,1.)); R[1] = m0*k.y+m1*k.z+m2*k.x;
  kat(uv*1.1,2.,A[2],R[2]); kat(uv*.8,3.,A[3],R[3]); float kum = smoothstep(-3.,-14.,vP.y); A[1].rgb = mix(A[1].rgb,A[1].rgb*vec3(.72,.70,.62),kum); // sudaki kayada alg
  vec4 h; for(int i=0;i<4;i++) h[i] = w[i]*(.3+A[i].a)+w[i]*.2; float mx = max(max(h.x,h.y),max(h.z,h.w)); h = max(h-mx+.14,0.); h /= dot(h,vec4(1.)); vec4 a = vec4(0.), r = vec4(0.); for(int i=0;i<4;i++){ a += A[i]*h[i]; r += R[i]*h[i]; }
  vec2 d = r.xy*2.-1.; float rp = h.x*smoothstep(.75,.95,g.y); if(rp>.01&&vP.y<-.5){ vec2 q = vP.xz; float f = q.x*3.4+sin(q.y*.9+gr*9.)*1.1+sin(q.y*.23)*2.; d.x += cos(f)*.20*rp*(.4+.9*gr); a.rgb *= 1.+sin(f)*.06*rp; }
  vec3 T = normalize(vec3(g.y,-g.x,0.)), B = cross(g,T), N = normalize(T*d.x+B*d.y*sign(-B.z)+g*max(1.-dot(d,d)*.6,.3)); float su, ao = r.w*.7+.3; vec4 dw = dalga(vP.xz); float isl = smoothstep(.75,.05,vP.y-dw.x)*step(dw.x,vP.y); float rough = r.z; a.rgb *= 1.-.42*isl; rough = mix(rough,.24,isl*.85);
  float kes = smoothstep(uDz.x-1.4,uDz.x,vP.z); ao *= 1.-.75*kes*smoothstep(.0,3.,tabanY(vec2(vP.x,uDz.x-3.))-vP.y);
  vec3 c = denizIsik(vP,a.rgb,N,g,rough,0.,ao,0.,golgeAl(vP,g),su); o = vec4(denizSis(c,vP,su),vD); }
