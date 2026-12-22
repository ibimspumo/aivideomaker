#version 430
in vec3 wp;
in vec3 N;
in vec3 local;
in vec2 uv;
flat in vec4 paint;
flat in vec4 data;
uniform vec3 cam;
uniform vec3 sun;
uniform vec3 ambient;
uniform vec3 directColor;
uniform vec3 fog;
uniform float atmosphere;
uniform float shadowPix;
uniform mat4 lightVP;
uniform sampler2DShadow shade;
uniform sampler2D grain;
uniform sampler2DArray tile;
uniform sampler2D screen;
uniform sampler2D brandTex;
uniform vec4 lamps[20];
uniform int lampcount;
uniform bool indoors;
uniform bool afterDark;
uniform float videoFlux;
layout(location=0) out vec4 col;
layout(location=1) out vec4 geo;
const vec2 disk[12]=vec2[](vec2(-.327,-.966),vec2(.31,-.67),vec2(-.789,-.5),vec2(.923,-.151),vec2(.33,.86),vec2(-.23,.69),vec2(.63,.347),vec2(-.79,.477),vec2(-.633,-.03),vec2(-.116,-.323),vec2(.201,.263),vec2(.471,-.17));
float sunlight(vec3 p,vec3 n) {
 float facing=max(0.,dot(n,sun));
 vec3 q = (lightVP * vec4(p+n*shadowPix*(1.3+1.6*(1.-facing)),1)).xyz*.5+.5;
 if(any(greaterThan(abs(q.xy-.5),vec2(.497)))) return 1.;
 float r=indoors?.049:.058;
 float total=0.;
 for(int i=0;i<12;i++)
  total+=texture(shade,vec3(q.xy+disk[i]*r/(shadowPix*float(textureSize(shade,0).x)),q.z-.000022));
 return total/12.;
}
float noise1(vec2 p){return texture(grain,p/256.).x;}
float wood(vec2 p) {
 float bend=noise1(p*vec2(1.,8.));
 vec2 q=vec2(p.x*3.,p.y*86.+bend*2.);
 return .93+.045*noise1(q*vec2(2.,2.))+.065*noise1(q)+.025*noise1(q*.42)+.018*sin(p.y*47.+bend*3.);
}
void main(){
 vec3 n=normalize(N);
 vec3 view=normalize(cam-wp);
 int m=int(paint.w+.01);
 bool front=dot(view,n)>0.;
 if((m==16||m==17||m==21||m==20)&&!front) discard;
 if(!front)n=-n;
 float mask=0.;
 vec3 al=paint.xyz;
 float spec=.019;float exponent=18.;
 float self=0.;
 if(m==16||m==20||m==21) {
  vec4 q;
  if(data.y<-.5){
   q=texture(brandTex,uv,-.18);
   q.rgb/=max(q.a,.001);
  } else q=texture(tile,vec3(uv,data.y),-.25);
  if(q.a<.46) discard;
  al*=q.rgb;
  if(m==21) self=.93;
  if(m==20) self=.32;
  spec=0.;
 }else if(m==17) {
  vec2 tuv=uv;
  vec3 video=texture(screen,tuv).rgb;
  float fall=length(uv-.5);
  al=video*(1.035-.08*fall*fall)+vec3(.008,.015,.025)+max(0.,1.-view.z)*vec3(.009,.014,.025);
  al*=videoFlux;
  spec=.0;
  self=1.;
 }else if(m==12){
  float inbounds=step(0.,uv.x)*step(uv.x,1.);
  vec4 q=texture(tile,vec3(clamp(uv,0.,1.),data.y));
  al=mix(al,q.rgb,q.a*inbounds);
  spec=.043*(1.-q.a*inbounds);
  exponent=32.;
 }else if(m==2||m==10||m==13){
  vec2 p=abs(n.y)>.65?local.xz:((abs(n.z)>.65)?local.xy:local.zy);
  if(m==13)p=p.yx;
  al*=wood(p);spec=.036;
 }else if(m==3){
  float q=noise1((local.xy+local.z*vec2(.6,1.))*210.);
  al*=.964+.068*q;spec=.014;
 }else if(m==4||m==8||m==14){
  vec2 p=wp.xz+wp.y*vec2(.7,1);
  al*=(.954+.038*noise1(p*42.)+.031*noise1(p*210.)+.026*noise1(p*3.));
  if(m==8)al*=.88+.23*noise1(p*160.);
  spec=.006;
 }else if(m==5){spec=.29;exponent=50.;al*=.98+.09*n.y;}
 else if(m==6){self=.985;spec=0.;}
 else if(m==19){self=.95;al*=1.33;spec=0.;}
 else if(m==7){
  float horizon=clamp(.65+n.y*.5-view.y*.4,0.,1.);
  al*=.76+.32*horizon+.095*sin(local.y*2.+local.x*1.35);
  al+=vec3(.055,.078,.099)*pow(1.-abs(dot(n,view)),2.);
  self=.45;spec=.25;exponent=70.;
  if(afterDark&&(abs(wp.x)>15.||abs(wp.z)>15.)){
   float b=noise1(floor(wp.xz*.355)+floor(wp.y*.247)*vec2(4.,2.));
   if(b>.43) al=mix(vec3(.99,.664,.325),vec3(1.,.945,.632),b);
   else al=al*vec3(.32,.44,.72);
   self=.895;
  }
 }else if(m==9){
  vec2 p=vec2((abs(n.z)>.5?wp.x:wp.z),wp.y)*vec2(.93,2.4);
  p.x+=.5*mod(floor(p.y),2.);
  float b=noise1(floor(p)+.5);
  vec2 edge=.5-abs(fract(p)-.5);
  float mask=1.-smoothstep(.007,.032+fwidth(p.x),min(edge.x*2.35,edge.y));
  al=mix(al*(.86+.25*b)*(.92+.14*noise1(42.*p)),al*.59+vec3(.26),mask);
 }else if(m==11){spec=.04;exponent=32.;}
 else if(m==15){spec=.014;al*=.98+.07*noise1(wp.xz*32.);}
 else if(m==1){spec=.061;exponent=40.;}
 else if(m==18){spec=.094;exponent=32.;}
 else if(m==22){spec=.01;self=.3;}
 float sunDot=dot(n,sun);
 float lit=sunDot>0.?sunlight(wp,n):0.;
 vec3 halfdir=normalize(view+sun);
 float specular=spec*pow(max(0.,dot(halfdir,n)),exponent)*lit;
 float fresnel=pow(1.-clamp(dot(view,n),0.,1.),3.);
 float ao=clamp(wp.y*1.7+.82,.8,1.);
 vec3 sky=ambient*(.99+.15*n.y)+vec3(.035,.024,.014)*max(0.,-n.y);
 vec3 key=directColor*sqrt(max(0.,sunDot))*lit;
 vec3 fill=vec3(.076,.070,.064)*max(dot(view,n),0.);
 if(indoors){
  fill+=vec3(.028,.016,.005)*max(0.,-n.x);
  float w=clamp((wp.y-2.)/15.,0.,1.);
  sky*=1.-w*.12;
 }
 vec3 lamp=vec3(0);
 for(int i=0;i<lampcount;i++){
  vec4 l=lamps[i*2];vec4 power=lamps[i*2+1];
  vec3 a=l.xyz-wp;
  float d=length(a);
  float strength=pow(max(0.,1.-d/l.w),2.);
  vec3 dir=a/max(d,.0001);
  lamp+=power.xyz*power.w*strength*(max(.0,dot(n,dir))*.8+.2);
  specular+=spec*strength*power.w*pow(max(dot(n,normalize(dir+view)),0.),exponent);
 }
 vec3 color=al*((sky+key+fill)*ao+lamp);
 color+=specular+fresnel*(m==18?.068:.021)*vec3(.87,.94,1.);
 color=mix(color,al,self);
 if(m==17) color=al;
 float dist=length(wp-cam);
 float haze=atmosphere*max(dist-15.,0.);
 color=mix(color,fog,clamp(1.-exp(-haze),.0,.95));
 col=vec4(color,1.);
 geo=vec4(n*.5+.5,1.-self);
}
