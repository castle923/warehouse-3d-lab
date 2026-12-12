"""Small deterministic self-checks for Flow."""

import math
import unittest

from flow import Flow


class FlowTests(unittest.TestCase):
    def test_initial_pause_jam_recovery_and_reset(self):
        flow = Flow()
        initial = flow.snapshot()
        self.assertEqual((flow.running, flow.jammed, flow.speed, flow.elapsed, flow.shipped, flow.lane),
                         (True, False, 1, 0, 0, 7))
        self.assertEqual(initial["stage"], "infeed")
        flow.step(1)
        self.assertNotEqual(flow.snapshot()["pos"], initial["pos"])
        flow.jammed = True
        frozen = flow.snapshot()["pos"]
        flow.step(2)
        self.assertEqual(flow.snapshot()["pos"], frozen)
        flow.jammed = False
        flow.running = False
        elapsed, pos = flow.elapsed, flow.snapshot()["pos"]
        flow.step(10)
        self.assertEqual((flow.elapsed, flow.snapshot()["pos"]), (elapsed, pos))
        flow.reset()
        self.assertEqual(flow.snapshot(), initial)

    def test_cycle_dwell_shipping_and_next_pallet(self):
        flow = Flow()
        seen = {flow.snapshot()["stage"]}
        dt = 0.125
        previous = flow.snapshot()["pos"]
        while flow.shipped == 0:
            flow.step(dt)
            snap = flow.snapshot()
            self.assertTrue(0 <= snap["progress"] <= 1)
            self.assertTrue(all(math.isfinite(v) for v in snap["pos"]))
            seen.add(snap["stage"])
            if snap["id"] == "PLT-001":
                self.assertLessEqual(math.dist(previous, snap["pos"]), 2.4 * dt + 1e-9)
                previous = snap["pos"]
        self.assertEqual(seen, {"infeed", "transfer", "lifting", "stored", "retrieval", "outfeed", "shipping"})
        self.assertEqual((flow.shipped, flow.lane, flow.snapshot()["id"], flow.snapshot()["dock"]), (1, 8, "PLT-002", 2))
        self.assertTrue(42 <= flow.elapsed <= 65)
        self.assertGreaterEqual(flow.snapshot()["progress"], 0)
        self.assertLessEqual(flow.snapshot()["progress"], 1)

    def test_large_step_matches_small_steps(self):
        large, small = Flow(), Flow()
        large.step(120)
        for _ in range(960):
            small.step(0.125)
        self.assertEqual(large.shipped, small.shipped)
        self.assertEqual(large.snapshot(), small.snapshot())
        self.assertEqual(large.elapsed, small.elapsed)

    def test_bad_dt_and_speed(self):
        flow = Flow()
        for dt in (-1, float("nan"), float("inf"), True, "1"):
            with self.assertRaises(ValueError):
                flow.step(dt)
        flow.speed = 3
        with self.assertRaises(ValueError):
            flow.step(1)
        flow.speed = True
        with self.assertRaises(ValueError):
            flow.step(1)
        flow.speed = 4
        flow.step(0.25)
        self.assertEqual(flow.elapsed, 1)


if __name__ == "__main__":
    unittest.main()
