#version 430 core

// 0: half-resolution contact occlusion and eye-space depth (RG16F).
// 1: lit scene + sky in linear HDR (RGBA16F), then build the mip chain.
// 2: lens effects in linear light followed by the display transform (RGB8).
in vec2 uv;
layout(location = 0) out vec4 fragColor;

uniform int passIdx;
uniform sampler2D surface, normal, zbuf, aoMap, hdrImage;
uniform mat3 vrot;
uniform vec2 ft;             // Tangents of the half horizontal and vertical FOV.
uniform float nearZ, farZ;
uniform vec3 skyLight, skyHigh, sun;
uniform int hasAO;
uniform float ambientStrength;
uniform bool bloom, dof, tonemap;
uniform float bloomStrength, exposure, grade;
uniform float focusDistance, aperture; // Along the view axis and lens radius, in world units.
uniform mat4 lightVP;
uniform sampler2DShadow sunDepth;
uniform vec3 cam, sunColor;
uniform float scattering, warmth;
uniform samplerCubeArrayShadow lampDepth;
uniform int shadowCount;
uniform vec4 lamps[20];
uniform float lampScattering;
uniform bool filmic;

const vec3 LUMA = vec3(.2126, .7152, .0722);
const mat2 GOLDEN_ANGLE = mat2(-.7373689, .6754903, -.6754903, -.7373689);

vec3 toLinear(vec3 rgb) {
    rgb = max(rgb, vec3(0));
    return mix(pow((rgb + .055) / 1.055, vec3(2.4)),
               rgb / 12.92, lessThanEqual(rgb, vec3(.04045)));
}

vec3 toSRGB(vec3 rgb) {
    rgb = clamp(rgb, 0., 1.);
    return mix(1.055 * pow(rgb, vec3(1./2.4)) - .055,
               12.92 * rgb, lessThanEqual(rgb, vec3(.0031308)));
}

float eyeDepth(vec2 p) {
    float z = textureLod(zbuf, p, 0.).r;
    return nearZ * farZ / (nearZ + (1. - z) * (farZ - nearZ));
}

vec3 viewRay(vec2 p) {
    return vec3((2. * p - 1.) * ft, -1.);
}

bool outside(vec2 p) {
    return any(greaterThan(abs(p - .5), vec2(.5)));
}

vec3 sky() {
    vec3 ray = normalize(transpose(vrot) * viewRay(uv));
    vec3 horizon = toLinear(skyLight);
    vec3 zenith = toLinear(skyHigh);
    vec3 color = mix(horizon, zenith, smoothstep(-.075, .70, ray.y));
    float daylight = smoothstep(.10, .50, dot(horizon, LUMA));
    float mu = clamp(dot(ray, sun), 0., 1.);
    // Broad forward scattering around the sun and a small, soft solar disc.
    float disc = smoothstep(.99991, .99997, mu);
    vec3 warmth = mix(vec3(1., .49, .19), vec3(1., .88, .68), smoothstep(0., .6, sun.y));
    float intensity=clamp(dot(sunColor,LUMA)*3.,0.,5.);
    return color + daylight * warmth * intensity * (.32 * pow(mu, 12.) + .85 * pow(mu, 200.) + 5. * disc);
}

float contactOcclusion(float d) {
    if (d >= 90.) return 1.;
    vec2 resolution = vec2(textureSize(zbuf, 0));
    // Resolve the normal at exactly the texel used by the nearest depth sample.
    vec2 center = (floor(uv * resolution) + .5) / resolution;
    vec4 g = textureLod(normal, center, 0.);
    if (g.a < .01) return 1.;
    vec3 n = vrot * (g.rgb * 2. - 1.);
    n *= inversesqrt(max(dot(n, n), .00001));
    vec3 origin = viewRay(center) * d;
    float radius = min(.92, .16 + .056 * d);
    vec2 extent = radius / (2. * d * ft);
    // Deterministic phase avoids a sparkling pattern on stationary geometry.
    float phase = dot(mod(floor(gl_FragCoord.xy), 4.), vec2(1.57, 2.74));
    vec2 dir = vec2(cos(phase), sin(phase));
    const int taps = 24;
    float sum = 0.;
    for (int i = 0; i < taps; ++i) {
        dir = GOLDEN_ANGLE * dir;
        float u = (float(i) + .5) / float(taps);
        vec2 p = center + dir * extent * (.035 + .965 * u * u);
        if (outside(p)) continue;
        p = (floor(p * resolution) + .5) / resolution;
        vec3 delta = viewRay(p) * eyeDepth(p) - origin;
        float len = max(.0001, length(delta));
        float cosine = max(0., (dot(delta, n) - .0015) / len - .085);
        sum += cosine * max(0., 1. - len / radius);
    }
    float weight = g.a * (1. - smoothstep(55., 90., d));
    return max(.48, 1. - weight * ambientStrength * sum / float(taps));
}

float resolveAO(float d) {
    // Bilateral reconstruction. A thin object may have no half-res sample;
    // in that case use full visibility instead of its background's shadow.
    ivec2 size = textureSize(aoMap, 0);
    vec2 center = uv * vec2(size) - .5;
    ivec2 origin = ivec2(round(center));
    float total = 0., weights = 0.;
    for (int y = -1; y <= 1; ++y) {
        for (int x = -1; x <= 1; ++x) {
            ivec2 ij = clamp(origin + ivec2(x, y), ivec2(0), size - 1);
            vec2 tap = texelFetch(aoMap, ij, 0).rg;
            vec2 delta = center - vec2(ij);
            float w = exp2(-1.25 * dot(delta, delta) - abs(tap.g - d) / (.018 + .005 * d));
            total += tap.r * w;
            weights += w;
        }
    }
    return mix(1., total / max(.00001, weights), smoothstep(.0, .35, weights));
}

vec3 lensBlur(vec3 center, float d) {
    // Thin-lens circle of confusion, scaled relative to image height. A depth
    // gate prevents the sharp silhouette from smearing into distant scenery.
    vec2 size = vec2(textureSize(hdrImage, 0));
    float focus = max(nearZ, focusDistance);
    float radius = size.y * aperture * abs(1. - focus / d) / (2. * ft.y * focus);
    radius = min(radius, .022 * size.y);
    if (radius < .55) return center;
    float lod = max(0., log2(radius * .32));
    const int taps = 22;
    vec2 dir = vec2(1., 0.);
    vec3 sum = center;
    float weight = 1.;
    for (int i = 0; i < taps; ++i) {
        dir = GOLDEN_ANGLE * dir;
        float r = sqrt((float(i) + .5) / float(taps));
        vec2 p = uv + dir * radius * r / size;
        if (outside(p)) continue;
        float tapDepth = eyeDepth(p);
        // The near field may veil distant objects, but an in-focus subject
        // cannot contribute to a blurred background's sample disc.
        float w = smoothstep(.85, .99, tapDepth / min(d, focus));
        float relativeBlur = abs(1. - focus / tapDepth) / max(.001, abs(1. - focus / d));
        w *= smoothstep(.0, .65 * r, relativeBlur);
        sum += textureLod(hdrImage, p, lod).rgb * w;
        weight += w;
    }
    return mix(center, sum / weight, smoothstep(.55, 1.4, radius));
}

vec3 bloomLevel(float lod) {
    vec3 c = textureLod(hdrImage, uv, lod).rgb;
    // A soft knee keeps the halo local to bright and emissive surfaces.
    float value = max(c.r, max(c.g, c.b));
    float bright = max(0., value - .85);
    float knee = clamp(value - .50, 0., .70);
    return c * (max(bright, knee * knee / 1.4) / max(.001, value));
}

// Integrate only the lit portion of the view segment. The orthographic
// shadow transform is affine, so one transform per endpoint suffices.
vec3 lightShafts(float depth) {
    vec3 ray = transpose(vrot) * viewRay(uv);
    float span = min(45.,depth*length(ray));
    ray = normalize(ray);
    vec3 a = .5 + .5*(lightVP*vec4(cam,1.)).xyz;
    vec3 stepDir = .5*(lightVP*vec4(ray*span,0.)).xyz / 24.;
    float offset = fract(52.982 * fract(dot(gl_FragCoord.xy,vec2(.06711,.005837))));
    vec3 p = a + offset*stepDir;
    float sum = 0.;
    for (int i=0;i<24;i++,p+=stepDir) {
        float margin = max(abs(p.x-.5),abs(p.y-.5));
        float fade = 1.-smoothstep(.42,.5,margin);
        sum += textureLod(sunDepth,p,0.) * fade;
    }
    float phase = .15 + 1.8*pow(max(dot(ray,sun),0.),4.);
    return scattering * sunColor * phase * (sum/24.) * (1.-exp(-.027*span));
}

// Integrate only the part of the view ray inside each lamp's influence.
vec3 lampFog(float depth) {
    vec3 ray=transpose(vrot)*viewRay(uv);
    float limit=depth*length(ray);
    ray=normalize(ray);
    float jitter=fract(52.982 * fract(dot(gl_FragCoord.xy,vec2(.06711,.005837))));
    vec3 sum=vec3(0);
    for(int i=0;i<shadowCount;i++) {
        vec4 lamp=lamps[i*2], power=lamps[i*2+1];
        vec3 origin=cam-lamp.xyz;
        float center=-dot(ray,origin);
        float r=lamp.w;
        float half2=r*r-dot(origin,origin)+center*center;
        if(half2<=0.) continue;
        float start=max(center-sqrt(half2),0.);
        float lengthInside=min(center+sqrt(half2),limit)-start;
        if(lengthInside<=0.) continue;
        float integral=0.;
        for(int j=0;j<16;j++) {
            vec3 p=origin+ray*(start+(float(j)+jitter)*lengthInside/16.);
            float z=max(max(abs(p.x),abs(p.y)),abs(p.z));
            float compare=r/(r-.05)*(1.-.05/max(.05,z-.008));
            float visibility=texture(lampDepth,vec4(p,i),compare);
            float d2=dot(p,p)/(r*r);
            integral+=visibility*(1.-d2)*(1.-d2)/(.08+12.*d2);
        }
        sum+=toLinear(power.rgb)*power.w*integral*lengthInside/16.;
    }
    return sum*.024*lampScattering;
}

vec3 displayTransform(vec3 hdr) {
    vec3 x = max(hdr, vec3(0.)) * exp2(clamp(exposure, -12., 12.));
    x *= exp2(warmth * vec3(.34,.025,-.48));
    if (tonemap && filmic) {
        // Film-style toe and shoulder. Mild highlight desaturation preserves
        // the colour of the key without clipping bright lamps to a flat patch.
        float peak=max(x.r,max(x.g,x.b));
        x=mix(x,vec3(dot(x,LUMA)),.13*smoothstep(.45,3.,peak));
        x*=.82;
        x=clamp((x*(2.51*x+.03))/(x*(2.43*x+.59)+.14),0.,1.);
        x*=1.-.18*dot(uv-.5,uv-.5);
    } else if (tonemap) {
        // Keep mid-grey, then roll off highlights without clipping individual
        // channels hard. A small display contrast adjustment retains hue.
        vec3 high = max(x - .50, vec3(0.));
        x = min(x, vec3(.50)) + high * inversesqrt(1. + 4. * high * high);
        // Pivot around middle grey. Pin the endpoints so the contrast
        // adjustment cannot push highlights back past display white.
        x += 3.2 * (clamp(grade, .8, 1.2) - 1.) * (x - .18) * x * (1. - x);
        float luminance = dot(x, LUMA);
        x = mix(vec3(luminance), x, 1.04);
        x *= 1. - .09 * dot(uv - .5, uv - .5);
    }
    return toSRGB(x);
}

void main() {
    float d = eyeDepth(uv);
    if (passIdx == 0) {
        fragColor = vec4(contactOcclusion(d), d, 0., 1.);
    } else if (passIdx == 1) {
        vec3 color = textureLod(surface, uv, 0.).rgb;
        if (d >= farZ - .01) color = sky();
        else if (hasAO != 0) color *= resolveAO(d);
        if (scattering>0.) color+=lightShafts(d);
        if (lampScattering>0. && shadowCount>0) color+=lampFog(d);
        fragColor = vec4(max(color, vec3(0.)), 1.);
    } else {
        vec3 color = textureLod(hdrImage, uv, 0.).rgb;
        if (dof && aperture > 0.) color = lensBlur(color, d);
        if (bloom && bloomStrength > 0.) {
            float lod = max(1., log2(float(textureSize(hdrImage, 0).y) / 360.));
            color += bloomStrength * (.45 * bloomLevel(lod) + .35 * bloomLevel(lod + 1.5)
                                    + .20 * bloomLevel(lod + 3.));
        }
        vec3 display = displayTransform(color);
#ifdef INK_OUTLINES
        // Contours at silhouettes and hard folds, independent of surface colour.
        vec2 pixel = 1. / vec2(textureSize(zbuf,0));
        float ink = 0.;
        vec3 n = textureLod(normal,uv,0.).rgb;
        for (int i=0; i<4; ++i) {
            vec2 dir = vec2(cos(float(i)*1.57079633),sin(float(i)*1.57079633));
            vec2 st = uv + dir * pixel * max(1.,.00115/pixel.x);
            float dz = abs(eyeDepth(st)-d)/max(d,.1);
            float fold = length(textureLod(normal,st,0.).rgb-n);
            ink=max(ink,max(smoothstep(.011,.045,dz),.53*smoothstep(.37,.69,fold)));
        }
        float v = dot(display,LUMA);
        float bands = floor(v * 7.) + smoothstep(.32,.68,fract(v * 7.));
        display += .34 * (bands/7. - v);
        display = mix(display,vec3(.034,.035,.053),.79*ink);
#endif
        fragColor = vec4(display, 1.);
    }
}
