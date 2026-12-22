// Six rigid parts, row-major 4x4 matrices. +Y up, +Z forward.
#include <cmath>

struct Matrix { float m[16]; };
constexpr double pi = 3.14159265358979323846;

static Matrix operator*(const Matrix& a, const Matrix& b) {
    Matrix c{};
    for (int i=0; i<4; ++i)
        for (int j=0; j<4; ++j)
            for (int k=0; k<4; ++k)
                c.m[i*4+j] += a.m[i*4+k] * b.m[k*4+j];
    return c;
}

static Matrix local(double x, double y, double z, double rx=0, double ry=0, double rz=0) {
    const double a = rx*pi/180, b = ry*pi/180, c = rz*pi/180;
    const double X = std::cos(a), Y = std::cos(b), Z = std::cos(c);
    const double A = std::sin(a), B = std::sin(b), C = std::sin(c);
    const double rows[] = {
        Y*Z+B*A*C, -Y*C+B*A*Z, B*X, x,
        X*C, X*Z, -A, y,
        -B*Z+Y*A*C, B*C+Y*A*Z, Y*X, z,
        0,0,0,1
    };
    Matrix result;
    for (int i=0; i<16; ++i) result.m[i] = static_cast<float>(rows[i]);
    return result;
}

#ifdef _WIN32
#define EXPORT __declspec(dllexport)
#else
#define EXPORT
#endif

// Output slots match outfit, head, left/right sleeve, left/right pants.
extern "C" EXPORT void run_pose(double frame, double distance, double lean, Matrix* out) {
    const double phase = distance*pi/5.73;
    const double step = std::sin(phase), wave = std::cos(phase);
    const double sway = std::sin(2*pi*(frame/30)*.71+1.6);
    const double height = .06 + .075*std::abs(step) + .146*step*step;
    const Matrix hip = local(0,height,0) * local(0,2+.013*sway,0);
    const Matrix trunk = hip * local(0,0,0,lean+2.7*std::abs(step)+.56*sway,9*step,3.1*step);
    out[0] = trunk * local(0,1,0);
    out[1] = trunk * local(0,2.025,0,-.88*lean-.75*sway,-7.5*step+1.21*sway,-.95*step)
                   * local(0,.62,0);
    for (int j=0; j<2; ++j) {
        const int side = 2*j-1;
        out[2+j] = trunk * local(1.502*side,1.831,0,-.4*lean+side*step*62,
                                 side*(-3+14*step),side*(7+3*wave));
        out[4+j] = hip * local(.505*side,0,0,-side*step*52,side*3,side*2);
    }
}
