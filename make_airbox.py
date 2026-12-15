"""Original portfolio concept, millimetres. Run with FreeCAD's Python modules."""
from pathlib import Path
import math, json, itertools
import FreeCAD as A
import Part, MeshPart, Import
p=Path(__file__).resolve().parent
models=p/'models';models.mkdir(exist_ok=True)
V=A.Vector
doc=A.newDocument('AeroBox200')
def box(x,y,z,at=(0,0,0)): return Part.makeBox(x,y,z,V(at[0]-x/2,at[1]-y/2,at[2]))
def rr(x,y,z,r,at=(0,0,0)):
    sh=box(x,y,z,at)
    vertical=[e for e in sh.Edges if len(e.Vertexes)==2 and abs(e.Vertexes[0].Point.z-e.Vertexes[1].Point.z)>z-.01]
    return sh.makeFillet(r,vertical)
def cyl(r,h,at,axis=(0,0,1)):return Part.makeCylinder(r,h,V(*at),V(*axis))
def merge(a,*b):return a.multiFuse(list(b)).removeSplitter() if b else a
def holes(body, tools):
    for t in tools: body=body.cut(t)
    return body.removeSplitter()
def ring(x,y,r,ix,iy,ir,z,h):
    return rr(x,y,h,r,(0,0,z)).cut(rr(ix,iy,h+2,ir,(0,0,z-1))).removeSplitter()
def xnoz(x,z,sign,od,tube,bead):
    return merge(cyl(od/2,tube,(x,0,z),(sign,0,0)),
                 cyl(od/2+1.4,2.4,(x+sign*(tube-4.3),0,z),(sign,0,0)),
                 cyl(od/2+2,7,(x,0,z),(sign,0,0)))
bolt=[(x,y) for x in [-101,101] for y in [-71,71]]
base=merge(rr(206,146,52,15),rr(220,160,6,14,(0,0,48)),xnoz(-100,27,-1,48,38,1),
    *[cyl(6.7,14,(x,y,35)) for x,y in bolt],
    *[rr(47,24,7,5,(0,y,0)) for y in [-79,79]])
base=holes(base,[rr(187,127,45.1,12,(0,0,4)),
    rr(201,141,7,14,(0,0,49)),
    cyl(20.5,50,(-140,0,27),(1,0,0)),
    *[cyl(4.1,23,(x,y,33)) for x,y in bolt],
    *[rr(15,7,10,3.4,(0,y,-1)) for y in [-82,82]]])
# Roof ribs, outlet collar and fastener flange are fused to lid.
lid=merge(rr(206,146,55.5,15,(0,0,54.5)),rr(220,160,6,14,(0,0,54)),
    xnoz(100,88,1,60,48,1),
    *[rr(152,6,3.8,2.8,(0,y,109.5)) for y in (-40,-20,20,40)],
    rr(79,24,2.2,5,(0,0,109.5)))
lid=holes(lid,[rr(198,138,52.1,12,(0,0,54)),
    rr(202,142,8,14,(0,0,53)),
    cyl(26.5,53,(150,0,88),(-1,0,0)),
    *[cyl(2.75,8,(x,y,53)) for x,y in bolt],
    *[cyl(5.15,10,(x,y,60)) for x,y in bolt]])
# Four retainers locate the cartridge from above.
lid=merge(lid,*[rr(16,12,33.2,2,(x,y,74)) for x in (-65,65) for y in (-65,65)])
gasket=ring(199.6,139.6,13.4,185,125,9,49,3)
frame=ring(192,132,11,178,118,7,52,22)
# continuous zig-zag, section plane XZ; clip to the exact rounded-frame opening
n=28
top=[V(-96+i*192/(2*n),-63,55+15*(i%2)) for i in range(2*n+1)]
back=[V(v.x,v.y,v.z-.78) for v in reversed(top)]
pleat=Part.Face(Part.makePolygon(top+back+top[:1])).extrude(V(0,126,0))
pleat=pleat.common(rr(177.8,117.8,30,6.9,(0,0,48))).removeSplitter()
def boltshape(x,y):
    # nominal clearance pin and cap with hex socket; no modelled threads
    sh=merge(cyl(2.43,18.3,(x,y,42.2)),cyl(4.6,4.7,(x,y,60)))
    poly=[V(x+2.35*math.cos(2*math.pi*i/6),y+2.35*math.sin(2*math.pi*i/6),62.1) for i in range(6)]
    return sh.cut(Part.Face(Part.makePolygon(poly+poly[:1])).extrude(V(0,0,3.8))).removeSplitter()
def sleeve(x,y): return cyl(4,16,(x,y,36)).cut(cyl(2.5,18,(x,y,35))).removeSplitter()
units=[
    ('01-base','Lower housing | dirty side',base,(.22,.25,.28)),
    ('02-lid','Upper housing | clean side',lid,(.37,.43,.48)),
    ('03-gasket','Perimeter gasket',gasket,(.06,.08,.08)),
    ('04-filter-frame','Cartridge frame',frame,(.85,.32,.06)),
    ('05-filter-media','28 pleats | simplified media',pleat,(.84,.69,.34))]
for i,(x,y) in enumerate(bolt,1):
    units += [(f'06-cap-screw-{i}',f'M5 concept cap screw {i}',boltshape(x,y),(.64,.69,.72)),
              (f'07-insert-{i}',f'Concept insert {i}',sleeve(x,y),(.74,.53,.26))]
report={'status':'Original portfolio concept, not validated for road use','units':'millimetres','parts':{},'interference_mm3':{}}
obs=[]
for id,label,shape,color in units:
    assert shape.isValid() and len(shape.Solids)==1,(id,len(shape.Solids))
    b=shape.BoundBox
    report['parts'][id]={'label':label,'volume_mm3':round(shape.Volume,3),'bounds_mm':[round(k,3) for k in (b.XMin,b.XMax,b.YMin,b.YMax,b.ZMin,b.ZMax)]}
    o=doc.addObject('Part::Feature','P'+id.replace('-','_'));o.Label=label;o.Shape=shape;o.addProperty('App::PropertyString','PartID','Portfolio').PartID=id
    try:o.ViewObject.ShapeColor=color
    except Exception:pass
    obs.append(o)
    m=MeshPart.meshFromShape(Shape=shape,LinearDeflection=.16,AngularDeflection=.16,Relative=False)
    m.write(str(models/(id+'.stl')))
for a,b in itertools.combinations(units,2):
    it=a[2].common(b[2]).Volume
    if it>1e-4: report['interference_mm3'][a[0]+' × '+b[0]]=round(it,5)
print('Interference',report['interference_mm3'])
report['count']=len(units)
report['checks']={'valid_brep_solids':len(units),'pairwise_tests':len(units)*(len(units)-1)//2,'no_pairwise_interior_overlap':not bool(report['interference_mm3'])}
assert not report['interference_mm3']
for id,label,sh,col in units[:5]:
    assert sh.Volume>0
    sh.exportStep(str(models/(id+'.step')))
assy=Part.Compound([u[2] for u in units])
doc.recompute();doc.saveAs(str(p/'AeroBox-200.FCStd'))
assy.exportStep(str(p/'AeroBox-200.step'))
check=Part.read(str(p/'AeroBox-200.step'))
assert check.isValid() and len(check.Solids)==len(units)
assert abs(check.Volume-assy.Volume)<.05
bb=assy.BoundBox
report['assembly_bounds_mm']=[round(k,3) for k in (bb.XLength,bb.YLength,bb.ZLength)]
report['step_round_trip_solids']=len(check.Solids)
(p/'verification.json').write_text(json.dumps(report,indent=2)+'\n')
