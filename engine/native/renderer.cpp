#include "renderer.h"
#include <glad/gl.h>
#include <algorithm>
#include <array>
#include <cmath>
#include <memory>
#include <random>
#include <stdexcept>
#include <string>
#include <vector>

namespace {
thread_local std::string lastError;

void require(bool ok, const char *message) {
    if (!ok)
        throw std::runtime_error(message);
}

void checkGL(const char *operation) {
    GLenum error = glGetError();
    if (error != GL_NO_ERROR)
        throw std::runtime_error(std::string(operation) + " (OpenGL " + std::to_string(error) + ")");
}

struct Program {
    GLuint id = 0;
    ~Program() {
        if (id)
            glDeleteProgram(id);
    }

    void compile(const char *vs, const char *fs) {
        id = glCreateProgram();
        GLint ok;
        char log[4096]{};
        for (auto type : {GL_VERTEX_SHADER, GL_FRAGMENT_SHADER}) {
            auto shader = glCreateShader(type);
            glShaderSource(shader, 1, type == GL_VERTEX_SHADER ? &vs : &fs, nullptr);
            glCompileShader(shader);
            glGetShaderiv(shader, GL_COMPILE_STATUS, &ok);
            if (!ok)
                glGetShaderInfoLog(shader, sizeof(log), nullptr, log);
            glAttachShader(id, shader);
            glDeleteShader(shader);
            require(ok, log);
        }
        glLinkProgram(id);
        glGetProgramiv(id, GL_LINK_STATUS, &ok);
        if (!ok)
            glGetProgramInfoLog(id, sizeof(log), nullptr, log);
        require(ok, log);
        use();
    }
    void use() const { glUseProgram(id); }
    GLint loc(const char *name) const { return glGetUniformLocation(id, name); }
    void set(const char *name, int i) const { glUniform1i(loc(name), i); }
    void set(const char *name, float x) const { glUniform1f(loc(name), x); }
    void vec(const char *name, const float *p) const { glUniform3fv(loc(name), 1, p); }
    void mat(const char *name, const float *p) const { glUniformMatrix4fv(loc(name), 1, GL_TRUE, p); }
};

struct Texture {
    GLuint id = 0;
    GLenum target = GL_TEXTURE_2D;
    int w = 0, h = 0;
    ~Texture() {
        if (id)
            glDeleteTextures(1, &id);
    }

    void bind(int slot) const {
        glActiveTexture(GL_TEXTURE0 + slot);
        glBindTexture(target, id);
    }
    void allocate(int width, int height, GLenum format, bool mip = false, bool linear = true,
                  int layers = 0) {
        w = width;
        h = height;
        if (id)
            glDeleteTextures(1, &id);
        target = layers ? GL_TEXTURE_2D_ARRAY : GL_TEXTURE_2D;
        glGenTextures(1, &id);
        bind(0);
        const int levels = mip ? 1 + int(std::log2(std::max(w, h))) : 1;
        if (layers)
            glTexStorage3D(target, levels, format, w, h, layers);
        else
            glTexStorage2D(target, levels, format, w, h);
        glTexParameteri(target, GL_TEXTURE_MIN_FILTER,
                        mip      ? GL_LINEAR_MIPMAP_LINEAR
                        : linear ? GL_LINEAR
                                 : GL_NEAREST);
        glTexParameteri(target, GL_TEXTURE_MAG_FILTER, linear ? GL_LINEAR : GL_NEAREST);
        glTexParameteri(target, GL_TEXTURE_WRAP_S, GL_CLAMP_TO_EDGE);
        glTexParameteri(target, GL_TEXTURE_WRAP_T, GL_CLAMP_TO_EDGE);
        checkGL("texture allocation");
    }
};

struct Target {
    GLuint id = 0;
    int width = 0, height = 0;
    ~Target() {
        if (id)
            glDeleteFramebuffers(1, &id);
    }

    void use() const {
        glBindFramebuffer(GL_FRAMEBUFFER, id);
        glViewport(0, 0, width, height);
    }
    void attach(Texture *color, Texture *depth = nullptr, Texture *normal = nullptr) {
        Texture *size = color ? color : depth;
        width = size->w;
        height = size->h;
        glGenFramebuffers(1, &id);
        use();
        auto add = [](GLenum slot, Texture *tex) {
            if (tex)
                glFramebufferTexture2D(GL_FRAMEBUFFER, slot, GL_TEXTURE_2D, tex->id, 0);
        };
        add(GL_DEPTH_ATTACHMENT, depth);
        add(GL_COLOR_ATTACHMENT0, color);
        add(GL_COLOR_ATTACHMENT1, normal);
        const GLenum draw[] = {GL_COLOR_ATTACHMENT0, GL_COLOR_ATTACHMENT1};
        if (color)
            glDrawBuffers(normal ? 2 : 1, draw);
        else {
            glDrawBuffer(GL_NONE);
            glReadBuffer(GL_NONE);
        }
        require(glCheckFramebufferStatus(GL_FRAMEBUFFER) == GL_FRAMEBUFFER_COMPLETE,
                "incomplete framebuffer");
    }
};

struct LampMaps {
    GLuint texture = 0, framebuffer = 0;
    int capacity = 0;
    static constexpr int side = 512;
    ~LampMaps() {
        glDeleteTextures(1, &texture);
        glDeleteFramebuffers(1, &framebuffer);
    }
    void prepare(int count) {
        if (count <= capacity)
            return;
        capacity = count;
        if (!framebuffer)
            glGenFramebuffers(1, &framebuffer);
        if (texture)
            glDeleteTextures(1, &texture);
        glGenTextures(1, &texture);
        glBindTexture(GL_TEXTURE_CUBE_MAP_ARRAY, texture);
        glTexStorage3D(GL_TEXTURE_CUBE_MAP_ARRAY, 1, GL_DEPTH_COMPONENT24, side, side, count * 6);
        glTexParameteri(GL_TEXTURE_CUBE_MAP_ARRAY, GL_TEXTURE_MIN_FILTER, GL_LINEAR);
        glTexParameteri(GL_TEXTURE_CUBE_MAP_ARRAY, GL_TEXTURE_MAG_FILTER, GL_LINEAR);
        glTexParameteri(GL_TEXTURE_CUBE_MAP_ARRAY, GL_TEXTURE_COMPARE_MODE, GL_COMPARE_REF_TO_TEXTURE);
        glTexParameteri(GL_TEXTURE_CUBE_MAP_ARRAY, GL_TEXTURE_COMPARE_FUNC, GL_LEQUAL);
        glEnable(GL_TEXTURE_CUBE_MAP_SEAMLESS);
        checkGL("point shadow storage");
    }
    void face(int index, int face, const float *lamp, const Program &depth) {
        // OpenGL cube projection. Rows are horizontal, vertical and forward.
        static constexpr float axes[6][9] = {{0, 0, -1, 0, -1, 0, 1, 0, 0}, {0, 0, 1, 0, -1, 0, -1, 0, 0},
                                             {1, 0, 0, 0, 0, 1, 0, 1, 0},   {1, 0, 0, 0, 0, -1, 0, -1, 0},
                                             {1, 0, 0, 0, -1, 0, 0, 0, 1},  {-1, 0, 0, 0, -1, 0, 0, 0, -1}};
        float m[16]{};
        const float nearZ = .05f, farZ = lamp[3];
        require(farZ > nearZ, "shadowed lamp radius must exceed 0.05");
        for (int i = 0; i < 3; i++) {
            m[i] = axes[face][i];
            m[4 + i] = axes[face][3 + i];
            m[12 + i] = axes[face][6 + i];
            m[8 + i] = m[12 + i] * (farZ + nearZ) / (farZ - nearZ);
        }
        for (int row = 0; row < 16; row += 4)
            for (int i = 0; i < 3; i++)
                m[row + 3] -= lamp[i] * m[row + i];
        m[11] -= 2 * nearZ * farZ / (farZ - nearZ);
        depth.mat("vp", m);
        glBindFramebuffer(GL_FRAMEBUFFER, framebuffer);
        glFramebufferTextureLayer(GL_FRAMEBUFFER, GL_DEPTH_ATTACHMENT, texture, 0, index * 6 + face);
        glDrawBuffer(GL_NONE);
        glReadBuffer(GL_NONE);
        if (!face)
            require(glCheckFramebufferStatus(GL_FRAMEBUFFER) == GL_FRAMEBUFFER_COMPLETE,
                    "incomplete lamp depth map");
        glViewport(0, 0, side, side);
        glClear(GL_DEPTH_BUFFER_BIT);
    }
};

struct Mesh {
    GLuint vao = 0, buffers[2]{};
    int count = 0;
    bool rounded = false, casts = false;
    ~Mesh() {
        glDeleteBuffers(2, buffers);
        glDeleteVertexArrays(1, &vao);
    }
    void init(const float *vertices, int n) {
        count = n;
        glGenVertexArrays(1, &vao);
        glBindVertexArray(vao);
        glGenBuffers(2, buffers);
        glBindBuffer(GL_ARRAY_BUFFER, buffers[0]);
        glBufferData(GL_ARRAY_BUFFER, size_t(n) * 8 * sizeof(float), vertices, GL_STATIC_DRAW);
        for (int i = 0; i < 8; i++) {
            if (i == 3)
                glBindBuffer(GL_ARRAY_BUFFER, buffers[1]);
            int offset = i < 3 ? i * 3 : (i - 3) * 4;
            glVertexAttribPointer(i,
                                  i < 2    ? 3
                                  : i == 2 ? 2
                                           : 4,
                                  GL_FLOAT, GL_FALSE, (i < 3 ? 8 : 20) * sizeof(float),
                                  reinterpret_cast<void *>(offset * sizeof(float)));
            glEnableVertexAttribArray(i);
            if (i >= 3)
                glVertexAttribDivisor(i, 1);
        }
        checkGL("mesh");
    }
};
} // namespace

struct Device {
    LampMaps lampMaps;
    Program surface, depth, post;
    Texture shade, grain, tile, screen, brand, mirror, mirrorDepth, lit, geo, z, ao, hdr, finalColor;
    Texture materials, maps, opaqueColor, opaqueDepth;
    Texture ground, environment;
    Target contact;
    float diffuseSH[27]{};
    Target opaque;
    struct Flags {
        bool transmissive, planar;
    };
    std::vector<Flags> flags;
    Target shadowMap, reflected, scene, occlusion, composite, display;
    GLuint fullscreen = 0;
    std::vector<std::unique_ptr<Mesh>> meshes;
    bool dirty = false;
    int layerCount = 0;

    ~Device() {
        glUseProgram(0);
        glBindFramebuffer(GL_FRAMEBUFFER, 0);
        glDeleteVertexArrays(1, &fullscreen);
    }

    void init(int w, int h, int side, int layers, int tileSize, const char *vert, const char *frag,
              const char *effect) {
        require(w >= 2 && h >= 2 && side > 0 && layers > 0 && tileSize > 0, "invalid render dimensions");
        glPixelStorei(GL_PACK_ALIGNMENT, 1);
        glPixelStorei(GL_UNPACK_ALIGNMENT, 1);
        glGenVertexArrays(1, &fullscreen);
        depth.compile(vert, R"(#version 430 core
            flat in vec4 data;
            flat in vec4 paint;
            uniform bool localLamp;
            uniform sampler2D materials;
            void main(){
                if (localLamp && (paint.w==6. || paint.w==19.)) discard;
                if (texelFetch(materials,ivec2(1,int(data.z+.5)),0).r>0.) discard;
            })");
        depth.set("materials", 7);
        surface.compile(vert, frag);
        surface.set("shade", 0);
        surface.set("grain", 1);
        surface.set("tile", 2);
        surface.set("screen", 3);
        surface.set("brandTex", 4);
        surface.set("mirrorTex", 5);
        surface.set("materials", 7);
        surface.set("maps", 8);
        surface.set("opaqueColor", 9);
        surface.set("opaqueDepth", 10);
        surface.set("groundDepth", 11);
        surface.set("environmentMap", 12);
        surface.set("lampDepth", 13);
        glUniform2f(surface.loc("viewport"), float(w), float(h));
        post.compile(R"(#version 430 core
            out vec2 uv;
            void main() {
                uv=vec2((gl_VertexID<<1)&2,gl_VertexID&2);
                gl_Position=vec4(uv*2.-1.,0,1);
            })",
                     effect);
        post.set("surface", 0);
        post.set("normal", 1);
        post.set("zbuf", 2);
        post.set("aoMap", 3);
        post.set("hdrImage", 4);
        post.set("sunDepth", 6);
        post.set("lampDepth", 13);
        shade.allocate(side, side, GL_DEPTH_COMPONENT32F);
        glTexParameteri(GL_TEXTURE_2D, GL_TEXTURE_COMPARE_MODE, GL_COMPARE_REF_TO_TEXTURE);
        glTexParameteri(GL_TEXTURE_2D, GL_TEXTURE_COMPARE_FUNC, GL_LEQUAL);
        shadowMap.attach(nullptr, &shade);
        mirror.allocate(w / 2, h / 2, GL_RGBA16F, true);
        mirrorDepth.allocate(w / 2, h / 2, GL_DEPTH_COMPONENT24);
        reflected.attach(&mirror, &mirrorDepth);
        lit.allocate(w, h, GL_RGBA16F);
        geo.allocate(w, h, GL_RGBA8);
        z.allocate(w, h, GL_DEPTH_COMPONENT32F, false, false);
        scene.attach(&lit, &z, &geo);
        float none[16]{};
        upload(1, none, 1, 0, nullptr);
        ao.allocate(w / 2, h / 2, GL_RG16F, false, false);
        occlusion.attach(&ao);
        hdr.allocate(w, h, GL_RGBA16F, true);
        composite.attach(&hdr);
        finalColor.allocate(w, h, GL_RGB8);
        display.attach(&finalColor);
        layerCount = layers;
        tile.allocate(tileSize, tileSize, GL_RGBA8, true, true, layers);
        grain.allocate(256, 256, GL_R8, true);
        glTexParameteri(GL_TEXTURE_2D, GL_TEXTURE_WRAP_S, GL_REPEAT);
        glTexParameteri(GL_TEXTURE_2D, GL_TEXTURE_WRAP_T, GL_REPEAT);
        std::mt19937 rng(42);
        std::array<unsigned char, 65536> noise;
        for (auto &x : noise)
            x = static_cast<unsigned char>(rng());
        glTexSubImage2D(GL_TEXTURE_2D, 0, 0, 0, 256, 256, GL_RED, GL_UNSIGNED_BYTE, noise.data());
        glGenerateMipmap(GL_TEXTURE_2D);
        uint8_t blank[4]{};
        image(0, 1, 1, blank);
        image(1, 1, 1, blank);
        checkGL("pipeline setup");
    }

    void upload(int count, const float *rows, int size, int layers, const uint8_t *pixels) {
        require(count > 0 && rows && size > 0 && layers >= 0 && (!layers || pixels), "bad material table");
        materials.allocate(4, count, GL_RGBA32F, false, false);
        glTexSubImage2D(GL_TEXTURE_2D, 0, 0, 0, 4, count, GL_RGBA, GL_FLOAT, rows);
        flags.resize(count);
        for (int i = 0; i < count; ++i)
            flags[i] = {rows[16 * i + 4] > 0, rows[16 * i + 8] > 0};
        maps.allocate(size, size, GL_RGBA8, true, true, std::max(layers, 1));
        glTexParameteri(GL_TEXTURE_2D_ARRAY, GL_TEXTURE_WRAP_S, GL_REPEAT);
        glTexParameteri(GL_TEXTURE_2D_ARRAY, GL_TEXTURE_WRAP_T, GL_REPEAT);
        if (layers) {
            glTexSubImage3D(GL_TEXTURE_2D_ARRAY, 0, 0, 0, 0, size, size, layers, GL_RGBA, GL_UNSIGNED_BYTE,
                            pixels);
            glGenerateMipmap(GL_TEXTURE_2D_ARRAY);
        }
        checkGL("material upload");
    }

    void panorama(int w, int h, const float *pixels) {
        require(w > 0 && h > 0 && pixels && w == 2 * h, "invalid environment");
        environment.allocate(w, h, GL_RGB16F, true);
        glTexParameteri(GL_TEXTURE_2D, GL_TEXTURE_WRAP_S, GL_REPEAT);
        glTexSubImage2D(GL_TEXTURE_2D, 0, 0, 0, w, h, GL_RGB, GL_FLOAT, pixels);
        glGenerateMipmap(GL_TEXTURE_2D);
        checkGL("environment upload");
        // Project radiance onto the first three bands of real spherical harmonics.
        // Fold the normalized Lambertian convolution (1, 2/3, 1/4) into the coefficients.
        constexpr double pi = 3.141592653589793;
        double sum[27]{}, total = 0;
        for (int j = 0; j < h; ++j) {
            double lat = pi * ((j + .5) / h - .5), y = std::sin(lat), weight = std::cos(lat);
            for (int i = 0; i < w; ++i) {
                double lon = 2 * pi * ((i + .5) / w - .5), x = std::cos(lon) * weight,
                       z = std::sin(lon) * weight;
                double basis[] = {1.,
                                  2 * x,
                                  2 * y,
                                  2 * z,
                                  3.75 * x * y,
                                  3.75 * y * z,
                                  3.75 * z * x,
                                  .9375 * (x * x - z * z),
                                  .3125 * (3 * y * y - 1)};
                for (int k = 0; k < 27; ++k)
                    sum[k] += weight * basis[k / 3] * pixels[(j * w + i) * 3 + k % 3];
                total += weight;
            }
        }
        for (int k = 0; k < 27; ++k)
            diffuseSH[k] = float(sum[k] / total);
    }

    void image(int logo, int w, int h, const uint8_t *pixels) {
        require(pixels && w > 0 && h > 0, "invalid image");
        auto &t = logo ? brand : screen;
        if (w != t.w || h != t.h)
            t.allocate(w, h, logo ? GL_RGBA8 : GL_RGB8, true);
        t.bind(0);
        glTexSubImage2D(GL_TEXTURE_2D, 0, 0, 0, w, h, logo ? GL_RGBA : GL_RGB, GL_UNSIGNED_BYTE, pixels);
        glGenerateMipmap(GL_TEXTURE_2D);
        checkGL("image upload");
    }

    void draw(const Frame &f, const Options &options, const Batch *batches, int n, uint8_t *pixels);
};

void Device::draw(const Frame &f, const Options &o, const Batch *batches, int n, uint8_t *pixels) {
    require(pixels && n >= 0 && (!n || batches) && f.lampCount >= 0 && f.lampCount <= 10, "invalid frame");
    bool needsOpaque = false, needsMirror = false;
    // Upload each mesh's instance transforms once, then reuse them in all passes.
    for (int i = 0; i < n; ++i) {
        const auto &b = batches[i];
        require(b.mesh >= 0 && size_t(b.mesh) < meshes.size() && b.count > 0 && b.instances, "bad batch");
        for (int j = 0; j < b.count; ++j) {
            float row = b.instances[20 * j + 18];
            require(row >= 0 && row < flags.size() && row == std::floor(row), "invalid material row");
            auto material = flags[size_t(row)];
            needsOpaque |= material.transmissive;
            needsMirror |= material.planar;
        }
        glBindBuffer(GL_ARRAY_BUFFER, meshes[b.mesh]->buffers[1]);
        glBufferData(GL_ARRAY_BUFFER, size_t(b.count) * 20 * sizeof(float), b.instances, GL_STREAM_DRAW);
    }
    auto geometry = [&](const Program &prog, bool shadow) {
        for (int i = 0; i < n; ++i) {
            const Mesh &mesh = *meshes[batches[i].mesh];
            if (shadow && !mesh.casts)
                continue;
            glBindVertexArray(mesh.vao);
            prog.set("isbox", int(mesh.rounded));
            glDrawArraysInstanced(GL_TRIANGLES, 0, mesh.count, batches[i].count);
        }
    };
    if (needsOpaque && !opaque.id) {
        opaqueColor.allocate(lit.w, lit.h, GL_RGBA16F, true);
        opaqueDepth.allocate(lit.w, lit.h, GL_DEPTH_COMPONENT32F, false, false);
        opaque.attach(&opaqueColor, &opaqueDepth);
    }
    const int shadowed = o.lighting && o.shadows ? std::clamp(o.lampShadows, 0, f.lampCount) : 0;
    lampMaps.prepare(shadowed);
    const bool contacts = o.shadows && o.groundContact > 0 && f.shadowWidth > 0;
    if (contacts && !contact.id) {
        int side = std::min(shade.w, 2048);
        ground.allocate(side, side, GL_DEPTH_COMPONENT24, false, false);
        contact.attach(nullptr, &ground);
    }
    materials.bind(7);
    maps.bind(8);
    glEnable(GL_DEPTH_TEST);
    glDisable(GL_BLEND);
    glDisable(GL_CULL_FACE);
    glClearColor(0, 0, 0, 0);
    if (o.shadows) {
        shadowMap.use();
        glClear(GL_DEPTH_BUFFER_BIT);
        depth.use();
        depth.set("localLamp", 0);
        depth.mat("vp", f.lightVP);
        geometry(depth, true);
        if (contacts) {
            // Orthographic view from just above the ground, looking up. The
            // nearest surface records the clearance above each XZ position.
            float s = 2.f / f.shadowWidth;
            float up[] = {s, 0, 0, -s * f.groundCenter[0],  0, 0, s, -s * f.groundCenter[1],
                          0, 1, 0, -1.f - o.planeY - .008f, 0, 0, 0, 1};
            contact.use();
            glClear(GL_DEPTH_BUFFER_BIT);
            depth.mat("vp", up);
            geometry(depth, true);
        }
        depth.set("localLamp", 1);
        for (int i = 0; i < shadowed; ++i) {
            for (int j = 0; j < 6; ++j) {
                lampMaps.face(i, j, f.lamps + 8 * i, depth);
                geometry(depth, true);
            }
        }
    }
    glActiveTexture(GL_TEXTURE13);
    glBindTexture(GL_TEXTURE_CUBE_MAP_ARRAY, lampMaps.texture);
    surface.use();
    surface.set("shadowCount", shadowed);
    surface.set("ambientPower", o.ambientPower);
    surface.set("emissivePower", o.emissivePower);
    shade.bind(0);
    grain.bind(1);
    tile.bind(2);
    screen.bind(3);
    brand.bind(4);
    if (dirty) {
        tile.bind(2);
        glGenerateMipmap(GL_TEXTURE_2D_ARRAY);
        dirty = false;
    }
    surface.mat("lightVP", f.lightVP);
    surface.vec("sun", f.sun);
    surface.vec("ambient", f.ambient);
    surface.vec("directColor", f.key);
    surface.vec("fog", f.fog);
    surface.set("shadowPix", f.shadowWidth / shade.w);
    surface.set("atmosphere", f.atmosphere);
    surface.set("videoFlux", f.videoFlux);
    surface.set("indoors", f.indoors);
    surface.set("afterDark", f.afterDark);
    surface.set("lampcount", f.lampCount);
    glUniform4fv(surface.loc("lamps"), f.lampCount * 2, f.lamps);
    surface.set("lighting", o.lighting);
    surface.set("textures", o.textures);
    surface.set("fillStrength", o.fill);
    ground.bind(11);
    surface.set("groundContact", contacts ? o.groundContact : 0.f);
    glUniform3f(surface.loc("groundArea"), f.groundCenter[0], f.groundCenter[1], f.shadowWidth);
    environment.bind(12);
    surface.set("environmentStrength", environment.id ? o.environmentStrength : 0.f);
    surface.set("environmentRotation", o.environmentRotation * .01745329252f);
    glUniform3fv(surface.loc("diffuseSH"), 9, diffuseSH);
    surface.set("timeSeconds", f.timeSeconds);
    surface.set("shadows", o.shadows);
    surface.set("shadowSoftness", o.shadowSoftness);
    surface.set("reflections", o.reflections);
    surface.set("reflectionStrength", o.reflectionStrength);
    surface.set("planeY", o.planeY);
    surface.set("opaquePass", 0);
    grain.bind(9);
    grain.bind(10);
    if (o.reflections && needsMirror) {
        // V' = V * reflection about y=planeY. No vertical image flip is necessary.
        float mirrored[16], eye[] = {f.cam[0], 2 * o.planeY - f.cam[1], f.cam[2]};
        for (int i = 0; i < 16; i += 4) {
            mirrored[i] = f.vp[i];
            mirrored[i + 1] = -f.vp[i + 1];
            mirrored[i + 2] = f.vp[i + 2];
            mirrored[i + 3] = f.vp[i + 3] + 2 * o.planeY * f.vp[i + 1];
        }
        grain.bind(5); // detach the mirror sampler while drawing into it
        reflected.use();
        glClear(GL_COLOR_BUFFER_BIT | GL_DEPTH_BUFFER_BIT);
        surface.set("mirrorPass", 1);
        surface.mat("vp", mirrored);
        surface.vec("cam", eye);
        geometry(surface, false);
        mirror.bind(5);
        glGenerateMipmap(GL_TEXTURE_2D);
    }
    surface.set("mirrorPass", 0);
    surface.mat("vp", f.vp);
    surface.vec("cam", f.cam);
    if (needsOpaque) {
        opaque.use();
        glClear(GL_COLOR_BUFFER_BIT | GL_DEPTH_BUFFER_BIT);
        surface.set("opaquePass", 1);
        geometry(surface, false);
        surface.set("opaquePass", 0);
        opaqueColor.bind(9);
        opaqueDepth.bind(10);
        opaqueColor.bind(9);
        glGenerateMipmap(GL_TEXTURE_2D);
    }
    scene.use();
    glClear(GL_COLOR_BUFFER_BIT | GL_DEPTH_BUFFER_BIT);
    geometry(surface, false);
    checkGL("geometry passes");

    glDisable(GL_DEPTH_TEST);
    glBindVertexArray(fullscreen);
    post.use();
    post.set("filmic", o.filmic);
    post.set("lampScattering", o.lampScattering);
    post.set("shadowCount", shadowed);
    glUniform4fv(post.loc("lamps"), f.lampCount * 2, f.lamps);
    lit.bind(0);
    geo.bind(1);
    z.bind(2);
    shade.bind(6);
    post.mat("lightVP", f.lightVP);
    post.vec("cam", f.cam);
    post.vec("sunColor", f.key);
    post.set("scattering", o.shadows && o.lighting ? o.scattering : 0.f);
    post.set("warmth", o.warmth);
    post.set("nearZ", f.nearZ);
    post.set("farZ", f.farZ);
    glUniformMatrix3fv(post.loc("vrot"), 1, GL_TRUE, f.vrot);
    glUniform2fv(post.loc("ft"), 1, f.ft);
    post.vec("skyLight", f.sky);
    post.vec("skyHigh", f.high);
    post.vec("sun", f.sun);
    post.set("grade", f.grade);
    post.set("ambientStrength", f.aoStrength);
    post.set("hasAO", o.ao);
    post.set("bloom", o.bloom);
    post.set("dof", o.dof);
    post.set("tonemap", o.tonemap);
    post.set("exposure", o.exposure);
    post.set("bloomStrength", o.bloomStrength);
    post.set("focusDistance", o.focusDistance);
    post.set("aperture", o.aperture);
    auto pass = [&](const Target &target, int index) {
        target.use();
        post.set("passIdx", index);
        glDrawArrays(GL_TRIANGLES, 0, 3);
    };
    if (o.ao)
        pass(occlusion, 0);
    ao.bind(3);
    pass(composite, 1);
    hdr.bind(4);
    if (o.bloom || o.dof)
        glGenerateMipmap(GL_TEXTURE_2D);
    pass(display, 2);
    glReadPixels(0, 0, display.width, display.height, GL_RGB, GL_UNSIGNED_BYTE, pixels);
    checkGL("post-processing");
}

API const char *av_error() { return lastError.c_str(); }
API int av_abi() { return 1; }
API Device *av_open(int w, int h, int side, int layers, int tileSize, const char *vs, const char *fs,
                    const char *post) {
    try {
        require(gladLoaderLoadGL() >= GLAD_MAKE_VERSION(4, 3), "OpenGL 4.3 context required");
        while (glGetError() != GL_NO_ERROR) {
        }
        auto device = std::make_unique<Device>();
        device->init(w, h, side, layers, tileSize, vs, fs, post);
        return device.release();
    } catch (const std::exception &e) {
        lastError = e.what();
        return nullptr;
    }
}
API void av_close(Device *d) { delete d; }
#define AV_FAILED                                                                                            \
    catch (const std::exception &e) {                                                                        \
        lastError = e.what();                                                                                \
        return -1;                                                                                           \
    }
API int av_mesh(Device *d, const float *vertices, int count, int rounded, int castsShadow) {
    try {
        require(vertices && count > 0 && count % 3 == 0, "mesh must contain complete triangles");
        auto m = std::make_unique<Mesh>();
        m->init(vertices, count);
        m->rounded = rounded != 0;
        m->casts = castsShadow != 0;
        d->meshes.push_back(std::move(m));
        return int(d->meshes.size()) - 1;
    }
    AV_FAILED
}
API int av_tile(Device *d, int idx, const uint8_t *rgba) {
    try {
        require(idx >= 0 && idx < d->layerCount && rgba, "texture layer out of range");
        d->tile.bind(2);
        glTexSubImage3D(GL_TEXTURE_2D_ARRAY, 0, 0, 0, idx, d->tile.w, d->tile.h, 1, GL_RGBA, GL_UNSIGNED_BYTE,
                        rgba);
        checkGL("tile upload");
        d->dirty = true;
        return 0;
    }
    AV_FAILED
}
API int av_image(Device *d, int logo, int w, int h, const uint8_t *pixels) {
    try {
        d->image(logo, w, h, pixels);
        return 0;
    }
    AV_FAILED
}
API int av_environment(Device *d, int w, int h, const float *pixels) {
    try {
        d->panorama(w, h, pixels);
        return 0;
    }
    AV_FAILED
}
API int av_materials(Device *d, int count, const float *rows, int size, int layers, const uint8_t *maps) {
    try {
        d->upload(count, rows, size, layers, maps);
        return 0;
    }
    AV_FAILED
}
API int av_draw(Device *d, const Frame *f, const Options *o, const Batch *b, int n, uint8_t *rgb) {
    try {
        d->draw(*f, *o, b, n, rgb);
        return 0;
    }
    AV_FAILED
}
