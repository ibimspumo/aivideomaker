"""Example custom shot. Use ["look", 0, 60] in edit.json and pass --scenes."""

from cast import actor
from stage import pulse, sm
from street import setstreet


def look(f):
    world = setstreet(f, "Double take", gates=False, cars=False)
    turn = sm(f, 12, 19)
    recoil = pulse(f, 16, 20, 33)
    actor(
        world.root,
        "gran",
        t=f / 30,
        yaw=12,
        mood="smug" if f < 18 else "gasp",
        head=(-8 * recoil, 18 - 34 * turn, 5 * recoil),
        body=(-7 * recoil, 0, 0),
    )
    world.camera((1.1, 5.2, 8.8 - 1.7 * turn), (0, 4.1, 0), 41)
    return world


SCENES = {"look": look}
