in vec2 vK; in float vD; layout(location=0) out vec4 o; void main(){ float e = 1.-smoothstep(.55,1.,abs(vK.x)); o = vec4(vec3(0.),e*vK.y*.62*exp(-vD*.012)); }
