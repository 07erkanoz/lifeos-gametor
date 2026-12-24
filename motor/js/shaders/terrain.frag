in vec3 vP; in vec3 vN; in float vD; in float vM; layout(location=0) out vec4 o;
uniform sampler2DArray tGA, tGN; uniform sampler2D tSplat;
void main(){
  vec2 uv = vec2(vP.x,-vP.z)*.25, mu = mapUV(vP.xz); vec4 w = texture(tSplat, mu);
  vec4 a[4]; vec4 k; vec2 gx=dFdx(uv), gy=dFdy(uv);
  for(int i=0;i<4;i++){ a[i] = w[i]>.02 ? textureGrad(tGA,vec3(uv,float(i)),gx,gy) : vec4(0.); k[i]=w[i]*(.35+a[i].a)*step(.02,w[i]); }
  float m = max(max(k.x,k.y),max(k.z,k.w)); k = max(k-m+.16,0.); k /= dot(k,vec4(1.));
  vec4 al = vec4(0.), nr = vec4(0.);
  for(int i=0;i<4;i++) if(k[i]>.01){ al += a[i]*k[i]; nr += textureGrad(tGN,vec3(uv,float(i)),gx,gy)*k[i]; }
  nr /= max(dot(k,step(vec4(.01),k)),.01);
  if(k.x>.2){ vec3 b = texture(tGA,vec3(uv.yx*.29+.37,0.)).rgb; al.rgb = mix(al.rgb, al.rgb*(.45+1.9*b/ (.12+max(b.g,.05))*.42), k.x*.55); }
  al.rgb *= .62+.76*vM;
  vec2 d = nr.xy*2.-1.; vec3 n = normalize(vN); vec3 T = normalize(vec3(n.y,-n.x,0.)), Bt = cross(n,T); // T=+x, B=-z
  vec3 N = normalize(T*d.x + Bt*d.y*sign(-Bt.z)*1. + n*max(1.-dot(d,d)*.6,.25)*1.15);
  float rough = nr.z, wet = uSunCol.w;
  vec4 lm = lmDecode(texture(tLMT, mu)); float ao = nr.w*.75+.25;
  float shore = 0.; float pud = wet*smoothstep(.62,.35,al.a+.25*vM)*w.y*.6; float wt = max(wet*.75,shore);
  al.rgb *= mix(1.,.52,wt); rough = mix(rough,.38,wt*.8); rough = mix(rough,.16,pud); N = normalize(mix(N,vec3(0.,1.,0.),pud*.92));
  float ds = dynShadow(vP+n*.03);
  vec3 c = shade(vP, al.rgb, N, rough, 0., ao*heroAO(vP,n)*blobAO(vP,n), lm.rgb, lm.a*ds);
  o = vec4(fog(c,vD), vD);
}
