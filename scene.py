"""Assembly and live session bindings shared by the builder and the Isaac Sim app."""
from pathlib import Path
from pxr import Gf, Sdf, Usd, UsdGeom, UsdLux

HERE = Path(__file__).resolve().parent
SCENE = HERE / "Warehouse.usdc"
CAMERA = "/World/Cameras/Operator"
CARGO = "/World/TrackedPallet"
VIEWS = {
    'Overview': ((60,-86,60), (11,-1,2.2)),
    'Infeed': ((65,-32,21), (50,-10,1.0)),
    'Racks': ((-15,-29,15), (0,6,5.3)),
    'Docks': ((26,-53,19), (0,-18,1.6)),
    'Top': ((12,-6.01,106), (12,-6,0)),
}
TOUR = [(0,*VIEWS['Infeed']), (5,(57,-31,25),(42,-7,1)), (11,(8,-43,32),(2,-6,1)),
        (18,(-23,-48,14),(-3,-18,2.3)),(24,(-6,-52,11),(0,-20,3.1)),
        (30,(19,-53,16),(4,-15,3.5))]


def look(eye, target):
    return Gf.Matrix4d().SetLookAt(Gf.Vec3d(*eye), Gf.Vec3d(*target), Gf.Vec3d(0,0,1)).GetInverse()


def tour_view(t):
    for (a,eye0,at0),(b,eye1,at1) in zip(TOUR,TOUR[1:]):
        if t <= b:
            f = max(0,(t-a)/(b-a))
            f = f*f*(3-2*f)
            return tuple(tuple(i+(j-i)*f for i,j in zip(p,q)) for p,q in ((eye0,eye1),(at0,at1)))
    return TOUR[-1][1:]


def follow_view(snap):
    x,y,z = snap['pos']
    c = (snap['lane']-7.5)*5
    if y > 4:
        # Inside a narrow aisle the camera must stay between the two rack faces.
        return ((c+.25, max(5.6,y-5.5), z+2.1), (x,y,z+.48))
    return ((x+5.1,y-7.5,z+6.5),(x,y,z+.45))


def pose(stage, path):
    return UsdGeom.Xformable(stage.GetPrimAtPath(path)).GetOrderedXformOps()[0]


def floor_and_transfer(g):
    g.box((12,-6,-.18),(2000,2000,.30),'#0D1522')
    g.box((12,5,-.09),(112,53,.18),'#282E35')
    for i in range(-48,73,2):
        g.box((i,-6,.002),(.011,92,.003),'#404751')
    for j in range(-50,36,2):
        g.box((12,j,.002),(122,.011,.003),'#404751')
    for x in (-40,37,65):
        for y in range(-19,30,3):
            g.box((x,y,.01),(.075,1.6,.01),'#AAACAC')
    for y,start,end in [(-6,-34,59),(-12.5,-34,34)]:
        for side in (-.72,.72):
            g.box(((start+end)/2,y+side,.65),(end-start,.09,.24),'#4C5964')
        for i in range(int((end-start)/.21)):
            g.cyl((start+.11+i*.21,y,.738),.062,1.36,'#A0A8AF',axis='Y')
        for x in range(start,end,2):
            for offset in (-.6,.6):
                g.box((x,y+offset,.30),(.10,.10,.6),'#505C62')
    for x in (-8,8):
        for side in (-.69,.69):
            g.box((x+side,-17.43,.65),(.10,8.34,.25),'#47545E')
        for i in range(40):
            g.cyl((x,-13.34-i*.21,.73),.07,1.29,'#A6AFB6',axis='X')
        for y in (-14,-16,-18,-20):
            for sign in (-1,1):
                g.box((x+sign*.62,y,.3),(.1,.1,.6),'#64727B')
    for i in range(14):
        x = (i-6.5)*5
        g.box((x,16.5,.115),(.18,20.8,.23),'#586773')
        g.box((x,16.5,14.17),(.17,20.8,.17),'#46545D')
        for y in (6.1,26):
            g.box((x,y,14.05),(4.8,.14,.18),'#495863')
    for j in range(5):
        for k in range(3):
            g.cargo((39.6+j*1.25,1.4+k*1.26,0),0)
    for x in (36.4,60.5,-35.8):
        g.box((x,-4.7,1),(1.16,.6,2),'#BBC4C8')
        g.box((x,-5.01,1.46),(.71,.04,.44),'#19313F')
        g.box((x,-5.04,1.46),(.54,.02,.07),'#00FFD0')
        for k in range(6):
            g.box((x,-5.015,.34+k*.052),(.61,.02,.023),'#303B43')


def build():
    from geometry import Geometry
    from racks import build_racks
    from docks import build_docks
    stage = Usd.Stage.CreateInMemory()
    UsdGeom.SetStageUpAxis(stage, UsdGeom.Tokens.z)
    UsdGeom.SetStageMetersPerUnit(stage, 1)
    stage.SetDefaultPrim(UsdGeom.Xform.Define(stage,'/World').GetPrim())
    for name,fn in [('Transport',floor_and_transfer),('HighBay',build_racks),('Docks',build_docks)]:
        geo = Geometry(stage, '/World/'+name)
        fn(geo)
        geo.finish()
        print(name,geo.loads,'static loads',flush=True)
    for n in range(1,15):
        base = f'/World/Aisles/Crane_{n:02d}'
        c = (n-7.5)*5
        geo = Geometry(stage, base)
        for dx in (-1.03,-.78):
            geo.box((dx,.51,7.05),(.14,.19,13.7),'#D98624')
        for j in range(18):
            geo.box((-.905,.51,.4+j*.75),(.37,.13,.068),'#784C2D')
        geo.box((-.47,0,.36),(1.65,1.79,.25),'#C1761B')
        geo.box((-.5,0,13.85),(1.6,1.55,.20),'#53616D')
        geo.finish().AddTranslateOp().Set((c,7,0))
        geo = Geometry(stage,base+'/Carriage')
        geo.box((-.04,0,-.15),(1.38,1.3,.16),'#E99226')
        geo.finish().AddTranslateOp().Set((0,0,.8))
        geo = Geometry(stage,base+'/Carriage/Fork')
        for dy in (-.36,.36):
            geo.box((0,dy,-.036),(1.20,.16,.072),'#BBC3CE')
        geo.finish().AddTranslateOp().Set((0,0,0))
        geo = Geometry(stage,f'/World/Buffer/B{n:02d}')
        geo.cargo((c-.78,-10+(n%4)*.83,.8),n%2)
        if n%3:
            geo.cargo((c+.78,1.5-(n%4)*1.65,.8),1-n%2)
        geo.finish().CreateVisibilityAttr('invisible' if n==7 else 'inherited')
    geo = Geometry(stage,CARGO)
    geo.cargo((0,0,0),0)
    geo.finish().AddTranslateOp().Set((50,-16,.8))
    for name, color in [('Beacon','#00FFD0'),('Fault','#FF372B')]:
        geo = Geometry(stage,CARGO+'/'+name)
        for sign in (-1,1):
            geo.box((sign*.565,0,1.21),(.055,1.18,.047),color)
            geo.box((0,sign*.565,1.21),(1.18,.055,.047),color)
            for b in (-1,1):
                geo.box((sign*.568,b*.568,.65),(.038,.038,1.11),color)
        geo.cyl((0,0,1.246),.095,.053,color)
        geo.finish().CreateVisibilityAttr('invisible' if name=='Fault' else 'inherited')
    dome = UsdLux.DomeLight.Define(stage,'/World/Light/Fill')
    dome.CreateIntensityAttr(520)
    dome.CreateColorAttr((.87,.93,1.0))
    sun = UsdLux.DistantLight.Define(stage,'/World/Light/Key')
    sun.CreateIntensityAttr(1650)
    sun.CreateAngleAttr(3.0)
    sun.AddRotateXYZOp().Set((34,-24,-18))
    for name, view in {'Operator':VIEWS['Overview'],**VIEWS}.items():
        cam = UsdGeom.Camera.Define(stage,'/World/Cameras/'+name)
        cam.AddTransformOp().Set(look(*view))
        cam.CreateClippingRangeAttr((.08,700))
        cam.CreateHorizontalApertureAttr(36.0)
        cam.CreateVerticalApertureAttr(20.25)
        cam.CreateFocalLengthAttr(28)
    stage.GetRootLayer().customLayerData = {'cameraSettings': {'boundCamera': CAMERA}}
    target = SCENE.with_suffix('.building.usdc')
    if not stage.GetRootLayer().Export(str(target)):
        raise RuntimeError('USD export failed')
    check = Usd.Stage.Open(str(target))
    assert check.GetPrimAtPath(CARGO) and len(check.GetPrimAtPath('/World/Aisles').GetChildren()) == 14
    del check
    target.replace(SCENE)
    print('Built',SCENE,SCENE.stat().st_size,flush=True)


class LiveScene:
    def __init__(self, stage):
        self.stage = stage
        stage.SetEditTarget(stage.GetSessionLayer())
        self.camera = pose(stage,CAMERA)
        self.load = pose(stage,CARGO)
        self.tracks = {}
        self.buffers = {}
        for n in range(1,15):
            base = f'/World/Aisles/Crane_{n:02d}'
            self.tracks[n] = [pose(stage,base+p) for p in ('','/Carriage','/Carriage/Fork')]
            self.buffers[n] = stage.GetPrimAtPath(f'/World/Buffer/B{n:02d}').GetAttribute('visibility')
        self.beacons = [stage.GetPrimAtPath(CARGO+'/'+n).GetAttribute('visibility') for n in ('Beacon','Fault')]
        self.tags = {key:stage.GetPrimAtPath(CARGO).CreateAttribute('lab:'+key,t) for key,t in
                     [('id',Sdf.ValueTypeNames.String),('stage',Sdf.ValueTypeNames.String),
                      ('lane',Sdf.ValueTypeNames.Int),('dock',Sdf.ValueTypeNames.Int),
                      ('jammed',Sdf.ValueTypeNames.Bool),('shipped',Sdf.ValueTypeNames.Int)]}
        self.previous = 7

    def sync(self, flow):
        snap = flow.snapshot()
        lane = snap['lane']
        x,y,z = snap['pos']
        c = (lane-7.5)*5
        if lane != self.previous:
            self.buffers[self.previous].Set('inherited')
            old_rail, old_lift, old_fork = self.tracks[self.previous]
            old_rail.Set(((self.previous-7.5)*5,7,0))
            old_lift.Set((0,0,.8))
            old_fork.Set((0,0,0))
            self.previous = lane
        self.buffers[lane].Set('invisible')
        self.load.Set((x,y,z))
        rail,lift,fork = self.tracks[lane]
        rail.Set((c,max(7,y),0))
        lift.Set((0,0,z))
        fork.Set((x-c if y>=6 else 0,0,0))
        for attr, visible in zip(self.beacons,(not flow.jammed,flow.jammed)):
            attr.Set('inherited' if visible else 'invisible')
        for name,attr in self.tags.items():
            attr.Set(snap[name] if name in snap else getattr(flow,name))
        return snap


if __name__ == '__main__':
    build()
