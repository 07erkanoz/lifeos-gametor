in vec2 vQ; in vec4 vC; in float vD; flat in float vT; layout(location=0) out vec4 o;
void main(){ float r = length(vQ), a = vT>2.5 ? smoothstep(1.,.85,abs(vQ.x)*1.6+vQ.y*vQ.y) : smoothstep(1.,vT<.5?.25:.0,r); a *= vC.a; o = vec4(vC.rgb*a,a); }
