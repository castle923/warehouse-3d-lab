"""Start using Isaac Sim's python.bat. Pass --check for a bounded RTX smoke test."""
import argparse
import hashlib
from datetime import datetime
import json
import os
from pathlib import Path
import sys
import time
import traceback

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT))
from flow import Flow


class Operator:
    def __init__(self, stage):
        from scene import LiveScene
        self.live = LiveScene(stage)
        self.flow = Flow()
        self.history = []
        self.reset()

    def reset(self):
        self.flow.reset()
        self.history.clear()
        self.tour_time = 0
        self.view('Overview')
        self.update(0)

    def view(self, name):
        from scene import VIEWS, look
        self.mode = name
        if name in VIEWS:
            self.live.camera.Set(look(*VIEWS[name]))
        elif name == 'Tour':
            self.tour_time = 0
        self.update(0)

    def action(self, command):
        f = self.flow
        if command == 'Pause':
            f.running = not f.running
        elif command == 'Jam':
            f.jammed = not f.jammed
        elif command == 'Speed':
            f.speed = {1:2,2:4,4:1}[f.speed]
        elif command == 'Reset':
            self.reset()
        elif command == 'Tour' and self.mode == 'Tour':
            self.mode = 'Free'
        else:
            self.view(command)
        self.update(0)

    def update(self, dt):
        from scene import look, tour_view, follow_view
        self.flow.step(dt)
        s = self.live.sync(self.flow)
        if self.mode == 'Follow':
            self.live.camera.Set(look(*follow_view(s)))
        elif self.mode == 'Tour':
            self.tour_time = min(30,self.tour_time+dt)
            self.live.camera.Set(look(*tour_view(self.tour_time)))
            if self.tour_time >= 30:
                self.mode = 'Free'
        status = (s['id'],s['stage'],self.flow.jammed,self.flow.running)
        if not self.history or self.history[-1][1] != status:
            self.history.append((round(self.flow.elapsed,2),status))
            self.history = self.history[-60:]
        self.snap = s
        return s


def verify(app, op):
    import omni.replicator.core as rep
    from PIL import Image
    from scene import CAMERA
    output = ROOT / 'evidence'
    output.mkdir(exist_ok=True)
    rep.orchestrator.set_capture_on_play(False)
    product = rep.create.render_product(CAMERA, (1440,900))
    rgb = rep.AnnotatorRegistry.get_annotator('rgb',device='cpu')
    rgb.attach([product])
    checks = {}
    try:
        for _ in range(35):
            app.update()

        def capture(name):
            for _ in range(3):
                rep.orchestrator.step(delta_time=0.0,pause_timeline=True,rt_subframes=4,wait_for_render=True)
            pixels = rgb.get_data()
            assert pixels.shape[:2] == (900,1440) and pixels.dtype.name == 'uint8'
            frame = Image.fromarray(pixels[:,:,:3])
            assert max(hi-lo for lo,hi in frame.getextrema()) > 60
            frame.save(output/(name+'.png'))
            print('RENDER',name,flush=True)

        for view in ('Overview','Infeed','Racks','Docks','Top'):
            op.view(view)
            capture(view)
        op.reset()
        op.action('Follow')
        op.update(2.5)
        op.action('Jam')
        frozen = op.snap
        op.update(5)
        assert op.snap == frozen
        assert op.live.beacons[1].Get() == 'inherited'
        capture('Jam')
        op.action('Jam')
        op.update(.25)
        assert op.snap['pos'] != frozen['pos']
        op.action('Pause')
        frozen = op.snap
        op.update(5)
        assert op.snap == frozen
        op.action('Pause')
        op.action('Speed')
        for _ in range(400):
            s = op.update(.125)
            assert tuple(op.live.load.Get()) == s['pos']
            if s['stage'] == 'stored':
                assert s['pos'] == (-.55,13,6.4)
                if 'stored' not in checks:
                    capture('Storage')
                    checks['stored'] = s['pos']
            if op.flow.shipped == 1:
                break
        assert op.flow.shipped == 1 and 'stored' in checks
        checks['events'] = list(op.history)
        checks['shipment_count'] = op.flow.shipped
        op.action('Reset')
        assert op.snap == Flow().snapshot() and op.flow.shipped == 0
        op.action('Tour')
        op.update(30)
        assert op.mode == 'Free'
        assert op.live.stage.GetEditTarget().GetLayer() == op.live.stage.GetSessionLayer()
        assert op.live.stage.GetRootLayer().anonymous
        assert not op.live.source.dirty
        checks['reset_and_tour'] = True
        checks['session_only'] = True
        (output/'isaac-check.json').write_text(json.dumps(checks,indent=2),encoding='utf8')
        print('ISAAC_CHECK_OK',flush=True)
    finally:
        rgb.detach([product])
        product.destroy()


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--check', action='store_true')
    parser.add_argument('--ui-check', action='store_true')
    args = parser.parse_args()
    print('LAB_RUN',datetime.now().astimezone().isoformat(),os.getpid(),os.getppid(),sys.executable,flush=True)
    from isaacsim.simulation_app import SimulationApp
    app = SimulationApp({'headless':args.check,'multi_gpu':False,'hide_ui':args.check,
         'width':1440,'height':900,'window_width':1540,'window_height':950,
         'renderer':'RayTracedLighting','disable_viewport_updates':args.check,
         'enable_crashreporter':False,'shutdown_watchdog_timeout':0,
         'extra_args':['--/telemetry/enableAnonymousData=false','--/telemetry/enableAnonymousAppName=false']})
    code = 1
    try:
        import omni.usd
        from scene import SCENE,CAMERA
        context = omni.usd.get_context()
        from pxr import Sdf, UsdGeom
        original_hash = hashlib.sha256(SCENE.read_bytes()).hexdigest()
        source = Sdf.Layer.FindOrOpen(SCENE.as_posix())
        if not source or not context.new_stage():
            raise RuntimeError(f'Cannot open {SCENE}')
        source.SetPermissionToEdit(False)
        source.SetPermissionToSave(False)
        print('SOURCE_OPEN',source.dirty,source.permissionToEdit,flush=True)
        stage = context.get_stage()
        stage.GetRootLayer().TransferContent(source)
        UsdGeom.SetStageMetersPerUnit(stage,1)
        UsdGeom.SetStageUpAxis(stage,UsdGeom.Tokens.z)
        stage.SetEditTarget(stage.GetSessionLayer())
        for _ in range(10):
            app.update()
        op = Operator(stage)
        op.live.source = source
        print('LAB_READY',source.realPath,original_hash,flush=True)
        if args.check:
            verify(app,op)
        else:
            from omni.kit.viewport.utility import get_active_viewport
            from controls import Panel
            vp = get_active_viewport()
            vp.camera_path = CAMERA
            panel = Panel(op,vp)
            try:
                last = time.perf_counter()
                frame = 0
                while app.is_running() and not panel.done:
                    if context.get_stage() != stage:
                        break
                    now = time.perf_counter()
                    op.update(min(.15,now-last))
                    last = now
                    panel.refresh()
                    app.update()
                    frame += 1
                    if args.ui_check:
                        panel.smoke(frame)
                if args.ui_check and not panel.done:
                    raise RuntimeError('UI test ended prematurely')
            finally:
                panel.close()
        print('SOURCE_EXIT',source.dirty,source.permissionToEdit,stage.GetRootLayer().anonymous,flush=True)
        assert not source.dirty and hashlib.sha256(SCENE.read_bytes()).hexdigest() == original_hash
        print('SOURCE_INTACT',original_hash,flush=True)
        code = 0
    except Exception:
        traceback.print_exc()
    finally:
        print('LAB_EXIT',code,flush=True)
        app.close(exit_code=code)
    return code


if __name__ == '__main__':
    raise SystemExit(main())
