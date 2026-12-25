mat3x4 boneM(uint j){ int x = int(j)*3; return mat3x4(texelFetch(tBone,ivec2(x,uRow),0),texelFetch(tBone,ivec2(x+1,uRow),0),texelFetch(tBone,ivec2(x+2,uRow),0)); }
mat3x4 skinMat(){ return boneM(aJ.x)*aW.x+boneM(aJ.y)*aW.y+boneM(aJ.z)*aW.z+boneM(aJ.w)*aW.w; }
