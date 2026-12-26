// sokak çöpü: aK yaprak ağı (0..1, 0..1); iY yer+boy, iQ dönüş, iE hücre, biçim (0 yaprak, 1 kutu, 2 bardak, 3 şişe) + kıvrım, tohum, en/boy
layout(location=0) in vec2 aK; layout(location=1) in vec4 iY; layout(location=2) in vec4 iQ; layout(location=3) in vec4 iE; uniform vec4 uYer[64]; uniform float uR, uCirpin;
out vec3 vP; out vec3 vN; out vec2 vUV; out float vD; flat out vec2 vB;
vec3 don(vec4 q, vec3 v){ return v+2.*cross(q.xyz,cross(q.xyz,v)+q.w*v); }
void main(){ float b = floor(iE.y), kv = fract(iE.y), s = iY.w, tz = iE.z*40.; vec2 k = aK; vec3 p, n; vec4 r = uYer[int(iE.x+.5)];
  if(b<.5){ vec2 q = k*2.-1.; float w = uCirpin*uCam.w; p = vec3((k.x-.5)*iE.w,0.,k.y-.5);
    p.y = kv*(.30*q.x*q.x*sin(tz)+.34*q.y*q.y*cos(tz*1.7)+.22*q.x*q.y*sin(tz*2.3)+.10*sin(q.x*4.+tz)*sin(q.y*3.7+tz*1.3)+uCirpin*.16*sin(w*7.+tz+q.x*2.4+q.y*1.7)); p.y = uCirpin>.5 ? p.y : max(p.y,0.)+.012*kv; n = vec3(0.,1.,0.); }
  else { float a = k.x*6.2831853, y = clamp((k.y-1./6.)*1.5,0.,1.), u = step(.01,k.y)*step(k.y,.99); float ez = 1.-kv*(.30*sin(a*2.+tz)+.22*sin(y*9.+tz*2.)*sin(a+tz)); float rr = iE.w*.5*(b>2.5 ? mix(1.,.36,smoothstep(.62,.86,y)) : b>1.5 ? mix(.74,1.,y) : 1.)*ez; p = vec3(y-.5,sin(a)*rr*u,cos(a)*rr*u); n = u>.5 ? vec3(0.,sin(a),cos(a)) : vec3(y*2.-1.,0.,0.); k = vec2(k.x,1.-y); }
  float uz = distance(iY.xz,uCam.xz), l = uR*clamp(s*5.,.22,1.); s *= smoothstep(l,l*.8,uz); vP = iY.xyz+don(iQ,p)*s; vN = don(iQ,n); vUV = vec2(mix(r.x,r.z,k.x),1.-mix(r.y,r.w,k.y)); vB = vec2(b,iE.z); gl_Position = uVP*vec4(vP,1.); vD = gl_Position.w; gl_Position.z -= .0004*gl_Position.w*step(uCirpin,.5); }
