"""Offscreen rasterizer. Supersampled edges, PCF shadows, SSAO and a live video material."""

import os
import moderngl as gl
import cv2 as cv
from stage import *


from engine.camera import METER, look, proj, project, shadow, write


class Projector:
    def texture(self, wh, c=4, mode="f1"):
        t = self.ctx.texture(wh, c, dtype=mode)
        t.repeat_x = t.repeat_y = False
        return t

    def __init__(self, width=540, height=960, ss=1, shadowmap=None, ao=True, logo=None):
        self.width, self.height = width, height
        self.size = w, h = round(width * ss), round(height * ss)
        self.ss = ss
        self.ctx = c = gl.create_standalone_context(require=430)
        self.sides = shadowmap if shadowmap else (4096 if w >= 720 else 2048)
        self.ao = ao
        self.glsl = (D / "stage.vert").read_text("utf8")
        self.reg = c.program(vertex_shader=self.glsl, fragment_shader=(D / "surface.frag").read_text("utf8"))
        self.dep = c.program(vertex_shader=self.glsl, fragment_shader="#version 430\nvoid main(){}")
        self.post = c.program(
            vertex_shader="#version 430\nout vec2 uv;void main(){uv=vec2((gl_VertexID<<1)&2,gl_VertexID&2);gl_Position=vec4(uv*2.-1.,0,1);}",
            fragment_shader=(D / "post.frag").read_text("utf8"),
        )
        self.tri = c.vertex_array(self.post, [])
        self.smap = c.depth_texture((self.sides, self.sides))
        self.smap.compare_func = "<="
        self.smap.repeat_x = self.smap.repeat_y = False
        self.ds = c.framebuffer(depth_attachment=self.smap)
        self.surface = self.texture(self.size, 4, "f2")
        self.norm = self.texture(self.size)
        self.depth = c.depth_texture(self.size)
        self.depth.compare_func = ""
        self.depth.repeat_x = self.depth.repeat_y = False
        self.depth.filter = (gl.NEAREST, gl.NEAREST)
        self.fbo = c.framebuffer([self.surface, self.norm], self.depth)
        self.aoTex = self.texture((w // 2, h // 2), 2, "f2")
        self.afbo = c.framebuffer([self.aoTex])
        self.final = c.framebuffer([self.texture(self.size, 3)])
        self.noise = c.texture(
            (256, 256), 1, np.random.default_rng(42).integers(0, 256, (256, 256), dtype="u1").tobytes()
        )
        self.noise.build_mipmaps()
        self.tile_limit = 320
        self.array = c.texture_array((512, 512, self.tile_limit), 4)
        self.array.repeat_x = self.array.repeat_y = False
        from PIL import Image

        im = Image.open(logo).convert("RGBA") if logo else Image.new("RGBA", (8, 8))
        logo = np.asarray(im.convert("RGBa"), dtype=np.uint8)
        self.brand = c.texture(im.size, 4, np.ascontiguousarray(logo[::-1]))
        self.brand.repeat_x = self.brand.repeat_y = False
        self.brand.build_mipmaps()
        self.brand.anisotropy = 8.0
        self.array.anisotropy = 12.0
        self.reg["brandTex"] = 8
        self.brand.use(8)
        self.known = {}
        self.video = self.texture((4, 4), 3)
        self.objs = {}
        self.reg["shade"] = 0
        self.reg["grain"] = 1
        self.reg["tile"] = 2
        self.reg["screen"] = 3
        self.post["surface"] = 4
        self.post["normal"] = 5
        self.post["zbuf"] = 6
        self.post["aoMap"] = 7
        self.post["nearZ"] = 0.075
        self.post["farZ"] = 470.0
        self.post["hasAO"] = int(ao)
        self.smap.use(0)
        self.noise.use(1)
        self.array.use(2)
        self.video.use(3)
        cv.setNumThreads(5)

    def bake(self, world):
        buckets = []
        c = self.ctx
        for k, raw in world.parts.items():
            count = len(raw)
            if count == 0:
                continue
            if k not in self.objs:
                vb = c.buffer(G[k])
                ib = c.buffer(reserve=round(max(raw.nbytes * 1.25, 16384)))
                rd = c.vertex_array(
                    self.reg,
                    [
                        (vb, "3f 3f 2f", "pt", "nr", "uv0"),
                        (ib, "4f 4f 4f 4f 4f/i", "m0", "m1", "m2", "base", "attr"),
                    ],
                )
                sd = c.vertex_array(
                    self.dep,
                    [(vb, "3f 3f 8x", "pt", "nr"), (ib, "4f 4f 4f 16x 4f/i", "m0", "m1", "m2", "attr")],
                )
                self.objs[k] = (vb, ib, rd, sd)
            vb, ib, rd, sd = self.objs[k]
            if raw.nbytes > ib.size:
                ib.orphan(round(raw.nbytes * 1.6))
            ib.write(np.ascontiguousarray(raw))
            buckets.append((k in ("soft", "bevel"), k, rd, sd, count))
        change = False
        for name, tex in tiles.pics.items():
            if name not in self.known:
                if tiles.id(name) >= self.tile_limit:
                    raise ValueError("Exceeded the allocated texture array")
                self.array.write(tex, (0, 0, tiles.id(name), 512, 512, 1))
                self.known[name] = 1
                change = True
        if change:
            self.array.build_mipmaps(max_level=7)
        return buckets

    def feed(self, rgb):
        if rgb is None:
            return
        size = rgb.shape[1], rgb.shape[0]
        if self.video.size != size:
            self.video.release()
            self.video = self.texture(size, 3)
        self.video.write(np.ascontiguousarray(rgb[::-1]))
        self.video.build_mipmaps(max_level=5)

    def render(self, w, video=None):
        if w.raw or w.groups:
            w.finish()
        c = self.ctx
        reg = self.reg
        dep = self.dep
        post = self.post
        self.feed(video)
        objs = self.bake(w)
        lightvp = write(shadow(w))
        sun = unit(v(*w.sun))
        self.ds.use()
        self.ds.clear(depth=1)
        c.enable_only(gl.DEPTH_TEST)
        dep["vp"].write(lightvp)
        for box, k, _, sd, n in objs:
            if k == "tile":
                continue
            dep["isbox"] = box
            sd.render(instances=n)
        self.fbo.use()
        self.fbo.clear(0.1, 0.1, 0.1, 0.0, depth=1.0)
        self.smap.use(0)
        self.noise.use(1)
        self.array.use(2)
        self.video.use(3)
        self.brand.use(8)
        view = look(w.eye, w.aim, roll=w.roll)
        pp = proj(w.fov, self.width / self.height)
        reg["vp"].write(write(pp @ view))
        reg["lightVP"].write(lightvp)
        reg["shadowPix"] = w.shadow[3] / self.sides
        reg["sun"] = tuple(sun)
        reg["cam"] = tuple(w.eye)
        ambient, key, fog, atmos, sky, high, grade, ao = METER[w.hue]
        if "dusk" in w.meta:
            t = w.meta["dusk"]
            destination = METER["late"]
            ambient, key, fog, atmos, sky, high, grade, ao = [
                lerp(a, b, t) if isinstance(a, tuple) else mix(a, b, t)
                for a, b in zip(METER["sun"], destination)
            ]
        reg["ambient"] = ambient
        reg["directColor"] = key
        reg["fog"] = fog
        reg["atmosphere"] = atmos
        reg["indoors"] = w.hue in ("room", "night")
        reg["afterDark"] = w.hue in ("late", "night")
        reg["videoFlux"] = float(w.meta.get("videoFlux", 1))
        lights = np.zeros((20, 4), "f4")
        for i, (p, r) in enumerate(w.lights[:10]):
            lights[i * 2] = p
            lights[i * 2 + 1] = r
        reg["lampcount"] = min(len(w.lights), 10)
        reg["lamps"].write(lights)
        for box, k, rd, _, n in objs:
            reg["isbox"] = box
            rd.render(instances=n)
        c.disable(gl.DEPTH_TEST)
        self.surface.use(4)
        self.norm.use(5)
        self.depth.use(6)
        post["vrot"].write(write(view[:3, :3]))
        post["ft"] = (1 / pp[0, 0], 1 / pp[1, 1])
        post["skyLight"] = sky
        post["skyHigh"] = high
        post["sun"] = tuple(sun)
        post["grade"] = grade
        post["ambientStrength"] = ao
        if self.ao:
            self.afbo.use()
            post["passIdx"] = 0
            self.tri.render(vertices=3)
        self.aoTex.use(7)
        self.final.use()
        post["passIdx"] = 1
        self.tri.render(vertices=3)
        a = np.frombuffer(self.final.read(components=3, alignment=1), np.uint8).reshape(
            self.size[1], self.size[0], 3
        )[::-1]
        if self.ss != 1:
            a = cv.resize(
                a, (self.width, self.height), interpolation=cv.INTER_AREA if self.ss > 1 else cv.INTER_CUBIC
            )
        return np.ascontiguousarray(a)
