// parçacık (0), yağmur (1), polen (2), teslim halkası (3), ok (4), yoldaki yön oku (5)
uniform int uKind; uniform vec4 uA, uB; uniform float uGain; layout(location=0) in vec4 iP; layout(location=1) in vec4 iC; layout(location=2) in vec4 iS; out vec2 vQ; out vec4 vC; out float vD; flat out int vK;
uniform sampler2D tLamba; uniform vec4 uLh; // lamba haritası: 1/dünya boyu, gece ışığı, piksel boyu
float h1(float n){ return fract(sin(n*127.1)*43758.5453); }
void main(){ vec2 q = vec2(gl_VertexID&1,(gl_VertexID>>1)&1)*2.-1.; vQ = q; vK = uKind; vec3 R = vec3(uVP[0][0],uVP[1][0],uVP[2][0]); R = normalize(R); vec3 F = normalize(vec3(uVP[0][3],uVP[1][3],uVP[2][3])), U = cross(R,F); vec3 p; float id = float(gl_InstanceID);
  if(uKind==0 && iS.y>0.){ p = iP.xyz + R*q.x*iP.w + U*q.y*iS.y; vC=iC; vK=1; }
  else if(uKind==0){ float c = cos(iS.x), s = sin(iS.x); q = mat2(c,s,-s,c)*q; p = iP.xyz+(R*q.x+U*q.y)*iP.w; vC = iC; }
  else if(uKind==1){ // yağmur: pozlama süresince alınan yol kadar uzun, piksel inceliğinde; lamba altında parlar
    vec3 kutu = vec3(22.,11.,22.), r = vec3(h1(id),h1(id+.37),h1(id+.71))*kutu; r.y -= uCam.w*(8.5+2.5*h1(id+.2)); r.x += uCam.w*1.2; vec3 c = uCam.xyz+F*8.; p = c+mod(r-c,kutu)-kutu*vec3(.5,.45,.5); float uz = distance(p,uCam.xyz); vec3 hz = vec3(1.2,-9.5,0.)-uB.xyz*.55; float hl = length(hz); vec3 dn = hz/hl, ya = normalize(cross(dn,p-uCam.xyz)); float en = max(.0011,uLh.z*uz*.62), so = .0011/en; p += ya*q.x*en+dn*q.y*hl*.0125;
    vec3 isk = vec3(.030,.036,.045)+uSunCol.rgb*.05; if(uLh.y>.01){ vec3 l = textureLod(tLamba,p.xz*uLh.x+.5,2.).rgb; isk += l*l*vec3(1.,.9,.78)*uLh.y*.55; } else isk = vec3(.75,.85,.95)*.5; vC = vec4(isk*uGain*.9,uA.x*clamp(so*1.5,.10,.55)*smoothstep(.9,2.6,uz)*smoothstep(12.,7.,uz)); }
  else if(uKind==6){ // yere çarpan damla: kısa ömürlü küçük taç
    float z = uCam.w*3.4+h1(id)*9., ph = fract(z), n = floor(z)*.37+id; vec2 r = vec2(h1(n),h1(n+.53))*26.; vec3 c = uCam.xyz+vec3(F.x,0.,F.z)*13.; vec2 g = c.xz+mod(r-c.xz,26.)-13.; float s = .010+.032*sqrt(ph); p = vec3(g.x,uA.y+.015+s*.55,g.y)+R*q.x*s*1.5+vec3(0.,1.,0.)*q.y*s*.75; vec3 l = textureLod(tLamba,g*uLh.x+.5,1.).rgb; vC = vec4((vec3(.05)+l*l*vec3(1.,.9,.78)*uLh.y*.8)*uGain,uA.x*(1.-ph)*.5); }
  else if(uKind==2){ vec3 r = vec3(h1(id),h1(id+.37),h1(id+.71))*vec3(24.,9.,24.)+vec3(sin(uCam.w*.31+id),sin(uCam.w*.43+id*2.)*.6,cos(uCam.w*.27+id))*1.1; vec3 c = uCam.xyz+F*9.; p = c+mod(r-c,vec3(24.,9.,24.))-vec3(12.,4.,12.); p += (R*q.x+U*q.y)*(.012+.022*h1(id+.9)); vC = vec4(uSunCol.rgb*.28,.55*uA.x*(.5+.5*sin(uCam.w*1.7+id*5.))); }
  else if(uKind==3){ p = uA.xyz+vec3(q.x,0.,q.y)*uA.w; vC = uB; }
  else if(uKind==5){ vec3 d = uB.xyz, s = normalize(vec3(-d.z,0.,d.x)); p = uA.xyz+(s*q.x+d*q.y*1.5)*uA.w; vC = vec4(vec3(1.,.86,.5)*uGain,uB.w); }
  else { float b = sin(uCam.w*2.6)*.22; p = uA.xyz+vec3(0.,uA.w+b,0.)+(R*q.x+vec3(0.,1.,0.)*q.y)*.55; vC = uB; }
  gl_Position = uVP*vec4(p,1.); vD = gl_Position.w; if(uKind==3||uKind==4) vC.rgb *= uGain*.8; }
