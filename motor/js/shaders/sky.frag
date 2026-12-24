in vec3 vR; layout(location=0) out vec4 o; uniform sampler2D tEnv;
void main(){ vec3 r = normalize(vR); vec2 uv = vec2(.5+atan(r.z,r.x)/6.2831853,.5+asin(clamp(r.y,-1.,1.))/3.1415927); vec3 c = textureLod(tEnv,uv,textureSize(tEnv,0).x>2048 ? 0. : 1.).rgb; c = c*c*12.*uAmb.rgb; c = mix(c,uFog.rgb,clamp(uFog.w*28.,0.,.85)); o = vec4(min(c,vec3(9.)),200.); }
