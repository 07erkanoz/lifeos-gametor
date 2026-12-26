layout(location=0) in vec3 aP; layout(location=1) in vec2 aK; out vec2 vK; out float vD; void main(){ vK = aK; gl_Position = uVP*vec4(aP,1.); vD = gl_Position.w; }
