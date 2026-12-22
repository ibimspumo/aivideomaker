#version 430
in vec3 pt;
in vec3 nr;
in vec2 uv0;
in vec4 m0;
in vec4 m1;
in vec4 m2;
in vec4 base;
in vec4 attr;
uniform mat4 vp;
uniform bool isbox;
out vec3 wp;
out vec3 N;
out vec3 local;
out vec2 uv;
flat out vec4 paint;
flat out vec4 data;
void main(){
 mat3 tr = transpose(mat3(m0.xyz,m1.xyz,m2.xyz));
 vec3 diag = vec3(length(tr[0]),length(tr[1]),length(tr[2]));
 vec3 pos=pt;
 if(isbox && attr.x>0.) pos+=(nr-sign(pt))*attr.x/diag;
 wp=tr*pos+vec3(m0.w,m1.w,m2.w);
 N=normalize(tr*(nr/(diag*diag)));
 local=pos*diag;
 uv=uv0;
 paint=base;
 data=attr;
 gl_Position=vp*vec4(wp,1);
}
