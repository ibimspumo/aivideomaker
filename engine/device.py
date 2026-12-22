"""Thin binding to renderer.h. No imported scene or format modules."""

import ctypes as c
import os
from pathlib import Path

import moderngl
import numpy as np

HERE = Path(__file__).resolve().parent
LIB = HERE.parent / "output/native" / ("renderer.dll" if os.name == "nt" else "renderer.so")
I, F, P = c.c_int, c.c_float, c.c_void_p


class Frame(c.Structure):
    _fields_ = [
        ("vp", F * 16),
        ("lightVP", F * 16),
        ("vrot", F * 9),
        ("ft", F * 2),
        *[(k, F * 3) for k in ("cam", "sun", "ambient", "key", "fog", "sky", "high")],
        *[(k, F) for k in ("atmosphere", "grade", "aoStrength", "shadowWidth", "videoFlux", "nearZ", "farZ")],
        ("lamps", F * 80),
        ("lampCount", I),
        ("indoors", I),
        ("afterDark", I),
        ("timeSeconds", F),
        ("groundCenter", F * 2),
    ]


class Options(c.Structure):
    _fields_ = (
        [(k, I) for k in ("lighting", "shadows", "textures", "reflections", "ao", "bloom", "dof", "tonemap")]
        + [
            (k, F)
            for k in (
                "reflection_strength",
                "shadow_softness",
                "plane_y",
                "exposure",
                "bloom_strength",
                "focus_distance",
                "aperture",
                "fill",
                "scattering",
                "warmth",
                "ground_contact",
                "environment_strength",
                "environment_rotation",
            )
        ]
        + [(k, F) for k in ("ambient_power", "emissive_power", "lamp_scattering")]
        + [("lamp_shadows", I), ("filmic", I)]
    )


class Batch(c.Structure):
    _fields_ = [("mesh", I), ("count", I), ("instances", P)]


def library():
    if not LIB.is_file():
        raise RuntimeError("Run 'uv run --locked python engine/build.py' first.")
    lib = c.CDLL(str(LIB))
    if not hasattr(lib, "av_abi") or lib.av_abi() != 1:
        raise RuntimeError("Renderer ABI mismatch. Rebuild with uv run --locked python engine/build.py")
    lib.av_error.restype = c.c_char_p
    lib.av_open.argtypes = [I] * 5 + [c.c_char_p] * 3
    lib.av_open.restype = P
    lib.av_close.argtypes = [P]
    lib.av_close.restype = None
    lib.av_mesh.argtypes = [P, P, I, I, I]
    lib.av_tile.argtypes = [P, I, P]
    lib.av_materials.argtypes = [P, I, P, I, I, P]
    lib.av_image.argtypes = [P, I, I, I, P]
    lib.av_environment.argtypes = [P, I, I, P]
    lib.av_draw.argtypes = [P, c.POINTER(Frame), c.POINTER(Options), c.POINTER(Batch), I, P]
    return lib


class Device:
    def __init__(self, width, height, shadow_size, layers=320, tile_size=512, *, ink=False):
        self.lib = library()
        shaders = [
            (HERE / "shaders" / name).read_bytes() for name in ("mesh.vert", "surface.frag", "post.frag")
        ]
        if ink:
            shaders[-1] = shaders[-1].replace(
                b"#version 430 core", b"#version 430 core\n#define INK_OUTLINES", 1
            )
        self.tile_size = tile_size
        self.rgb = np.empty((height, width, 3), np.uint8)
        self.ctx = moderngl.create_standalone_context(require=430)
        self.handle = self.lib.av_open(width, height, shadow_size, layers, tile_size, *shaders)
        if not self.handle:
            self.ctx.release()
            raise RuntimeError(self.lib.av_error().decode(errors="replace"))

    def check(self, code):
        if code < 0:
            raise RuntimeError(self.lib.av_error().decode(errors="replace"))
        return code

    def mesh(self, vertices, rounded=False, casts=True):
        v = np.ascontiguousarray(vertices, dtype=np.float32)
        if v.ndim != 2 or v.shape[1] != 8:
            raise ValueError("Expected position, normal, UV per vertex")
        return self.check(self.lib.av_mesh(self.handle, v.ctypes.data, len(v), rounded, casts))

    def tile(self, index, rgba):
        pixels = np.ascontiguousarray(rgba, dtype=np.uint8)
        if pixels.shape != (self.tile_size, self.tile_size, 4):
            raise ValueError("Mismatched texture layer")
        self.check(self.lib.av_tile(self.handle, index, pixels.ctypes.data))

    def materials(self, table, layers):
        table = np.ascontiguousarray(table, dtype=np.float32)
        layers = np.ascontiguousarray(layers, dtype=np.uint8)
        if (
            table.ndim != 2
            or table.shape[1] != 16
            or layers.ndim != 4
            or layers.shape[1] != layers.shape[2]
            or layers.shape[3] != 4
        ):
            raise ValueError("Invalid material buffer dimensions")
        self.check(
            self.lib.av_materials(
                self.handle, len(table), table.ctypes.data, layers.shape[1], len(layers), layers.ctypes.data
            )
        )

    def environment(self, path):
        import cv2

        image = cv2.imread(str(path), cv2.IMREAD_UNCHANGED)
        if image is None or image.ndim != 3 or image.shape[2] != 3 or image.shape[1] != 2 * image.shape[0]:
            raise ValueError("Expected a readable RGB equirectangular panorama with aspect ratio 2:1")
        pixels = np.ascontiguousarray(image[:, :, ::-1], dtype=np.float32)
        if image.dtype in (np.uint8, np.uint16):
            pixels /= np.iinfo(image.dtype).max
            pixels = np.where(pixels <= 0.04045, pixels / 12.92, ((pixels + 0.055) / 1.055) ** 2.4)
        self.environment_rgb(pixels)

    def environment_rgb(self, rgb):
        """Set a linear, top-down RGB panorama, e.g. a procedural studio rig."""
        pixels = np.array(rgb[::-1], dtype=np.float32, order="C", copy=True)
        if pixels.ndim != 3 or pixels.shape[2] != 3 or pixels.shape[1] != 2 * pixels.shape[0]:
            raise ValueError("Expected RGB equirectangular panorama with aspect ratio 2:1")
        if not np.isfinite(pixels).all():
            raise ValueError("Non-finite radiance in environment")
        np.clip(pixels, 0, 65504, out=pixels)
        self.check(self.lib.av_environment(self.handle, pixels.shape[1], pixels.shape[0], pixels.ctypes.data))

    def image(self, rgb, logo=False):
        pixels = np.ascontiguousarray(rgb[::-1], dtype=np.uint8)
        if pixels.ndim != 3 or pixels.shape[2] != (4 if logo else 3):
            raise ValueError("Expected RGB screen or premultiplied RGBA logo")
        self.check(self.lib.av_image(self.handle, logo, pixels.shape[1], pixels.shape[0], pixels.ctypes.data))

    def draw(self, frame, look, instances):
        opts = Options(*(getattr(look, key) for key, _ in Options._fields_))
        batches = (Batch * len(instances))()
        keep = []
        for i, (mesh, raw) in enumerate(instances.items()):
            arr = np.ascontiguousarray(raw, dtype=np.float32)
            if arr.ndim != 2 or arr.shape[1] != 20:
                raise ValueError("Instance data must have shape (N,20)")
            keep.append(arr)
            batches[i] = Batch(mesh, len(arr), arr.ctypes.data)
        self.check(
            self.lib.av_draw(
                self.handle, c.byref(frame), c.byref(opts), batches, len(batches), self.rgb.ctypes.data
            )
        )
        return self.rgb[::-1].copy()

    def close(self):
        if self.handle:
            self.lib.av_close(self.handle)
            self.handle = None
            self.ctx.release()
