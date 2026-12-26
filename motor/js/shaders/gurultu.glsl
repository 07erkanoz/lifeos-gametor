float hash1(float n){ return fract(sin(n*127.1+3.7)*43758.5453); }
vec3 hash3(float n){ return fract(sin(vec3(n,n+1.7,n+3.1)*vec3(127.1,311.7,74.7))*43758.5453); }
float gur(vec2 p){ return texture(tGur,p*.25).r; }

// yaprak kesimi: yakında keskin kenar; uzakta doku küçüldükçe eşik dünyaya sabit bir gürültüyle dağılır, yapraklar lekeye dönüşmez
float kesim(vec2 px, vec3 p, float uz){ float l = .5*log2(max(max(dot(dFdx(px),dFdx(px)),dot(dFdy(px),dFdy(px))),1e-6)), s = exp2(floor(-log2(max(uz*.0016,.0005)))); vec3 q = floor(p*s); float h = fract(sin(dot(q,vec3(12.9898,78.233,37.719)))*43758.5453); return mix(.4,.10+.62*h,clamp(l,0.,1.)); }
// ağaç yaprağı: gürültü dokuya bağlıdır, rüzgârda yaprakla birlikte gider (dünyaya bağlı olsa her karede parıldar)
float yaprakGur(vec2 px, float k){ float l = max(0.,.5*log2(max(max(dot(dFdx(px),dFdx(px)),dot(dFdy(px),dFdy(px))),1e-6))); vec2 q = floor(px/exp2(ceil(l)+1.)); return fract(sin(dot(vec3(q,k),vec3(12.9898,78.233,37.719)))*43758.5453); }
float kesimY(vec2 px, float h){ float l = .5*log2(max(max(dot(dFdx(px),dFdx(px)),dot(dFdy(px),dFdy(px))),1e-6)); return mix(.4,.16+.42*h,clamp(l,0.,1.)); }
// türevleri dışarıdan alan biçimleri (dallanma içinde kullanılır)
float yaprakGurG(vec2 px, vec2 a, vec2 b, float k){ float l = max(0.,.5*log2(max(max(dot(a,a),dot(b,b)),1e-6))); vec2 q = floor(px/exp2(ceil(l)+1.)); return fract(sin(dot(vec3(q,k),vec3(12.9898,78.233,37.719)))*43758.5453); }
float kesimYG(vec2 a, vec2 b, float h){ float l = .5*log2(max(max(dot(a,a),dot(b,b)),1e-6)); return mix(.4,.16+.42*h,clamp(l,0.,1.)); }
