precision highp float; in vec2 vUV; out vec4 o; uniform sampler2D tC; uniform vec4 uP; // temas gölgesi: derinlikten, yarı çözünürlük. uP: tan(fov/2)*en, tan(fov/2), 1/en, 1/boy
float D(vec2 u){ return textureLod(tC,u,0.).a; } vec3 P(vec2 u){ return vec3((u*2.-1.)*uP.xy,1.)*D(u); }
void main(){ float d = D(vUV); if(d>70.){ o = vec4(1.); return; } vec3 p = P(vUV); vec2 e = uP.zw; vec3 r = P(vUV+vec2(e.x,0.))-p, l = p-P(vUV-vec2(e.x,0.)), t = P(vUV+vec2(0.,e.y))-p, b = p-P(vUV-vec2(0.,e.y)); vec3 n = normalize(cross(abs(r.z)<abs(l.z)?r:l,abs(t.z)<abs(b.z)?t:b)); if(n.z>0.) n = -n;
  float R = .75, a0 = fract(52.9829189*fract(dot(gl_FragCoord.xy,vec2(.06711056,.00583715))))*6.2832, s = 0.; vec2 k = min(vec2(R/d)/uP.xy*.5,vec2(.12)); const int N = 9;
  for(int i=0;i<N;i++){ float f = (float(i)+.5)/float(N), a = a0+f*6.2832*2.4; vec3 v = P(vUV+vec2(cos(a),sin(a))*k*f)-p; float q = dot(v,v), h = max(dot(v,n)-.012-d*.0022,0.); s += h/(sqrt(q)+.05)*max(0.,1.-q/(R*R)); }
  float ao = clamp(1.-s*2.3/float(N),0.,1.); o = vec4(mix(ao,1.,smoothstep(40.,70.,d)),0.,0.,1.); }
