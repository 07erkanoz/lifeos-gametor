precision highp float; in vec2 vUV; out vec4 o; uniform float uK; // döşenen 3B gürültü: r perlin-hücre karışımı (kabarık gövde), gba artan sıklıkta hücre (kenar oyukları)
vec3 h3(vec3 p){ p = fract(p*vec3(.1031,.1030,.0973)+.1); p += dot(p,p.yxz+33.33); return fract((p.xxy+p.yxx)*p.zyx); }
float hucre(vec3 p, float f){ p *= f; vec3 i = floor(p), q = fract(p); float d = 1.; for(int x=-1;x<=1;x++) for(int y=-1;y<=1;y++) for(int z=-1;z<=1;z++){ vec3 g = vec3(x,y,z), e = g+h3(mod(i+g,f)+f*7.)-q; d = min(d,dot(e,e)); } return 1.-sqrt(d); }
float g(vec3 i, vec3 q, vec3 c, float f){ return dot(h3(mod(i+c,f)+f*3.)*2.-1.,q-c); }
float perlin(vec3 p, float f){ p *= f; vec3 i = floor(p), q = fract(p), u = q*q*q*(q*(q*6.-15.)+10.); return mix(mix(mix(g(i,q,vec3(0,0,0),f),g(i,q,vec3(1,0,0),f),u.x),mix(g(i,q,vec3(0,1,0),f),g(i,q,vec3(1,1,0),f),u.x),u.y),mix(mix(g(i,q,vec3(0,0,1),f),g(i,q,vec3(1,0,1),f),u.x),mix(g(i,q,vec3(0,1,1),f),g(i,q,vec3(1,1,1),f),u.x),u.y),u.z); }
void main(){ vec3 p = vec3(vUV,uK); float n = 0., a = .5, f = 4.; for(int i=0;i<4;i++){ n += perlin(p,f)*a; a *= .55; f *= 2.; } n = clamp(n*.95+.5,0.,1.);
  vec4 w = vec4(hucre(p,4.),hucre(p,8.),hucre(p,16.),hucre(p,30.)); float b = w.x*.625+w.y*.25+w.z*.125; o = vec4(clamp((n-(1.-b))/max(b,.01)*.5+.5*b,0.,1.),w.y*.625+w.z*.25+w.w*.125,w.z*.7+w.w*.3,w.w); }
