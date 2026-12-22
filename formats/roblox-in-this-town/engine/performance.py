"""Seekable action and facial tracks. All times are source ticks at 30 Hz."""

from functools import partial
from math import cos, isfinite, pi, radians, sin

import numpy as np
from cast import CUSTOM, PEOPLE, actor, cat
from stage import World, sm
from street import rail, running_pose, setstreet

ACTIONS = ("idle", "walk", "run", "brake", "jump", "wave", "point", "shrug", "nod", "recoil", "cheer")
FACES = [
    "smile",
    "laugh",
    "grin",
    "pleased",
    "shout",
    "angry",
    "baffled",
    "gasp",
    "proud",
    "wink",
    "side",
    "grump",
    "deadpan",
    "tired",
    "evil",
    "snore",
    "think",
    "sad",
    "frown",
    "huh",
    "sweat",
    "stare",
    "ooh",
    "smug",
]
CAT_FACES = ("happy", "stun", "locked", "wink", "closed")
SETS = ("street", "plaza", "room", "night", "stage")
ROLES = (*CUSTOM, *range(len(PEOPLE)))
CATALOG = {"models": ROLES, "actions": ACTIONS, "faces": FACES, "sets": SETS, "kevin": CAT_FACES}
ZERO = (0, 0, 0)
REST = np.array([ZERO, ZERO, (-7, 0, -4), (-7, 0, 4), ZERO, ZERO], dtype=float)


def numbers(values):
    return all(type(x) in (float, int) and isfinite(x) for x in values)


def validate(spec):
    if spec.keys() - {"set", "actors", "camera", "hue"}:
        raise ValueError(f"Unknown scene fields: {spec.keys() - {'set', 'actors', 'camera', 'hue'}}")
    if spec.get("set", "street") not in SETS or not spec.get("actors"):
        raise ValueError("Choose a set and at least one actor")
    if spec.get("hue", "sun") not in ("sun", "late", "dawn", "room", "night"):
        raise ValueError("Unknown lighting palette")
    keys = spec.get("camera", [])
    for i, k in enumerate(keys):
        if (
            len(k) != 8
            or not numbers(k)
            or not 1 < k[-1] < 179
            or k[1:4] == k[4:7]
            or (i and k[0] <= keys[i - 1][0])
        ):
            raise ValueError(f"Invalid camera key {k}")
    for a in spec["actors"]:
        extra = a.keys() - {"model", "at", "yaw", "scale", "actions", "face", "look", "speak", "blink", "paw"}
        if extra:
            raise ValueError(f"Unknown actor fields: {extra}")
        model = a["model"]
        kevin = model == "kevin"
        if not kevin and not (type(model) in (str, int) and model in ROLES):
            raise ValueError(f"Unknown model {model!r}")
        if (kevin and (a.get("actions") or a.get("speak"))) or (not kevin and a.get("paw")):
            raise ValueError("Kevin has his own rig with paw, face, blink and look")
        at = a.get("at", ZERO)
        if len(at) != 3 or not numbers([*at, a.get("yaw", 0), a.get("scale", 1)]) or a.get("scale", 1) <= 0:
            raise ValueError("Check at, yaw and scale")
        for name, duration, *params in a.get("actions", []):
            limit = {"jump": 2, "walk": 1, "run": 1, "brake": 1}.get(name, 0)
            if (
                name not in ACTIONS
                or type(duration) is not int
                or duration <= 0
                or len(params) > limit
                or not numbers(params)
                or any(v < 0 for v in params)
            ):
                raise ValueError(f"Invalid action: {name} {duration} {params}")
        for field, width in (("face", 2), ("look", 4), ("blink", 2), ("speak", 2), ("paw", 2)):
            last = -1
            for key in a.get(field, []):
                if (
                    len(key) != width
                    or not numbers(key[:1] if field == "face" else key)
                    or key[0] < 0
                    or key[0] <= last
                ):
                    raise ValueError(f"Invalid {field} key {key}")
                if field == "face" and key[1] not in (CAT_FACES if kevin else FACES):
                    raise ValueError(f"Unknown expression {key[1]}")
                if field in ("blink", "speak", "paw") and key[1] <= key[0]:
                    raise ValueError(f"Invalid {field} interval")
                last = key[0]


def pose(name, u, distance, height=1.55):
    # Rows are torso, neck, two shoulders and two hips, in local degrees.
    p = REST.copy()
    y = 0.0
    accent = sin(pi * u)
    if name == "walk":
        cycle = distance * pi / 2.1
        step = sin(cycle)
        p[0] = [4, 5 * step, 2 * step]
        p[1] = [-4, -4 * step, 0]
        p[2:4, 0] = [-7 - 27 * step, -7 + 27 * step]
        p[4:, 0] = [30 * step, -30 * step]
        y = 0.065 * abs(cos(cycle))
    elif name == "run":
        y, body, head, arms, legs = running_pose(distance)
        p[:] = [body, head, *arms, *legs]
    elif name == "brake":
        stop = sm(u, 0, 0.24) * (1 - sm(u, 0.53, 1))
        p[0] = [-25 * stop, 9 * stop, 0]
        p[1] = [17 * stop, -6 * stop, 0]
        p[2:4] = [[-83, 0, -22], [-56, 0, 37]]
        p[4:, 0] = [-33 * stop, 14 * stop]
        p[2:4] = REST[2:4] + (p[2:4] - REST[2:4]) * stop
    elif name == "jump":
        # Plant, take off, ballistic flight, landing and recovery.
        t = min(1.0, max(0.0, (u - 0.15) / 0.68))
        y = height * 4 * t * (1 - t)
        stretch = sin(pi * t)
        load = sin(pi * min(1.0, u / 0.15)) + sin(pi * max(0.0, (u - 0.83) / 0.17))
        p[0, 0] = 21 * load - 8 * stretch
        p[1, 0] = -14 * load - 6 * stretch
        p[2:4, 0] += 45 * load - 137 * stretch
        p[2:4, 2] += [-19 * stretch, 19 * stretch]
        p[4:, 0] = [-46 * stretch, 42 * stretch]
    elif name == "wave":
        p[3] = [-148, 0, 22 + 17 * sin(6 * pi * u)]
        p[1, 2] = -7 * accent
    elif name == "point":
        p[3] = [-93, -18, 8]
        p[0, 1] = -12
    elif name == "shrug":
        p[2:4] = [[-40, 0, -68], [-40, 0, 68]]
        p[1, 2] = 11
    elif name == "nod":
        p[1, 0] = 18 * accent * sin(4 * pi * u)
    elif name == "recoil":
        p[0, 0] = -22 * accent
        p[1, 0] = -10 * accent
        p[2:4] = [[-61, 0, -22], [-61, 0, 22]]
    elif name == "cheer":
        p[2:4] = [[-158, 0, -28], [-158, 0, 28]]
        p[1, 0] = -12
        y = 0.22 * abs(sin(2 * pi * u))
    if name in ("point", "wave", "shrug", "cheer", "recoil"):
        p = REST + (p - REST) * sm(u, 0, 0.18) * (1 - sm(u, 0.78, 1))
    return y, p


def motion(actions, f, scale=1):
    """Integrate root travel analytically. Only joint angles blend at cuts."""
    travel = phase = 0.0
    prev = REST
    prev_y = 0.0
    for name, duration, *params in actions:
        u = min(1.0, f / duration)
        step = (
            params[0] if params else duration / 30 * {"walk": 3.8, "run": 12, "brake": 5}.get(name, 0) * scale
        )
        delta = step * (u * (2 - u) if name == "brake" else u)
        y, p = pose(name, u, phase + delta / scale, *params[1:])
        if f < duration:
            blend = sm(f, 0, min(4, duration * 0.3))
            return travel + delta, prev_y * (1 - blend) + y * blend, prev + (p - prev) * blend
        travel += step
        if name in ("walk", "run"):
            phase += step / scale
        prev_y, prev = y, p
        f -= duration
    blend = sm(f, 0, 4)
    return travel, prev_y * (1 - blend), prev + (REST - prev) * blend


def look_at(keys, f):
    previous = (0, *ZERO)
    for k in keys:
        if f < k[0]:
            return np.array(previous[1:]) + (np.array(k[1:]) - previous[1:]) * sm(f, previous[0], k[0])
        previous = k
    return np.array(previous[1:])


def perform(n, a, f):
    model = a["model"]
    scale = a.get("scale", 1)
    yaw = a.get("yaw", 0)
    x, y, z = a.get("at", ZERO)
    face = next(
        (v for t, v in reversed(a.get("face", [])) if t <= f), "happy" if model == "kevin" else "smile"
    )
    look = look_at(a.get("look", []), f)
    blink = any(i <= f < j for i, j in a.get("blink", [])) if "blink" in a else None
    if model == "kevin":
        paw = max((sin(pi * (f - i) / (j - i)) for i, j in a.get("paw", []) if i <= f < j), default=0.0)
        return cat(n.at(x, y, z, ry=yaw, s=scale), f / 30, mood=face, head=look, blink=blink, paw=90 * paw)
    dist, lift, p = motion(a.get("actions", []), f, scale)
    x += sin(radians(yaw)) * dist
    z += cos(radians(yaw)) * dist
    # Support the lower edge of the rigid shoe at heel strike.
    clearance = max(2 * cos(radians(t)) + 0.61 * abs(sin(radians(t))) - 2 for t in p[4:, 0])
    y += scale * max(lift, clearance)
    speech = next(((1, 3, 2, 1, 3, 0)[int((f - i) / 2) % 6] for i, j in a.get("speak", []) if i <= f < j), 0)
    if model not in CUSTOM:
        n.world.meta.setdefault("faces", []).append((model, face, speech, blink))
    return actor(
        n,
        model,
        x,
        y,
        z,
        yaw,
        t=f / 30,
        scale=scale,
        mood=face,
        head=p[1] + look,
        body=p[0],
        arms=p[2:4],
        legs=p[4:],
        speak=speech,
        blink=blink,
    )


def scene(spec, name, f):
    setting = spec.get("set", "street")
    w = World()
    if setting == "street":
        w = setstreet(f, name, gates=False, cars=False)
    elif setting == "plaza":
        from plaza import plaza

        w.extend(plaza())
    elif setting in ("room", "night"):
        from room import room

        room(w, 240 if setting == "night" else 0)
    else:
        w.root.box(0, -0.1, 0, 120, 0.2, 120, "8b9bb1", "asphalt", r=0)
    w.scene = name
    w.hue = spec.get("hue", w.hue)
    for a in spec["actors"]:
        perform(w.root, a, f)
    keys = spec.get("camera", [])
    if len(keys) > 1:
        rail(w, f, keys)
    elif keys:
        k = keys[0]
        w.camera(k[1:4], k[4:7], k[7])
    w.meta["shutter"] = 0.31
    return w


def compile_tracks(data):
    result = {}
    for name, spec in data.items():
        validate(spec)
        result[name] = partial(scene, spec, name)
    return result
