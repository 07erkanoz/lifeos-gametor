layout(location=0) in vec3 aPos; layout(location=1) in vec2 aCol; layout(location=2) in vec4 aNrm; layout(location=3) in vec2 aUV;
#ifdef INST
layout(location=4) in vec3 iPos; layout(location=5) in float iYaw; layout(location=6) in vec2 iTilt; layout(location=7) in vec2 iSR; layout(location=8) in vec4 iLi;
#else
uniform mat4 uModel;
#endif
uniform float uExt;
mat3 instRot(float yaw, vec2 t){ vec3 up = normalize(vec3(t.x,1.,t.y)); float c=cos(yaw), s=sin(yaw); vec3 x = vec3(c,0.,-s); x = normalize(x-up*dot(x,up)); vec3 z = cross(x,up); return mat3(x,up,z); }
