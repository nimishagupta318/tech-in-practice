# -*- coding: utf-8 -*-
__title__   = "19 - Wall Splitter"
__doc__     = """Version = 1.0
Date    = 01.01.2026
________________________________________________________________
Description:
Placeholder for pyRevit .pushbutton.
Use it as a base for your new pyRevit tool.

________________________________________________________________
How-To:
1. Step 1...
2. Step 2...
3. Step 3...

________________________________________________________________
Author: 21 days challenge"""

# IMPORTS
#---------------------------------------------------------------
from Autodesk.Revit.DB import *

#pyRevit
from pyrevit import forms, script, revit

#.NET Imports
import clr
clr.AddReference('System')
from System.Collections.Generic import List


# VARIABLES
#---------------------------------------------------------------
doc    = __revit__.ActiveUIDocument.Document #type:Document
uidoc  = __revit__.ActiveUIDocument          # __revit__ is internal variable in pyRevit
app    = __revit__.Application
output = script.get_output()                 # pyRevit Output Menu

#GLOBAL VARIABLES
#---------------------------------------------------------------



# MAIN
#---------------------------------------------------------------

#1 Pick a Wall
wall = revit.pick_element_by_category(BuiltInCategory.OST_Walls)
if not wall:
    forms.alert("No wall selected. Please try again.", exitscript=True)

#2 Read Wall Layers/Materials
wall_type = wall.WallType #type: WallType
structure = wall_type.GetCompoundStructure()
layers = structure.GetLayers()

if len(layers) < 2:
    forms.alert("Selected WallType doesnt have enough layers.", exitscript=True)
t = Transaction(doc, __title__)
t.Start()
current_offset = 0
new_walls = []
total_width = wall_type.Width

for n, layer in enumerate(layers):
    # Read layer information
    
    #Skip membrane layer
    # function = layer.Function
    # if function == MaterialFunctionAssignment.Membrane:
    #     continue

    width_ft = layer.Width 
    width_mm = int(UnitUtils.ConvertFromInternalUnits(width_ft, UnitTypeId.Millimeters))

    #Ensure material or use generic
    mat_id = layer.MaterialId # what if no material...? then you get this: #ElementId.InvalidElementId
    mat = doc.GetElement(mat_id)
    mat_name = mat.Name if mat else 'Generic'

    #3 Generate Wall Type Name
    new_wall_type_name = "Apple {} Mango {}mm.".format(mat_name, width_mm)

    #4 Create /Get Existing 'New Wall Type'
    new_wall = None
    
    all_wall_types = FilteredElementCollector(doc).OfClass(WallType).ToElements()
    dict_wall_types = {}
    
    for wall_type in all_wall_types:
        name = Element.Name.GetValue(wall_type)
        dict_wall_types[name] = wall_type


    #4.1 Get existing walltype
    if new_wall_type_name in dict_wall_types:
        new_wall_type = dict_wall_types[new_wall_type_name]
        print("Found existing WallType: {}".format(new_wall_type_name))

    #4.2 Create new wall type
    else:
        new_wall_type = wall_type.Duplicate(new_wall_type_name)
        new_structure = CompoundStructure.CreateSimpleCompoundStructure([layer])
        new_wall_type.SetCompoundStructure(new_structure)
        print("New WallType created: {}".format(new_wall_type_name))
        dict_wall_types[new_wall_type_name] = new_wall_type

    #5 Define wall curves
    curve = wall.Location.Curve

    layer_center_from_face = current_offset + (width_ft / 2)
    offset = layer_center_from_face - (total_width / 2)
    if wall.Flipped:
        offset = -offset
    new_curve = curve.CreateOffset(offset, XYZ.BasisZ)

    #6 Create New Wall Instance(per layer)
    #Duplicate
    list_el_ids = ElementTransformUtils.CopyElement(doc, wall.Id, XYZ(0,0,0))
    new_wall_id = list(list_el_ids)[0]
    new_wall = doc.GetElement(new_wall_id)

    #Set curve/type
    new_wall.Location.Curve = new_curve
    new_wall.WallType = new_wall_type

    #Update Loop variable
    current_offset += layer.Width
    new_walls.append(new_wall)

    #7 Remove duplicate hosted elements
    if n != 0:
        el_ids = new_wall.GetDependentElements(ElementCategoryFilter(BuiltInCategory.OST_Doors))
        for el_id in el_ids:
            doc.Delete(el_id)

#8 Join new walls
for wall_a in new_walls:
    for wall_b in new_walls: 
        try:
            JoinGeometryUtils.JoinGeometry(doc, wall_a, wall_b)
        # except Exception as e:
        #     print(e)
        #     import traceback
        #     print(traceback.format_exc())
        except:
            pass


#9 Delete Original wall
doc.Delete(wall.Id)

t.Commit()
#---------------------------------------------------------------