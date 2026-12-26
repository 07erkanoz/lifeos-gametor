in vec3 vP; in vec3 vN; in vec2 vUV; in float vD; flat in vec2 vB; layout(location=0) out vec4 o; uniform sampler2D tCop;
void main(){ vec4 y = texture(tCop,vUV); if(y.a<.45) discard; vec3 V = normalize(uCam.xyz-vP), g = normalize(cross(dFdx(vP),dFdy(vP))), n = normalize(vN); if(dot(g,V)<0.) g = -g; if(vB.x<.5){ if(dot(n,V)<0.) n = -n; n = normalize(n*.45+g); } else n = normalize(n+g*.25);
  float vis = golgeN(vP+vec3(0.,.02,0.),n), islak = uHava.y; vec3 a = y.rgb*(.70+.28*vB.y)*mix(1.,.55,islak); bool kt = vB.x>.5&&vB.x<1.5; vec3 c = shade(vP,a,n,kt ? .38 : vB.x>2.5 ? .22 : mix(.88,.45,islak),kt ? .35 : 0.,.86,gokAmbY(n,vP),vis);
  if(vB.x<.5) c += a*uSunCol.rgb*vis*.16*max(-dot(n,uSun.xyz),0.);   // ince kâğıt ışığı geçirir
  o = vec4(gokSis(c,vP),vD); }
