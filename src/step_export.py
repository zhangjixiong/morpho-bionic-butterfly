from parts import *
from shapely.geometry.polygon import orient
from OCP.gp import gp_Pnt,gp_Vec
from OCP.BRepBuilderAPI import BRepBuilderAPI_MakePolygon,BRepBuilderAPI_MakeFace
from OCP.BRepPrimAPI import BRepPrimAPI_MakePrism
from OCP.BRepCheck import BRepCheck_Analyzer
from OCP.STEPControl import STEPControl_Reader,STEPControl_AsIs
from OCP.STEPCAFControl import STEPCAFControl_Writer
from OCP.TDocStd import TDocStd_Document
from OCP.TCollection import TCollection_ExtendedString as ES
from OCP.XCAFDoc import XCAFDoc_DocumentTool as xt,XCAFDoc_ColorGen
from OCP.TDataStd import TDataStd_Name
from OCP.Quantity import Quantity_Color, Quantity_TOC_sRGB
from OCP.IFSelect import IFSelect_RetDone
from OCP.TopAbs import TopAbs_SOLID
from OCP.TopExp import TopExp_Explorer
from OCP.BRepGProp import BRepGProp
from OCP.GProp import GProp_GProps
import os
os.chdir(OUT)
colours=dict(steel='536477',graphite='1e2939',silver='bfd4e5',copper='d15e25',gold='dfa64c',foil='1695b2')

def build(p,phase=1.48):
    org,t=poses(phase)[p.group]; rot=rect(1,t)
    def xyz(u,v,h):
        a=org+complex(u,v if p.plane=='front' else h)*rot
        return (a.real,h if p.plane=='front' else v,a.imag)
    def wire(ring):
        w=BRepBuilderAPI_MakePolygon()
        for u,v in list(ring.coords)[:-1]:w.Add(gp_Pnt(*xyz(u,v,p.lo)))
        w.Close();return w.Wire()
    poly=orient(p.poly,sign=1.);f=BRepBuilderAPI_MakeFace(wire(poly.exterior),True)
    for r in poly.interiors:f.Add(wire(r))
    vec=gp_Vec(gp_Pnt(*xyz(0,0,p.lo)),gp_Pnt(*xyz(0,0,p.hi)))
    solid=BRepPrimAPI_MakePrism(f.Face(),vec).Shape()
    assert BRepCheck_Analyzer(solid).IsValid(),p.name
    return solid

def export():
    filename='MORPHO_01.step';doc=TDocStd_Document(ES('BinXCAF'));tool=xt.ShapeTool_s(doc.Main());color=xt.ColorTool_s(doc.Main())
    ps=design();vol=0
    for p in ps:
        s=build(p);lb=tool.AddShape(s,False);TDataStd_Name.Set_s(lb,ES(p.name));vol+=p.poly.area*(p.hi-p.lo)
        rgb=[k/255. for k in bytes.fromhex(colours[p.mat])];color.SetColor(lb,Quantity_Color(*rgb,Quantity_TOC_sRGB),XCAFDoc_ColorGen)
    w=STEPCAFControl_Writer();w.SetNameMode(True);w.SetColorMode(True);assert w.Transfer(doc,STEPControl_AsIs);assert w.Write(filename)==IFSelect_RetDone
    r=STEPControl_Reader();assert r.ReadFile(filename)==IFSelect_RetDone;r.TransferRoots();s=r.OneShape();ex=TopExp_Explorer(s,TopAbs_SOLID);count=0;volume=0
    while ex.More():
        item=ex.Current();assert BRepCheck_Analyzer(item).IsValid(),count
        pr=GProp_GProps();BRepGProp.VolumeProperties_s(item,pr);assert pr.Mass()>0;volume+=pr.Mass();count+=1;ex.Next()
    assert count==len(ps) and abs(vol-volume)<1e-3
    data=dict(solid_count=count,valid=True,source_mm3=vol,readback_mm3=volume,crank_deg=1.48*RAD,bytes=Path(filename).stat().st_size)
    print(data);(OUT/'step_check.json').write_text(json.dumps(data,indent=2))
if __name__=='__main__':export()
