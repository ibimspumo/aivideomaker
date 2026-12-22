#version 430 core
// Scene-linear shading. The final pass owns exposure, tone mapping and display encoding.
in vec3 wp;
in vec3 N;
in vec3 local;
in vec2 uv;
flat in vec4 paint;
flat in vec4 data;

uniform mat4 vp, lightVP;
uniform vec3 cam, sun, ambient, directColor, fog;
uniform float atmosphere, shadowPix, videoFlux;
uniform bool indoors, afterDark;
uniform vec4 lamps[20]; // position + radius, then sRGB + intensity
uniform int lampcount;
uniform samplerCubeArrayShadow lampDepth;
uniform int shadowCount;
uniform float ambientPower, emissivePower;
uniform sampler2DShadow shade;
uniform sampler2D grain, screen, brandTex, mirrorTex;
uniform sampler2DArray tile;
// data.z indexes four RGBA32F texels. Row zero preserves the semantic defaults.
uniform sampler2D materials, opaqueColor, opaqueDepth;
uniform sampler2DArray maps;
uniform bool opaquePass;
uniform float timeSeconds;
uniform vec2 viewport;
uniform bool shadows, textures, reflections, mirrorPass, lighting;
uniform float reflectionStrength, shadowSoftness, planeY;
uniform float fillStrength;
uniform sampler2D groundDepth, environmentMap;
uniform float groundContact, environmentStrength, environmentRotation;
uniform vec3 groundArea, diffuseSH[9];

layout(location = 0) out vec4 col;
layout(location = 1) out vec4 geo;

// Material IDs are stable across scene adapters. Details are independent of
// decals and faces so disabling the grain won't erase signs or expressions.
const int PLASTIC=1, OAK=2, CLOTH=3, STONE=4, METAL=5, LIT=6, GLASS=7;
const int ROAD=8, BRICK=9, FLOOR=10, SKIN=11, FACE=12, WOOD=13, WALL=14;
const int LEAF=15, PRINT=16, SCREEN=17, HAIR=18, GLOW=19, HAIRLINE=20, PANEL=21, EYE=22;

float sat(float x) { return clamp(x, 0.0, 1.0); }
float pow5(float x) { float x2=x*x; return x*x2*x2; }
vec3 linearRGB(vec3 x) {
    x = max(x, vec3(0.0));
    return mix(x / 12.92, pow((x + 0.055) / 1.055, vec3(2.4)), step(vec3(0.04045), x));
}
vec3 direction(vec3 v) { return v * inversesqrt(max(dot(v,v), 1e-14)); }
float noiseAt(vec2 p) { return texture(grain, p / 256.0).r - 0.5; }

// Stratified taps in world units. The shadow's apparent width is independent
// of the chosen map resolution. A depth slope follows the receiver plane.
const vec2 disk[16] = vec2[](
    vec2(.177,0), vec2(-.226,.207), vec2(.035,-.394), vec2(.285,.371),
    vec2(-.522,-.092), vec2(.495,-.315), vec2(-.166,.616), vec2(-.316,-.606),
    vec2(.684,.250), vec2(-.712,.294), vec2(.343,-.734), vec2(.254,.808),
    vec2(-.765,-.444), vec2(.897,-.197), vec2(-.547,.779), vec2(-.126,-.976)
);

float groundVisibility() {
    vec2 center=(wp.xz-groundArea.xy)/groundArea.z+.5;
    float edge=max(abs(center.x-.5),abs(center.y-.5));
    if (edge>.5) return 1.;
    float amount=0.;
    for (int i=0;i<16;++i) {
        vec2 offset=disk[i]*.42;
        float clearance=2.*textureLod(groundDepth,center+offset/groundArea.z,0.).x;
        amount+=exp(-3.8*clearance);
    }
    return 1.-groundContact*(1.-smoothstep(.45,.5,edge))*amount/16.;
}

vec3 panoramaDirection(vec3 d) {
    float c=cos(environmentRotation), s=sin(environmentRotation);
    return vec3(c*d.x-s*d.z,d.y,s*d.x+c*d.z);
}

vec3 diffuseSky(vec3 n) {
    vec3 d=panoramaDirection(n);
    vec3 irradiance=diffuseSH[0]+diffuseSH[1]*d.x+diffuseSH[2]*d.y+diffuseSH[3]*d.z
        +diffuseSH[4]*d.x*d.y+diffuseSH[5]*d.y*d.z+diffuseSH[6]*d.z*d.x
        +diffuseSH[7]*(d.x*d.x-d.z*d.z)+diffuseSH[8]*(3.*d.y*d.y-1.);
    return max(irradiance,vec3(0))*environmentStrength;
}

vec3 reflectedSky(vec3 r,float rough) {
    vec3 d=panoramaDirection(r);
    vec2 st=vec2(atan(d.z,d.x+1e-8)*.15915494,asin(clamp(d.y,-1.,1.))*.31830989)+.5;
    float lod=log2(1.+rough*rough*.55*float(textureSize(environmentMap,0).y));
    return environmentStrength*textureLod(environmentMap,st,lod).rgb;
}

float lampVisibility(int index, vec3 delta, vec3 normal, float range) {
    float dist=length(delta);
    float slope=1.-sat(dot(normal,direction(delta)));
    vec3 ray=-delta+normal*(.004+dist*(.002+.003*slope));
    float z=max(max(abs(ray.x),abs(ray.y)),abs(ray.z));
    if (z<.06) return 1.;
    float bias=.002+.0015*z;
    float compare=range/(range-.05)*(1.-.05/(z-bias));
    vec3 tangent=direction(cross(ray,abs(ray.y)<.9*dist ? vec3(0,1,0) : vec3(1,0,0)));
    vec3 bitangent=direction(cross(ray,tangent));
    float radius=shadowSoftness*z*.004;
    float vis=0.;
    for (int i=0;i<8;i++) {
        vec2 p=disk[2*i];
        vis+=texture(lampDepth,vec4(ray+radius*(tangent*p.x+bitangent*p.y),index),compare);
    }
    return vis*.125;
}

float visibility(vec3 n, float nl) {
    if (!shadows || nl <= 0.0) return 1.0;
    float width = max(shadowPix, 1e-6) * float(textureSize(shade, 0).x);
    vec3 p = wp + n * shadowPix * (1.1 + (1.0 - nl) * 1.6);
    vec4 clip = lightVP * vec4(p,1.0);
    vec3 q = clip.xyz / clip.w * .5 + .5;
    float edge = max(abs(q.x-.5), abs(q.y-.5));
    if (edge >= .5 || q.z < 0.0 || q.z > 1.0) return 1.0;
    q.z -= .000021;
    if (shadowSoftness <= .001) return texture(shade,q);
    mat3 basis = transpose(mat3(lightVP));
    // The light camera looks down -Z. Derive the signed slope from its
    // actual depth row rather than assuming any particular sun orientation.
    float nz = dot(n,normalize(basis[2]));
    vec2 slope = vec2(dot(n,normalize(basis[0])),dot(n,normalize(basis[1])));
    slope *= -.5 * length(basis[2]) * sign(nz) / max(abs(nz),.15);
    float radius = shadowSoftness * (indoors ? .054 : .075);
    float result = 0.0;
    for (int i=0; i<16; ++i) {
        vec2 delta = disk[i] * radius;
        result += texture(shade, q + vec3(delta / width, dot(slope, delta)));
    }
    return mix(result/16.0, 1.0, smoothstep(.455,.5,edge));
}

struct Material {
    vec3 diffuse;
    vec3 f0;
    float rough, spec, coat, sheen;
};

// GGX normal distribution with height-correlated Smith visibility.
// Light intensity is scaled as diffuse irradiance divided by pi.
float ggx(float nv, float nl, float nh, float rough) {
    float a2 = rough * rough;
    a2 *= a2;
    float denom = nh*nh*(a2-1.0)+1.0;
    float dist = a2 / (denom*denom);
    float gv = nl * sqrt(nv*nv*(1.0-a2)+a2);
    float gl = nv * sqrt(nl*nl*(1.0-a2)+a2);
    float vis = .5 / max(gv+gl, .0001);
    return dist*vis;
}

vec3 directLight(vec3 n, vec3 v, vec3 l, Material m) {
    float nl = sat(dot(n,l));
    if (nl <= 0.0) return vec3(0);
    float nv = max(dot(n,v),.001);
    vec3 h = direction(v+l);
    float nh = sat(dot(n,h));
    float edge = pow5(1.0-sat(dot(h,v)));
    vec3 fresnel = min(vec3(1), mix(m.f0,vec3(1),edge) * m.spec);
    vec3 brdf = (1.-fresnel)*m.diffuse + fresnel*ggx(nv,nl,nh,m.rough);
    // Grazing retroreflection from fibres under a separate dielectric top layer.
    brdf += m.sheen*edge*mix(vec3(1),sqrt(m.diffuse),.65);
    if (m.coat > 0.) {
        float top = m.coat*mix(.04,1.,edge);
        brdf = (1.-top)*brdf + top*ggx(nv,nl,nh,.19);
    }
    return min(nl*brdf,vec3(64.));
}

vec3 detail(int mat, vec3 albedo, vec3 n) {
    vec2 p = abs(n.y) > .65 ? local.xz : (abs(n.z) > .65 ? local.xy : local.zy);
    if (mat == OAK || mat == WOOD || mat == FLOOR) {
        if (mat == WOOD) p=p.yx;
        float ripple = noiseAt(p * vec2(.75,5.0));
        vec2 fibers = p * vec2(3.0,71.0) + vec2(0, ripple*2.7);
        return albedo * (1.0 + .22*noiseAt(fibers) + .13*ripple + .10*noiseAt(fibers*.38));
    }
    if (mat == CLOTH || mat == HAIR) {
        return albedo * (1.0 + .16*noiseAt(p*140.0));
    }
    if (mat == STONE || mat == WALL || mat == ROAD || mat == LEAF) {
        float contrast = mat == ROAD ? .34 : .18;
        return albedo * (1.0 + contrast*noiseAt(p*118.) + .085*noiseAt(p*4.) + .12*noiseAt(p*33.));
    }
    if (mat == BRICK) {
        vec2 cell = vec2(abs(n.z) > .5 ? wp.x : wp.z, wp.y) * vec2(.93,2.4);
        cell.x += .5*mod(floor(cell.y),2.0);
        vec2 edge = (.5 - abs(fract(cell)-.5)) * vec2(2.35,1.0);
        float mortar = 1.0-smoothstep(.008,.04+min(.06,fwidth(cell.y)),min(edge.x,edge.y));
        vec3 baked = albedo * (1.0 + .40*noiseAt(floor(cell)+.5) + .22*noiseAt(cell*42.));
        return mix(baked,mix(albedo,vec3(.43),.49),mortar);
    }
    return albedo;
}

// Project in object space so a rotating prop carries its grain with it.
// The cotangent frame also works on meshes that have no authored UVs.
void sampleMaps(vec4 layers, float normalStrength, inout vec3 albedo, inout vec3 n,
                inout float rough, inout float metal, out float occlusion) {
    occlusion=1.;
    vec3 dx=dFdx(local), dy=dFdy(local);
    vec3 axis=abs(cross(dx,dy));
    bool y=axis.y>=max(axis.x,axis.z);
    bool z=axis.z>=axis.x;
    vec2 p=(y ? local.xz : (z ? local.xy : local.zy))*layers.x;
    vec2 ds=(y ? dx.xz : (z ? dx.xy : dx.zy))*layers.x;
    vec2 dt=(y ? dy.xz : (z ? dy.xy : dy.zy))*layers.x;
    if (layers.y >= 0.) {
        albedo *= linearRGB(textureGrad(maps,vec3(p,layers.y),ds,dt).rgb);
    }
    if (layers.z >= 0. && normalStrength > 0.) {
        vec3 tspace=textureGrad(maps,vec3(p,layers.z),ds,dt).xyz*2.-1.;
        vec3 px=dFdx(wp), py=dFdy(wp);
        float orientation=sign(ds.x*dt.y-ds.y*dt.x);
        vec3 t=px*dt.y-py*ds.y;
        vec3 b=py*ds.x-px*dt.x;
        t=direction(t-n*dot(n,t))*orientation;
        b=direction(b-n*dot(n,b))*orientation;
        n=direction(n*max(.025,tspace.z) + normalStrength*(t*tspace.x + b*tspace.y));
    }
    if (layers.w >= 0.) {
        // Packed occlusion, roughness, metallic are linear factors.
        vec3 orm=textureGrad(maps,vec3(p,layers.w),ds,dt).rgb;
        occlusion=orm.r;
        rough*=orm.g;
        metal*=orm.b;
    }
}

vec3 waveNormal(vec3 n, float strength) {
    // Analytic slopes of crossing wave fronts, attenuated below pixel size.
    vec2 p=wp.xz;
    float width=length(fwidth(p));
    vec2 slope = .038*vec2(.9,.44)*cos(dot(p,vec2(2.4,1.18))-2.3*timeSeconds);
    slope+=.022*vec2(-.43,.9)*cos(dot(p,vec2(-3.1,6.6))-3.7*timeSeconds);
    slope+=.016*vec2(.25,.97)*sin(dot(p,vec2(4.5,17.))-5.6*timeSeconds)
          * (1.-smoothstep(.04,.18,width));
    slope+=.008*vec2(.77,-.64)*sin(dot(p,vec2(27.,-22.))+7.5*timeSeconds)
          * (1.-smoothstep(.02,.09,width));
    return direction(n - vec3(slope.x,0.,slope.y)*strength);
}

vec3 transmittedLight(vec3 n, vec3 v, float ior, float rough, vec3 tint, bool water) {
    vec2 st=gl_FragCoord.xy/viewport;
    // Derive the perspective depth coefficient at the eye from the same
    // view-projection used to draw the opaque copy (OpenGL depth in [0,1]).
    float backZ=textureLod(opaqueDepth,st,0.).x;
    float b=(vp*vec4(cam,1.)).z;
    float invBack=gl_FragCoord.w+2.*(backZ-gl_FragCoord.z)/min(b,-.00001);
    float gap=max(0.,1./max(invBack,.0001)-1./gl_FragCoord.w);
    float lengthInMaterial=min(gap,water ? 2.8 : .42);
    vec3 ray=refract(-v,n,1./ior);
    vec4 projected=vp*vec4(wp+ray*lengthInMaterial,1.);
    vec2 sampleAt=.5+.5*projected.xy/max(projected.w,.0001);
    vec2 edge=min(sampleAt,1.-sampleAt);
    float fade=smoothstep(.0,.045,min(edge.x,edge.y));
    // Reject foreground silhouettes that project across the glass.
    float sampleDepth=textureLod(opaqueDepth,sampleAt,0.).r;
    if (sampleDepth<=gl_FragCoord.z) fade=0.;
    sampleAt=mix(st,sampleAt,fade);
    float lod=log2(1.+rough*rough*.024*viewport.y);
    vec4 sampleColor=textureLod(opaqueColor,sampleAt,lod);
    vec3 behind=sampleColor.rgb+(1.-sampleColor.a)*linearRGB(fog);
    // Beer-Lambert tint over a bounded effective path through a thin volume.
    vec3 throughput=pow(max(tint,vec3(.012)),vec3(lengthInMaterial*(water ? .22 : .64)));
    return behind*throughput + .18*tint*(1.-throughput);
}

vec3 wetSurface(vec3 value, vec3 v, vec3 n, float rough, float amount, bool water) {
    // Sample the projected ground point in the mirrored camera image.
    // The usual perspective divide is valid for both rolled and level cameras.
    vec4 clip = vp * vec4(wp.x,planeY,wp.z,1);
    vec2 st = clip.xy / max(clip.w,.0001) * .5 + .5;
    // Project the perturbed normal into screen space, including camera roll.
    vec3 delta = reflect(-v,n)-reflect(-v,vec3(0,1,0));
    vec4 perturb = vp * vec4(delta,0.);
    st += .056*(perturb.xy-(2.*st-1.)*perturb.w);
    float ripple = textures && !water ? noiseAt(wp.xz * vec2(4.,22.)) : 0.;
    st += vec2(ripple,ripple*.63) * .006*rough;
    vec2 border = min(st,1.0-st);
    float fade = smoothstep(0.,.025,min(border.x,border.y));
    float lod = clamp(log2(float(textureSize(mirrorTex,0).y)/540.) + 3.4*rough + ripple*.5,0.,5.);
    vec4 reflected = textureLod(mirrorTex,st,lod);
    // If the mirror target was cleared to transparent black, fill its sky.
    vec3 radiance = reflected.rgb + (1.0-reflected.a)*linearRGB(fog);
    float grazing = pow5(1.0-sat(dot(v,n)));
    float coating = min(.97, reflectionStrength*amount*mix(water ? .18 : .35,.96,grazing));
    return mix(value,radiance,fade*coating);
}

void main() {
    int mat = int(paint.w + .01);
    vec3 n = direction(N);
    vec3 v = direction(cam-wp);
    bool decal = mat == PRINT || mat == HAIRLINE || mat == PANEL;
    if (dot(n,v) < 0.0) {
        if (decal || mat == SCREEN) discard;
        n = -n;
    }
    int id=int(data.z+.5);
    bool custom=id>0 && id<textureSize(materials,0).y;
    vec4 layer=custom ? texelFetch(materials,ivec2(1,id),0) : vec4(0);
    vec4 surface=custom ? texelFetch(materials,ivec2(2,id),0) : vec4(0);
    float transmission=sat(layer.x);
    if ((opaquePass || mirrorPass) && transmission>0.) discard;
    // Clip the mirror camera at the water line. Never promote an entire
    // road, floor, or other semantic material to a planar receiver.
    float elevation = wp.y - planeY;
    if (mirrorPass && (elevation <= .002 || surface.x>0.)) discard;

    vec3 albedo = linearRGB(paint.rgb);
    float rough=.64, metal=0., spec=1., unlit=0., gain=1., ior=1.46, occlusion=1.;
    if (decal) {
        vec4 ink;
        if (data.y < -.5) {
            ink = texture(brandTex,uv,-.18);
            ink.rgb /= max(ink.a,.001);
        } else ink = texture(tile,vec3(uv,data.y),-.25);
        if (ink.a < .46) discard;
        albedo *= linearRGB(ink.rgb);
        unlit = mat == PANEL ? .95 : (mat == HAIRLINE ? .32 : 0.);
        spec=0.;
    } else if (mat == SCREEN) {
        albedo = linearRGB(texture(screen,uv).rgb * videoFlux);
        unlit=1.;
    } else if (mat == FACE) {
        vec4 ink = texture(tile,vec3(clamp(uv,0.,1.),data.y));
        float mask=ink.a*step(0.,uv.x)*step(uv.x,1.);
        albedo=mix(albedo,linearRGB(ink.rgb),mask);
        spec=.36*(1.-mask);
        unlit=.22*mask;
    } else if (mat == LIT || mat == GLOW) {
        unlit=1.;
        gain=(mat==LIT ? 1.38 : 3.35)*emissivePower;
    } else if (mat == GLASS) {
        rough=.26;
        if (!custom && afterDark && (abs(wp.x)>15. || abs(wp.z)>15.)) {
            float window = noiseAt(floor(wp.xz*.355)+floor(wp.y*.247)*vec2(4.,2.)+.5);
            if (window>-.07) {
                albedo=mix(vec3(1.,.34,.075),vec3(1.,.89,.36),window+.5);
                unlit=.96;
                gain=1.55;
            } else albedo*=vec3(.09,.17,.48);
        }
    } else if (mat == METAL) { rough=.33; metal=.78; }
    else if (mat == PLASTIC) rough=.43;
    else if (mat == HAIR) rough=.48;
    else if (mat == SKIN) spec=.44;
    else if (mat == EYE) { rough=.32; unlit=.32; }
    else if (mat == ROAD || mat == CLOTH || mat == LEAF) rough=.86;
    vec3 geometric=n;
    vec4 layers=vec4(1.,-1.,-1.,-1.);
    if (custom) {
        vec4 params=texelFetch(materials,ivec2(0,id),0);
        rough=params.x;
        metal=params.y;
        spec=max(0.,params.z);
        ior=max(1.,params.w);
        layers=texelFetch(materials,ivec2(3,id),0);
    }
    if (textures) {
        if (layers.y<0.) albedo=detail(mat,albedo,n);
        if (custom) sampleMaps(layers,surface.w,albedo,n,rough,metal,occlusion);
    }
    bool water=surface.y>.5;
    if (water && surface.z>0. && geometric.y>.5) n=waveNormal(n,surface.z);
    bool wet=reflections && !mirrorPass && surface.x>0. && geometric.y>.93;
    rough=clamp(rough,.065,1.);
    metal=sat(metal);
    float dielectric=(ior-1.)/(ior+1.);
    Material m;
    m.rough=rough;
    m.spec=spec;
    m.coat=sat(layer.z);
    m.sheen=sat(layer.w);
    m.f0=mix(vec3(dielectric*dielectric),clamp(albedo,0.,1.),metal);
    m.diffuse=albedo*(1.-metal)*(1.-transmission);
    vec3 value = albedo*(1.-transmission);
    float nv = sat(dot(n,v));
    float grazing = pow5(1.-nv);
    vec3 fresnel = min(vec3(1),mix(m.f0,vec3(1),grazing)*spec);
    float top=m.coat*mix(.04,1.,grazing);
    if (lighting && unlit < 1.) {
        // A hemispherical sky and warm ground bounce keep shadowed silhouettes readable.
        vec3 env = linearRGB(ambient)*ambientPower;
        vec3 bounce = dot(env,vec3(.21,.72,.07))*vec3(1.07,.90,.76);
        vec3 ambientIrradiance = mix(bounce,env,.61+.39*n.y) * (.93+.17*n.y);
        vec3 radiance = mix(bounce,env,.5+.5*reflect(-v,n).y);
        if (environmentStrength>0.) {
            ambientIrradiance=diffuseSky(n);
            radiance=reflectedSky(reflect(-v,n),rough);
        }
        vec3 environmentSpec = mix(m.f0,max(m.f0,vec3(1.-rough)),grazing)*spec;
        value = (m.diffuse * ambientIrradiance + environmentSpec*radiance*(1.-.86*rough))*(1.-top);
        value += top*radiance + m.sheen*sqrt(m.diffuse)*grazing*env;
        value *= occlusion;
        value += m.diffuse*nv*(indoors ? .053 : .084)*ambientPower;
        // Bias in the geometric frame, independent of normal-map perturbations.
        vec3 irradiance = 2.75*directColor*visibility(geometric,dot(geometric,sun));
        value += irradiance * directLight(n,v,sun,m);
        // A broad, shadowless source opposite the key preserves the silhouette.
        vec3 fillDir = direction(vec3(-sun.x,.38,-sun.z));
        float wrap = sat((dot(n,fillDir)+.28)/1.28);
        value += m.diffuse * fillStrength * env * wrap;
        for (int i=0; i<min(lampcount,10); ++i) {
            vec4 source=lamps[i*2], power=lamps[i*2+1];
            vec3 delta = source.xyz-wp;
            float d2 = dot(delta,delta)/max(source.w*source.w,1e-6);
            if (d2 >= 1. || dot(delta,n)<=0.) continue;
            float falloff = (1.-d2)*(1.-d2)/(1.+12.*d2);
            vec3 lamp = linearRGB(power.rgb)*power.w*1.6*falloff;
            if(i<shadowCount) lamp*=lampVisibility(i,delta,geometric,source.w);
            value += lamp*directLight(n,v,direction(delta),m);
        }
    }
    if (transmission>0.) {
        vec3 light=transmittedLight(n,v,ior,rough,albedo,water);
        value += light*(1.-fresnel)*(1.-top)*transmission*(1.-metal);
    }
    if (lighting) value = mix(value,albedo*gain,unlit);
    if (wet) value=wetSurface(value,v,n,rough,sat(surface.x),water);
    if (groundContact>0. && abs(elevation)<.015 && geometric.y>.93) value*=groundVisibility();
    value += albedo*max(0.,layer.y)*emissivePower;
    float haze = max(0.,length(wp-cam)-12.)*atmosphere;
    value=mix(value,linearRGB(fog),clamp(1.-exp(-haze),0.,.96));
    col=vec4(max(value,vec3(0.)),1.);
    geo=vec4(n*.5+.5,(1.-unlit)*(1.-transmission));
}
