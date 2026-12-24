in vec3 vP; in vec3 vN; in vec2 vUV; in float vD; flat in vec4 vLi; in vec2 vAO; layout(location=0) out vec4 o;
uniform sampler2D tA, tN;
void main(){
  vec4 a = texture(tA,vUV);
  if(a.a<.45) discard;
  vec3 t = texture(tN,vUV).xyz; vec3 n = normalize(vN); vec2 d = (t.xy*2.-1.)*.55; vec3 T = normalize(cross(n,vec3(.31,.2,.93))); vec3 N = normalize(n+T*d.x+cross(n,T)*d.y);
  vec3 v = normalize(uCam.xyz-vP); vec3 alb = a.rgb*(.72+.5*vAO.y); alb = mix(alb,alb*vec3(1.12,1.,.7),fract(vAO.y*7.)*.5); float ao = vAO.x*(.5+.5*t.z)*blobAO(vP,vec3(0.,1.,0.));
  float wet = uSunCol.w; float vis = vLi.a*dynShadow(vP);
  float nl = dot(N,uSun.xyz), dif = clamp(nl*.75+.25,0.,1.), tr = pow(clamp(dot(-v,uSun.xyz)*.5+.5,0.,1.),3.)*.9+clamp(-nl,0.,1.)*.45;
  vec3 sun = uSunCol.rgb*vis*mix(.45,1.,ao), am = vLi.rgb*uAmb.rgb*ao;
  vec3 c = alb*(am*(.75+.25*N.y)+sun*dif*.82+headlight(vP,N)) + alb*vec3(1.2,1.2,.45)*sun*tr*.8;
  float rough = mix(.5,.22,wet); vec3 h = normalize(v+uSun.xyz); float nh = max(dot(N,h),0.); c += sun*ggx(nh,max(nl,.05),max(dot(N,v),.1),rough*rough)*.04*max(nl,0.);
  c += envSpec(reflect(-v,N),rough)*uAmb.rgb*(.022+.12*pow(1.-max(dot(N,v),0.),5.))*ao*min(vLi.g,1.);
  o = vec4(fog(c,vD), vD);
}
