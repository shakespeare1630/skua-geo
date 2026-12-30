from __future__ import annotations

import re
from collections.abc import Callable, Sequence
from functools import cmp_to_key

from . import lean
from .compare import UNSURE

LEAN_STEPS, MOST_LEAN = (4, 8, 12), 38
STEP_PRICE, OTHER_LEAST, GLANCE_KEPT = 0.09 / 65, 0.1, 4
_BAKED = f"  {lean.BAKE}\n"
# our own step: the finished object turned about its own upright axis
TURN_STEPS, TURN_LEAST = (-12, -6, 6, 12), 0.15
TURN_ROOM = 12  # looks of one network the turn has for itself, beyond picker.WORK_LIMIT: it is the last step, nothing after it is asked or chosen
FURTHER_STEPS, FURTHER_LEAST = (18, 24), 0.12  # offered where the turn took 12 degrees; the least lead over that form
# our own: lean steps for a module that sets its lean while it runs, and less lean; each of the two has LEAN_ROOM looks for itself, as the turn has
LESS_LEAST, LEAN_ROOM = 0.18, 9
# the last of the wrapper's lines for a low object
_LOW = "  if (root.rotation.x > 0 && __low.y < 0.2 * Math.max(__low.x, __low.z)) root.rotation.x = Math.max(root.rotation.x, 30 * Math.PI / 180);\n"
_FIT = "  const box = new THREE.Box3().setFromObject(root);\n"
_LEAN = re.compile(r"  root\.rotation\.x = (-?[\d.]+) \* Math\.PI / 180;\n")

Look = Callable[[str], bytes | None]
Above = Callable[[str, bytes, bytes, float], bool]
Glance = Callable[[bytes], float]
More = Callable[[int], bool]
Version = tuple[str, bytes]


def split(source: str) -> tuple[str, str]:
    at = source.rfind("export default")
    return source[:at], source[at:]


def leaned(source: str) -> float | None:
    end = split(source)[1]
    found = _LEAN.findall(end)
    if end.count(_BAKED) != 1 or end.count("root.rotation.x") != len(found) or len(found) > 1:
        return None
    return float(found[0]) if found else 0.0


def with_lean(source: str, angle: int) -> str:
    body, end = split(source)
    end = _LEAN.sub("", end)
    return body + (end.replace(_BAKED, f"  root.rotation.x = {angle} * Math.PI / 180;\n{_BAKED}") if angle else end)


def leaned_by(source: str, step: int) -> str | None:
    """The module leaning `step` degrees more than it does, or less when `step` is below 0. None when that is under 0 or over MOST_LEAN, or
    when the end of the module isn't the usual one. With the wrapper's lines for a low object the lean is only known when the module
    runs, so one more line behind them changes it there, within the same limits."""
    now = leaned(source)
    if now is not None:
        angle = round(now) + step
        return None if angle > MOST_LEAN or step < 0 and angle < 0 else with_lean(source, angle)
    body, end = split(source)
    if end.count(_LOW) != 1:
        return None
    runs = "Math.round(root.rotation.x * 180 / Math.PI)"
    angle = f"Math.min({MOST_LEAN}, {runs} + {step})" if step >= 0 else f"Math.max(0, {runs} - {-step})"
    return body + end.replace(_LOW, f"{_LOW}  root.rotation.x = {angle} * Math.PI / 180;\n")


def ranked(versions: Sequence[Version], above: Above, kind: str) -> list[Version]:
    return sorted(versions, key=cmp_to_key(lambda one, other: above(kind, other[1], one[1], 0) - above(kind, one[1], other[1], 0)))


def hopeful(others: Sequence[Version], kept: Version, above: Above, glance: Glance) -> list[Version]:
    ahead = sorted(((glance(one[1]) - glance(kept[1]), one) for one in others), key=lambda pair: -pair[0])
    if len(ahead) > GLANCE_KEPT and ahead[GLANCE_KEPT - 1][0] >= UNSURE + max(0.0, ahead[GLANCE_KEPT][0]):
        return [one for _, one in ahead[:GLANCE_KEPT]]
    higher = [one for one in others if above("glance", one[1], kept[1], 0)]
    return higher if len(higher) <= GLANCE_KEPT else ranked(higher, above, "glance")[:GLANCE_KEPT]


def better(versions: Sequence[Version], above: Above, glance: Glance, sound: Callable[[str], bool]) -> Version:
    kept, *others = versions
    for other in ranked([one for one in hopeful(others, kept, above, glance) if above("rate", one[1], kept[1], OTHER_LEAST)], above, "rate"):
        if sound(other[0]):
            return other
    return kept


def chosen(versions: Sequence[Version], look: Look, above: Above, glance: Glance, sound: Callable[[str], bool], more: More, reach: bool = False,
           less: bool = False) -> str:
    source, front = better(versions, above, glance, sound)
    room = 0 if leaned(source) is not None else LEAN_ROOM
    best, best_front, paid = source, front, 0.0
    for step in LEAN_STEPS if reach or not room else ():
        tried = leaned_by(source, step)
        if tried is None:
            continue
        if not more(room):
            break
        seen = look(tried)
        if seen is None:
            continue
        price = STEP_PRICE * step * step
        if above("glance", seen, front, price) and above("rate", seen, best_front, price - paid):
            best, best_front, paid = tried, seen, price
    return less_lean(source, front, best, best_front, LESS_LEAST - paid, look, above, lambda: more(room + LEAN_ROOM)) if less else best


def less_lean(source: str, front: bytes, best: str, best_front: bytes, least: float, look: Look, above: Above, more: Callable[[], bool]) -> str:
    """`best`, or the module with less lean: the first network must put a smaller lean ahead of the module's own, and the one with the largest
    lead is taken when all networks put it more than `least` ahead of what the steps with more lean chose."""
    ahead = []
    for step in LEAN_STEPS:
        tried = leaned_by(source, -step)
        if tried is None or not more():
            break
        seen = look(tried)
        if seen == front:
            break  # it stands upright as it is
        if seen is not None and above("glance", seen, front, 0):
            ahead.append((tried, seen))
    clear = [one for one in ahead if above("rate", one[1], best_front, least)]
    return ranked(clear, above, "rate")[0][0] if clear else best


def with_turn(source: str, angle: int) -> str | None:
    """The object turned about its own upright axis, inside the lean it has (three.js turns about y first, then leans about x). It is
    centred and brought to size afterwards, as always. None when the end of the module isn't the usual one."""
    body, end = split(source)
    place = _BAKED if _BAKED in end else _FIT
    if end.count(place) != 1 or "root.rotation.y" in end:
        return None
    return body + end.replace(place, f"  root.rotation.y = {angle} * Math.PI / 180;\n{place}")


def turned(source: str, front: bytes, look: Look, above: Above, further: Callable[[], bool] = lambda: False) -> str:
    """The model that would ship, or one of its turned forms: the first network looks at all of them, those it puts ahead of the
    unturned one are rated by all networks, and the one with the largest lead is taken when that lead is above TURN_LEAST. Where
    that is the largest step, FURTHER_STEPS to the same side are looked at in the same way, against the form already taken."""
    def ahead(kept: bytes, angles: Sequence[int], least: float) -> str | None:
        forms = [(form, look(form)) for form in (with_turn(source, angle) for angle in angles) if form is not None]
        hopeful = [one for one in forms if one[1] is not None and above("glance", one[1], kept, 0)]
        clear = [one for one in hopeful if above("rate", one[1], kept, least)]
        return ranked(clear, above, "rate")[0][0] if clear else None

    best = ahead(front, TURN_STEPS, TURN_LEAST)
    if best is None:
        return source
    side = next((side for side in (-1, 1) if best == with_turn(source, side * max(TURN_STEPS))), 0)
    return (ahead(look(best), [side * angle for angle in FURTHER_STEPS], FURTHER_LEAST) if side and further() else None) or best
