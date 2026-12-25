import time
import random

from soundrts import parameters
from soundrts.lib.sound import psounds
from soundrts.lib.sound_cache import sounds


class _Noise:
    _source = None

    def __init__(self, obj, style):
        self.obj = obj
        self.style = style

    def stop(self):
        if self._source:
            self._source.stop()


class LoopNoise(_Noise):
    def __init__(self, obj, style):
        super().__init__(obj, style)
        _, self._sound, self.volume, self.ambient = style

    def update(self):
        if self._source and not self._source.ended:
            volume = self.volume
            if self.obj.fow:
                volume *= parameters.d.get("fog_of_war_factor", 0.5)
            # Skip stereo recomputation when nothing moved / volume unchanged.
            if (
                getattr(self._source, "v", None) == volume
                and getattr(self._source, "x", None) == self.obj.x
                and getattr(self._source, "y", None) == self.obj.y
            ):
                return
            self._source.v = volume
            self._source.move(self.obj.x, self.obj.y)
        else:
            volume = self.volume
            if self.obj.fow:
                volume *= parameters.d.get("fog_of_war_factor", 0.5)
            self._source = psounds.play_loop(
                sounds.get_sound(self._sound, allow_load=False),
                volume,
                self.obj.x,
                self.obj.y,
                -10,
                # same priority level as "footstep", to avoid unpleasant interruptions (for EntityView at least)
            )


class RepeatNoise(_Noise):
    _next = None

    def __init__(self, obj, style):
        super().__init__(obj, style)
        _, self._interval, self._sounds, self.ambient = style

    def update(self):
        now = time.time()
        if self._next is None:
            # Play the first hit immediately: gather phases can be as short
            # as 2 s (WC/SC mods) while the repeat interval is ~1.5 s, so a
            # random first-hit delay often meant a whole trip stayed silent.
            self._next = now
        # don't start a new "repeat sound" if the previous "repeat sound" hasn't stopped yet
        if now >= self._next and getattr(self._source, "ended", True):
            sound = sounds.get_sound(random.choice(self._sounds), allow_load=False)
            if sound is None:
                # Not decoded yet (background load in flight): retry soon
                # instead of burning a full interval slot on silence.
                self._next = now + 0.15
                return
            volume = 1
            if self.obj.fow:
                volume *= parameters.d.get("fog_of_war_factor", 0.5)
            source = psounds.play(
                sound,
                volume,
                self.obj.x,
                self.obj.y,
                -20,
                0,
                self.ambient,
            )
            if source is None:
                # No channel / too quiet right now: retry shortly.
                self._next = now + 0.15
                return
            self._source = source
            self._next = now + self._interval * (0.8 + random.random() * 0.4)


def noise(obj, style):
    if style:
        if style[0] == "loop":
            return LoopNoise(obj, style)
        if style[0] == "repeat":
            return RepeatNoise(obj, style)
