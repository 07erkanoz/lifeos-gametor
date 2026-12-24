uniform vec2 uFar; // odağın arkası için: net kalan ek mesafe (m), bulanıklık çarpanı
uniform vec4 uDof; // odak, net bant, güç(px), azami px
float coc(float d){ float x = d-uDof.x; x = x>0. ? max(x-uDof.y-uFar.x,0.)*uFar.y : min(x+uDof.y,0.); return clamp(x/max(d,.5)*uDof.z,-uDof.w,uDof.w); }
