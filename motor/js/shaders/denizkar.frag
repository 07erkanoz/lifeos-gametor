#include "deniz.glsl"
in vec2 vQ; in vec4 vC; in vec3 vP; in float vD; flat in float vT; layout(location=0) out vec4 o; uniform sampler2D tW;
void main(){ float r = length(vQ); if(r>1.) discard; float a; vec3 c = vC.rgb; float su = step(vP.y,0.);
  if(vT<.5){ float n = texture(tW,vQ*.23+vC.a*.7+vP.xy*.05).z; a = smoothstep(1.,.25,r+(n-.5)*.9); vec3 is = mix(gokR(vec3(0.,1.,0.),7.)*.8+uSunCol.rgb*.45,uS0.rgb*2.+uSunCol.rgb*.25*isikSon(max(-vP.y,0.)),su); c *= is; }
  else if(vT<1.5){ float k = smoothstep(.62,.97,r)*smoothstep(1.,.94,r)*(.35+.65*smoothstep(-.6,.9,vQ.y)), g = smoothstep(.34,.0,length(vQ-vec2(-.35,.42))), al = smoothstep(.5,.1,length(vQ-vec2(.25,-.45)))*.25; vec3 is = (uS0.rgb*2.2+uSunCol.rgb*.4)*isikSon(max(-vP.y,0.)); a = clamp(k*.8+g*.9+al+.05,0.,1.); c *= is*(k+g*2.4+al*.8); o = vec4(denizSis(c*vC.a,vP,su)*step(.001,a)*min(a*3.,1.)*.9,a*vC.a*.7); return; }
  else if(vT<2.5){ vec2 q = abs(vQ); a = max(smoothstep(1.,0.,r)*.25,smoothstep(.10,.0,min(q.x,q.y))*smoothstep(1.,.1,r)); o = vec4(c*a*vC.a,0.); return; }
  else if(vT<3.5){ float n = texture(tW,vQ*.16+vP.xy*.04).z; a = smoothstep(1.,.1,r+(n-.5)*.8); }
  else a = smoothstep(1.,.2,r);
  o = vec4(mix(c,suRenk(vP.y,vec3(0.,0.,-1.)),su*.15)*a*vC.a,a*vC.a); }
