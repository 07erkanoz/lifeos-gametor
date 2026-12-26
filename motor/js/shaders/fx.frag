in vec2 vQ; in vec4 vC; in float vD; flat in int vK; layout(location=0) out vec4 o;
void main(){ float r = length(vQ), a;
  if(vK==0) a = smoothstep(1.,.15,r); else if(vK==1) a = (1.-abs(vQ.x))*(1.-vQ.y*vQ.y); else if(vK==2) a = smoothstep(1.,.2,r);
  else if(vK==3){ float an = atan(vQ.y,vQ.x); float d = smoothstep(.05,.0,abs(r-.90))*step(.35,fract(an*12./6.2831853+uCam.w*.12)); float pu = fract(uCam.w*.45); d += smoothstep(.10,.0,abs(r-pu*.88))*(1.-pu)*.6; d += smoothstep(1.,.2,r)*.08; a = d*step(r,1.); }
  else if(vK==6){ float y = vQ.y*.5+.5; a = smoothstep(1.,.15,length(vec2(vQ.x*1.1,vQ.y+.55)))*.75+smoothstep(.16,0.,abs(vQ.x))*(1.-y)*.6; }
  else if(vK==5){ float y = vQ.y+abs(vQ.x)*.75; a = smoothstep(.0,.08,y+.12)*smoothstep(.42,.34,y)*smoothstep(.86,.78,abs(vQ.x)); }
  else { vec2 q = vQ; float w = .62*(q.y+.75)/1.35; float tri = min(w-abs(q.x), .6-q.y); a = smoothstep(.0,.06,tri); }
  o = vec4(vC.rgb*a*vC.a, vK==2||vK==3 ? a*vC.a*.35 : a*vC.a); }
