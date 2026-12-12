"""Deterministic single-pallet warehouse flow model (metres, seconds)."""

from math import dist


class Flow:
    # Speed chosen so a complete no-stop cycle takes about 50 seconds at 1x.
    _MOVE_METRES_PER_SECOND = 2.4
    _STORED_SECONDS = 3.0

    def __init__(self):
        self.running = True
        self.jammed = False
        self.speed = 1
        self.elapsed = 0.0
        self.shipped = 0
        self.lane = 7
        self._dock = 1
        self._segment = 0
        self._time = 0.0
        self._make_route()

    def _make_route(self):
        c = (self.lane - 7.5) * 5
        dock_x = -8 if self._dock == 1 else 8
        self._route = [
            ((50, -16, 0.8), "infeed"),
            ((50, -6, 0.8), "infeed"),
            ((c + 0.78, -6, 0.8), "transfer"),
            ((c + 0.78, 6, 0.8), "transfer"),
            ((c, 7, 0.8), "transfer"),
            ((c, 13, 6.4), "lifting"),
            ((c + 1.95, 13, 6.4), "lifting"),
            ((c + 1.95, 13, 6.4), "stored"),
            ((c, 13, 6.4), "retrieval"),
            ((c, 7, 0.8), "retrieval"),
            ((c - 0.78, 6, 0.8), "retrieval"),
            ((c - 0.78, -12.5, 0.8), "outfeed"),
            ((dock_x, -12.5, 0.8), "outfeed"),
            ((dock_x, -21.5, 0.8), "shipping"),
        ]

        self._durations = [
            self._STORED_SECONDS if stage == "stored" else dist(a,b) / self._MOVE_METRES_PER_SECOND
            for (a,_), (b,stage) in zip(self._route,self._route[1:])
        ]

    def step(self, dt):
        if isinstance(dt, bool) or not isinstance(dt, (int, float)) or not 0 <= dt <= 86400:
            raise ValueError("dt must be a finite number of seconds within one day")
        if isinstance(self.speed, bool) or self.speed not in (1, 2, 4):
            raise ValueError("speed must be 1, 2, or 4")
        if not self.running:
            return
        self.elapsed += dt * self.speed
        if self.jammed:
            return
        self._time += dt * self.speed
        while self._time >= self._durations[self._segment]:
            self._time -= self._durations[self._segment]
            self._segment += 1
            if self._segment == len(self._durations):
                self.shipped += 1
                self.lane = self.lane % 14 + 1
                self._dock = 3 - self._dock
                self._segment = 0
                self._make_route()

    def reset(self):
        self.__init__()

    def snapshot(self):
        i = self._segment
        start = self._route[i][0]
        end, stage = self._route[i+1]
        fraction = self._time / self._durations[i]
        pos = tuple(round(a + (b-a)*fraction, 9) for a,b in zip(start,end))
        return {
            "id": f"PLT-{self.shipped + 1:03d}",
            "lane": self.lane,
            "stage": stage,
            "pos": pos,
            "dock": self._dock,
            "progress": round((sum(self._durations[:i]) + self._time) / sum(self._durations), 9),
        }
