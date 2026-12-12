"""Metric workshop primitives batched into OpenUSD meshes. No external textures."""
import math
import sys
from collections import defaultdict
from functools import lru_cache
from pathlib import Path

from pxr import Gf, Sdf, UsdGeom, UsdShade

# Use the bundled Pillow only while generating the lettering.
sys.path.insert(0, str(next((Path(sys.executable).parents[2] / 'extscache').glob('omni.cip.pip-*/pip_prebundle'))))
from PIL import Image, ImageDraw, ImageFont

CUBE = [(i, j, k) for k in (-.5, .5) for i, j in ((-.5,-.5),(.5,-.5),(.5,.5),(-.5,.5))]
FACES = [(3,2,1,0),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)]


@lru_cache(None)
def lettering(text):
    font = ImageFont.truetype("arialbd.ttf", 56)
    bounds = font.getbbox(text)
    width, height = bounds[2] - bounds[0], bounds[3] - bounds[1]
    mask = Image.new("1", (width, height))
    ImageDraw.Draw(mask).text((-bounds[0], -bounds[1]), text, font=font, fill=1)
    runs = []
    for y in range(height):
        start = None
        for x in range(width + 1):
            if x < width and mask.getpixel((x,y)):
                if start is None:
                    start = x
            elif start is not None:
                runs.append(((start + x - width)/2, height/2 - y - .5, x-start))
                start = None
    return height, runs


def material(stage, color):
    code = color[1:].upper()
    path = '/World/Looks/M' + code
    mat = UsdShade.Material.Get(stage, path)
    if not mat:
        rgb = Gf.Vec3f(*[(int(code[i:i+2],16)/255)**2.2 for i in (0,2,4)])
        mat = UsdShade.Material.Define(stage, path)
        shader = UsdShade.Shader.Define(stage, path+'/Surface')
        shader.CreateIdAttr('UsdPreviewSurface')
        shader.CreateInput('diffuseColor', Sdf.ValueTypeNames.Color3f).Set(rgb)
        shader.CreateInput('roughness', Sdf.ValueTypeNames.Float).Set(.58)
        if code in ('00FFD0','FF372B','46E6FF'):
            shader.CreateInput('emissiveColor', Sdf.ValueTypeNames.Color3f).Set(rgb * 2.5)
        mat.CreateSurfaceOutput().ConnectToSource(shader.ConnectableAPI(), 'surface')
    return mat


class Geometry:
    def __init__(self, stage, path):
        self.stage, self.path = stage, path
        self.groups = defaultdict(lambda: ([], [], []))
        self.loads = 0
        self.root = UsdGeom.Xform.Define(stage, path)

    def add(self, color, vertices, faces):
        points, counts, indices = self.groups[color.upper()]
        offset = len(points)
        points.extend(vertices)
        for face in faces:
            counts.append(len(face))
            indices.extend(offset+i for i in face)

    def box(self, center, size, color, yaw=0):
        x,y,z = center
        w,d,h = size
        a = math.radians(yaw)
        c,s = math.cos(a),math.sin(a)
        self.add(color, [(x+w*i*c-d*j*s, y+w*i*s+d*j*c, z+h*k) for i,j,k in CUBE], FACES)

    def cyl(self, center, radius, length, color, axis='Z'):
        x,y,z = center
        n = 16 if radius > .14 else 10
        pts = []
        for h in (-length/2, length/2):
            for k in range(n):
                a = k*math.tau/n
                u,v = radius*math.cos(a),radius*math.sin(a)
                i,j,l = {'Z':(u,v,h), 'X':(h,u,v), 'Y':(v,h,u)}[axis]
                pts.append((x+i,y+j,z+l))
        faces = [tuple(reversed(range(n))), tuple(range(n,2*n))]
        faces.extend((k,(k+1)%n,(k+1)%n+n,k+n) for k in range(n))
        self.add(color, pts, faces)

    def text(self, text, center, height, color, face='front'):
        x,y,z = center
        pixels, runs = lettering(text)
        unit = height / pixels
        for dx,dv,w in runs:
            x1,x2 = x+(dx-w/2)*unit,x+(dx+w/2)*unit
            a,b = (dv-.505)*unit,(dv+.505)*unit
            if face == 'front':
                pts = [(x1,y,z+a),(x2,y,z+a),(x2,y,z+b),(x1,y,z+b)]
            else:
                pts = [(x1,y+a,z),(x2,y+a,z),(x2,y+b,z),(x1,y+b,z)]
            self.add(color, pts, [(0,1,2,3)])

    def cargo(self, center, kind):
        self.loads += 1
        x,y,z = center
        for dx in (-.46,0,.46):
            self.box((x+dx,y,z+.055),(.15,1.12,.11),'#8F653E')
        self.box((x,y,z+.13),(1.14,1.14,.04),'#C18B54')
        wrap = '#CCAA74' if kind == 0 else '#B85629'
        edge = '#88623D' if kind == 0 else '#80351D'
        self.box((x,y,z+.665),(1.09,1.08,1.03),wrap)
        for level in (.485,.83):
            self.box((x,y,z+level),(1.101,1.091,.018),edge)
        for dx in (-.27,.27):
            self.box((x+dx,y,z+.67),(.024,1.10,1.045),'#3B342E')
        self.box((x,y-.548,z+.89),(.22,.013,.13),'#F6F1E2')

    def finish(self):
        for color, (points, counts, indices) in self.groups.items():
            mesh = UsdGeom.Mesh.Define(self.stage, self.path+'/M'+color[1:])
            mesh.CreatePointsAttr(points)
            mesh.CreateFaceVertexCountsAttr(counts)
            mesh.CreateFaceVertexIndicesAttr(indices)
            mesh.CreateSubdivisionSchemeAttr('none')
            mesh.CreateExtentAttr(UsdGeom.PointBased.ComputeExtent(mesh.GetPointsAttr().Get()))
            UsdShade.MaterialBindingAPI.Apply(mesh.GetPrim()).Bind(material(self.stage,color))
        self.groups.clear()
        return self.root
