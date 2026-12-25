out vec3 vR; uniform mat4 uIVP; void main(){ vec2 p = vec2((gl_VertexID<<1)&2,gl_VertexID&2)*2.-1.; gl_Position = vec4(p,.99999,1.); 
#ifdef KUP
  vR = mat3(uIVP)*vec3(p,1.); }
#else
  vec4 a = uIVP*vec4(p,1.,1.), b = uIVP*vec4(p,-1.,1.); vR = a.xyz/a.w-b.xyz/b.w; }
#endif
