#version 430
in vec2 uv;
out vec4 fragColor;
uniform sampler2D surface;
uniform sampler2D normal;
uniform sampler2D zbuf;
uniform sampler2D aoMap;
uniform mat3 vrot;
uniform vec2 ft;
uniform float nearZ;
uniform float farZ;
uniform vec3 skyLight;
uniform vec3 skyHigh;
uniform vec3 sun;
uniform int passIdx;
uniform float grade;
uniform float ambientStrength;
uniform int hasAO;
float depth(vec2 p){return nearZ*farZ/(farZ-texture(zbuf,p).r*(farZ-nearZ));}
vec3 xyz(vec2 p,float d){return vec3((p*2.-1.)*ft,-1.)*d;}
float ao(vec3 p,vec3 n,float d) {
 float radius=min(.78,.175+.052*d);
 vec2 shift=radius/(2.*d*ft);
 float z=0.;
 vec2 dir=vec2(.78,.62578);
 mat2 spin=mat2(-.73737,-.67549,.67549,-.73737);
 float toggle=mod(floor(gl_FragCoord.x)+2.*floor(gl_FragCoord.y),4.);
 if(toggle>1.5)dir=-dir;
 if(mod(toggle,2.)>.9)dir=vec2(-dir.y,dir.x);
 const int count=22;
 for(int i=0;i<count;i++){
  dir=spin*dir;
  float k=(float(i)+1.2)/float(count+1);
  vec2 off=shift*(.025+k*k)*dir;
  float qd=depth(uv+off);
  vec3 v=xyz(uv+off,qd)-p;
  float L=max(.00001,length(v));
  float a=max(0.,dot(n,v)/L-.105-.001/L);
  z+=a*max(0.,1.-L/radius);
 }
 return max(.54,1.-z*ambientStrength/float(count));
}
vec3 sky(){
 vec3 dir=normalize(transpose(vrot)*xyz(uv,1.));
 float lit=clamp(dir.y,0.,1.);
 vec3 shade=mix(skyLight,skyHigh,smoothstep(-.075,.64,lit));
 float nearSun=max(dot(sun,dir),0.);
 shade+=vec3(1,.93,.8)*pow(nearSun,47.)*.18;
 return shade;
}
void main(){
 float d=depth(uv);
 if(passIdx==0) {
  vec4 g=texture(normal,uv);
  vec3 n=vrot*(2.*g.rgb-1.);
  float f=(d>85.||g.a<.03)?1.:ao(xyz(uv,d),n,d);
  fragColor=vec4(mix(1.,f,g.a),d,0.,1.);
  return;
 }
 vec3 color=texture(surface,uv).rgb;
 if(d>farZ-2.) color=sky();
 else if(hasAO==1){
  float z=0.; float w=0.;
  vec2 px=1./vec2(textureSize(aoMap,0));
  for(int x=-1;x<=1;x++){
   for(int y=-1;y<=1;y++){
    vec2 l=texture(aoMap,uv+vec2(x,y)*px*.89).rg;
    float wt=exp(-abs(l.y-d)*13.)*(x==0&&y==0?2.:1.);
    z+=l.x*wt;w+=wt;
   }
  }
  color*=mix(1.,z/max(w,.00001),smoothstep(.0,.6,w));
 }
 float luma=dot(color,vec3(.299,.587,.114));
 color=mix(vec3(luma),color,1.045);
 color=(color-.44)*grade+.44;
 vec3 hi=max(color-.92,vec3(0));
 color=min(color,vec3(.92))+(.08-.08*exp(-hi/.095));
 color*=1.-.034*dot(uv-.5,uv-.5)*2.;
 fragColor=vec4(max(vec3(0),color),1.);
}
