// köşe kaydırma: 1 yan kıvrım (balık) 2 dikey kıvrım (yunus) 3 kanat (vatoz, kaplumbağa, kuş) 4 çan (denizanası) 5 salınan bitki 6 kol (ahtapot)
uniform int uTur; uniform vec4 uKiv; uniform vec4 uCene; // uKiv: dalga sayısı, baş payı, gövde payı, kanat eşiği | uCene: menteşe y, z, en çok açı, çene mi
void kivir(inout vec3 l, inout vec3 n, vec4 e, float boy, vec3 dp){ float s = sin(e.x), a, b;
  if(uCene.w>.5){ float t = -uCene.z*e.z, c = cos(t), k = sin(t); vec2 q = l.yz-uCene.xy; l.yz = uCene.xy+vec2(c*q.x-k*q.y,k*q.x+c*q.y); n.yz = vec2(c*n.y-k*n.z,k*n.y+c*n.z); }
  if(uTur==1||uTur==2){ float z = l.z, t = (z+1.)*.5, A = e.y*(uKiv.y+uKiv.z*t*t*sqrt(max(t,0.))), dA = e.y*uKiv.z*1.25*t*sqrt(max(t,0.)), f = e.x-uKiv.x*t; a = A*sin(f)+e.w*t*t*.8; b = dA*sin(f)-A*uKiv.x*.5*cos(f)+e.w*t*.8; float c = inversesqrt(1.+b*b);
    if(uTur==1){ float x = l.x; l.x = a+x*c; l.z = z-x*b*c; n = vec3(n.x*c+n.z*b*c,n.y,n.z*c-n.x*b*c); } else { float y = l.y; l.y = a+y*c; l.z = z-y*b*c; n = vec3(n.x,n.y*c+n.z*b*c,n.z*c-n.y*b*c); } }
  else if(uTur==3){ float x = abs(l.x), g = max(x-uKiv.w,0.), sg = sign(l.x), f = e.x-g*uKiv.x; a = e.y*(sin(f)+uKiv.y)*(.35+.65*smoothstep(0.,.9,g)); float c = cos(a), k = sin(a); l.y += g*k; l.x = sg*(min(x,uKiv.w)+g*c); n = g>0. ? vec3(n.x*c-sg*n.y*k,n.y*c+sg*n.x*k,n.z) : n; l.y -= e.y*uKiv.z*sin(e.x); }
  else if(uTur==4){ float u = clamp((l.y+.2)*1.2,0.,1.), p = sin(e.x)*e.y; float g = 1.+p*(.55-.45*u); l.xz *= l.y>0. ? g : mix(1.,g,smoothstep(-.35,0.,l.y)); l.y += p*.12*u; float t = max(-l.y,0.); l.x += sin(e.x*.7-t*3.2)*t*.13; l.z += cos(e.x*.6-t*2.7+l.x*2.)*t*.13; }
  else if(uTur==5){ float t = l.y*boy; vec2 q = dp.xz; float f = e.x; a = e.y*t*t/(t+1.6); l.x += (sin(f-t*.55+q.x*.35)+.45*sin(f*1.7-t*1.1+l.x*3.))*a/boy; l.z += cos(f*.8-t*.6+l.z*3.)*a*.45/boy; l.y -= a*a*.10/boy; }
  else if(uTur==6){ float t = max(l.z+.05,0.); float k = atan(l.x,l.y); float f = e.x-t*4.2+k*2.; l.y += sin(f)*t*e.y*.30; l.x += cos(f*.9+k)*t*e.y*.24; float o = 1.+(sin(e.x)*.5-.1)*e.y*1.2*smoothstep(0.,.9,t); l.xy *= o; }
}
