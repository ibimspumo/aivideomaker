#pragma once
#include <cstdint>
#ifdef _WIN32
#define API extern "C" __declspec(dllexport)
#else
#define API extern "C" __attribute__((visibility("default")))
#endif

// The caller owns a current, dedicated OpenGL 4.3 context and all input
// buffers. Matrices are row-major. Images start at the lower left.
struct Frame {
    float vp[16], lightVP[16], vrot[9], ft[2], cam[3], sun[3];
    float ambient[3], key[3], fog[3], sky[3], high[3];
    float atmosphere, grade, aoStrength, shadowWidth, videoFlux, nearZ, farZ;
    float lamps[80]; // up to ten position/range + sRGB color/energy pairs
    int lampCount, indoors, afterDark;
    float timeSeconds, groundCenter[2];
};
struct Options {
    int lighting, shadows, textures, reflections, ao, bloom, dof, tonemap;
    float reflectionStrength, shadowSoftness, planeY, exposure, bloomStrength, focusDistance, aperture, fill;
    float scattering, warmth, groundContact, environmentStrength, environmentRotation;
    float ambientPower, emissivePower, lampScattering;
    int lampShadows, filmic;
};
struct Batch {
    int mesh, count;
    const float *instances; // 3x4 transform, RGB + channel, radius + texture layer + material row + reserved
};
struct Device;
API const char *av_error();
API int av_abi();
API Device *av_open(int width, int height, int shadowSize, int layers, int tileSize, const char *vertex,
                    const char *fragment, const char *post);
API void av_close(Device *);
API int av_mesh(Device *, const float *vertices, int count, int rounded, int castsShadow);
API int av_tile(Device *, int index, const uint8_t *rgba);
API int av_materials(Device *, int count, const float *rows, int size, int layers, const uint8_t *maps);
API int av_image(Device *, int logo, int w, int h, const uint8_t *pixels);
API int av_environment(Device *, int w, int h, const float *linearRGB);
API int av_draw(Device *, const Frame *, const Options *, const Batch *, int count, uint8_t *rgb);
