# -*- coding: utf-8 -*-
__title__   = "18 - 3D Cutter"
__doc__     = """Version = 1.0
Date    = 01.01.2026
________________________________________________________________
Description:
A 3D Cutter tool that asks the user to pick floors 
and a detail/model line, then slices each floor in two using a 
Boolean cut and recreates them as fresh floors with the same type, 
level, and parameters.

________________________________________________________________
How-To:
1. Step 1...
2. Step 2...
3. Step 3...
________________________________________________________________
Author: Erik Frits (from LearnRevitAPI.com)"""

#IMPORTS
#--------------------------------------------------------------------------
from Autodesk.Revit.DB import *

#pyRevit
from pyrevit import forms, script, revit

#.NET Imports
import clr
clr.AddReference('System')
from System.Collections.Generic import List
clr.AddReference("PresentationCore")
clr.AddReference("WindowsBase")

from System.Windows.Media import SolidColorBrush, Color


# ╦  ╦╔═╗╦═╗╦╔═╗╔╗ ╦  ╔═╗╔═╗
# ╚╗╔╝╠═╣╠╦╝║╠═╣╠╩╗║  ║╣ ╚═╗
#  ╚╝ ╩ ╩╩╚═╩╩ ╩╚═╝╩═╝╚═╝╚═╝
#--------------------------------------------------------------------------
doc    = __revit__.ActiveUIDocument.Document #type:Document
uidoc  = __revit__.ActiveUIDocument          # __revit__ is internal variable in pyRevit
app    = __revit__.Application
output = script.get_output()                 # pyRevit Output Menu

#FUNCTIONS
#--------------------------------------------------------------------------
def get_floor_solid(floor):
    opt = Options()
    for geo in floor.get_Geometry(opt):
        if isinstance(geo, Solid) and geo.Volume > 0:
            return geo

def get_line_plane(line):
    crv = line.Location.Curve
    pt_start = crv.GetEndPoint(0)
    pt_end   = crv.GetEndPoint(1)
    pt_mid   = (pt_start + pt_end) / 2
    pt_mid   = XYZ(pt_mid.X, pt_mid.Y, pt_mid.Z + 10)
    return Plane.CreateByThreePoints(pt_start, pt_end, pt_mid)

def get_top_face(solid):
    for face in solid.Faces:
        try:
            if face.FaceNormal.IsAlmostEqualTo(XYZ.BasisZ):
                return face
        except:
            pass

def read_param_value(f_param):
    # Get Right Value
    value = None
    if f_param.StorageType == StorageType.String:
        value = f_param.AsString()
    elif f_param.StorageType == StorageType.Double:
        value = f_param.AsDouble()
    elif f_param.StorageType == StorageType.Integer:
        value = f_param.AsInteger()
    elif f_param.StorageType == StorageType.ElementId:
        value = f_param.AsElementId()
    return value

def get_original_p_values_as_dict(floor):
    # Save Original Values
    dict_floor_param = {}
    for param in floor.Parameters:
        # if param.IsReadOnly:
        #     continue  # todo Ensure not in group
        value = read_param_value(param)
        if value != None:
            dict_floor_param[param.Definition.Name] = value
    return dict_floor_param

def set_p_values(floor, dict_params):
    for param in floor.Parameters:
        try:
            current_param_value = read_param_value(param)
            param_name          = param.Definition.Name
            target_param_value  = dict_params[param_name]
            if current_param_value != target_param_value:
                param.Set(target_param_value)
        except:
            pass

# MAIN
#--------------------------------------------------------------------------
#0 Blue Brush color
blue_brush = SolidColorBrush(Color.FromArgb(255, 30, 144, 255))  # DodgerBlue

#1️⃣ Select Floors To Cut
from pyrevit import revit
with forms.WarningBar(title='Select Floor To Cut (Click Finish on top left corner when ready)', background = blue_brush):
    floors = revit.pick_elements_by_category(BuiltInCategory.OST_Floors)

#🚨 Ensure Floor Selection
if not floors:
    forms.alert("No Floors selected. please try again....", exitscript=True)

#2️⃣ Select Curve to Cut With and Create Planes!
with forms.WarningBar(title='Select Line To Cut With'):
    line = revit.pick_element_by_category(BuiltInCategory.OST_Lines)

# 🚨 Ensure Correct Line Selection
if type(line) not in [ModelLine, DetailLine]:
    forms.alert("Pick a straight Model Line.", exitscript=True)

#Line -> Plane
plane   = get_line_plane(line)
plane_b = Plane.CreateByNormalAndOrigin(-plane.Normal, plane.Origin)

# Start Transaction 🔓
t = Transaction(doc, __title__)
t.Start()  # 🔓

for floor in floors:
    try:
        #3️⃣ Prepare For Cut
        # Intersect: Floor 3D Geo  / Plane
        solid   = get_floor_solid(floor)

        #4️⃣ Cut Solid with Plane
        solid_half_a = BooleanOperationsUtils.CutWithHalfSpace(solid, plane)
        solid_half_b = BooleanOperationsUtils.CutWithHalfSpace(solid, plane_b)

        #5️⃣ Recreate New Floors
        top_face_a = get_top_face(solid_half_a)
        top_face_b = get_top_face(solid_half_b)

        # Prepare Data
        l_curve_loop_a  = top_face_a.GetEdgesAsCurveLoops()
        l_curve_loop_b  = top_face_b.GetEdgesAsCurveLoops()
        floor_type_id   = floor.GetTypeId()
        level_id        = floor.LevelId

        new_floor_half_a = Floor.Create(doc, l_curve_loop_a, floor_type_id, level_id	)
        new_floor_half_b = Floor.Create(doc, l_curve_loop_b, floor_type_id, level_id	)

        #6️⃣ Copy Parameters
        dict_floor_param = get_original_p_values_as_dict(floor)
        set_p_values(new_floor_half_a, dict_floor_param)
        set_p_values(new_floor_half_b, dict_floor_param)

        #8️⃣ Delete Original Floor
        doc.Delete(floor.Id) #watch out for hosted elements...

    except Exception as e:
        print("One of floors couldn't be cut. Floor ID: {}".format(floor.Id))
        print('Error Message:')
        import traceback
        print(traceback.format_exc())

t.Commit()  #🔒