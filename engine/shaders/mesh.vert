#version 430 core

layout(location = 0) in vec3 pt;
layout(location = 1) in vec3 nr;
layout(location = 2) in vec2 uv0;
// Row-major affine transform per instance. w stores translation.
layout(location = 3) in vec4 m0;
layout(location = 4) in vec4 m1;
layout(location = 5) in vec4 m2;
layout(location = 6) in vec4 base;
layout(location = 7) in vec4 attr;

uniform mat4 vp;
uniform bool isbox;

out vec3 wp;
out vec3 N;
out vec3 local;
out vec2 uv;
flat out vec4 paint;
flat out vec4 data;

void main() {
    mat3 tr = transpose(mat3(m0.xyz, m1.xyz, m2.xyz));
    vec3 scale = max(vec3(length(tr[0]), length(tr[1]), length(tr[2])), vec3(1e-7));
    vec3 p = pt;
    // Keep a constant bevel radius even on a long or flattened primitive.
    if (isbox && attr.x > 0.0) {
        p += (nr - sign(pt)) * attr.x / scale;
    }
    wp = tr * p + vec3(m0.w, m1.w, m2.w);
    // Signed cofactors implement the inverse transpose for skewed instances.
    mat3 co = mat3(cross(tr[1], tr[2]), cross(tr[2], tr[0]), cross(tr[0], tr[1]));
    vec3 normal = co * nr;
    if (dot(co[0], tr[0]) < 0.0) normal = -normal;
    N = dot(normal, normal) > 0.0 ? normalize(normal) : nr;
    local = p * scale;
    uv = uv0;
    paint = base;
    data = attr;
    gl_Position = vp * vec4(wp, 1.0);
}
