#ifdef AGAC
in vec2 vUV; flat in ivec2 vKt; uniform mediump sampler2DArray tAgac; void main(){ if(vKt.y==11&&texture(tAgac,vec3(vUV,float(vKt.x))).a<.28) discard; }
#else
void main(){}
#endif
