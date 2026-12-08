# -*- coding: utf-8 -*-
__title__   = "13 - Floorify"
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

Author: 21 day challenge"""

#IMPORTS
#----------------------------------------------------------------
#Autodesk
from Autodesk.Revit.DB import *

#pyRevit
from pyrevit import forms, script, revit

#.NET Imports
import clr
clr.AddReference('System')
from System.Collections.Generic import List


#VARIABLES
#----------------------------------------------------------------
doc    = __revit__.ActiveUIDocument.Document #type:Document
uidoc  = __revit__.ActiveUIDocument          # __revit__ is internal variable in pyRevit
app    = __revit__.Application
output = script.get_output()                 # pyRevit Output Menu

rvt_year = int(app.VersionNumber)
#MAIN
#----------------------------------------------------------------

# 🔓 Transaction To Allow Changes
t = Transaction(doc, 'Floorify')
t.Start()  # 🔓


#1️⃣ Select Rooms
rooms = revit.pick_elements_by_category(BuiltInCategory.OST_Rooms)

#🚨Ensure user input
if not rooms:
    forms.alert("No Rooms Selected", exitscript=True)

# ensure room bounded
rooms = [room for room in rooms if room.Area]

if not rooms:
    forms.alert("No Bounded rooms slected.", exitscript=True)

#2️⃣ Select FloorType

#Prompt user selection
floor_types   = FilteredElementCollector(doc).OfClass(FloorType).ToElements()
dict_floors   = {Element.Name.GetValue(ft) : ft for ft in floor_types}
selection     = forms.SelectFromList.show(dict_floors.keys(), button_name='Select Floor Type', title='Floorify My Rooms')

#🚨Ensure user input
if not selection:
    forms.alert("No Floor Tpyes selected", exitscript=True)

#Get floor types
floor_type    = dict_floors[selection]
floor_type_id = floor_type.Id


table = []

for room in rooms:
    opts = SpatialElementBoundaryOptions()
    opts.SpatialElementBoundaryLocation = SpatialElementBoundaryLocation.Finish #Choose from (CoreBoundary, CoreCenter, Center, Finish)
    room_boundaries = room.GetBoundarySegments(opts)

    if rvt_year >= 2022:
            

        #4️⃣ Prepare List[CurveLoop]
        # Room -> Boundary -> Segment -> Curve -> CurveLoop -> List[CurveLoop]
        curve_loops = []
        for boundary in room_boundaries:
            curve_loop = CurveLoop()
            for seg in boundary:
                curve = seg.GetCurve()
                curve_loop.Append(curve)
            curve_loops.append(curve_loop)

        List_curve_loops = List[CurveLoop](curve_loops)


        #5️⃣ Create Floor (Different in API 21/22)
        level_id = room.LevelId
        new_floor = Floor.Create(doc, List_curve_loops, floor_type_id, level_id)

    elif rvt_year <2022:
        forms.alert("Revit older than 2022 is not supported.", exitscript=True)

    # Optionally: Change Parameter
    offset_cm = 100
    offset_ft = UnitUtils.ConvertToInternalUnits(offset_cm, UnitTypeId.Centimeters)

    p_offset  = new_floor.get_Parameter(BuiltInParameter.FLOOR_HEIGHTABOVELEVEL_PARAM)
    p_offset.Set(offset_ft)

    #6️⃣ Create Report
    room_name  = room.get_Parameter(BuiltInParameter.ROOM_NAME).AsString()
    link_room  = output.linkify(room.Id, room_name)
    link_floor = output.linkify(new_floor.Id, new_floor.Name)
    level      = doc.GetElement(level_id)
    area_m2    = UnitUtils.ConvertFromInternalUnits(room.Area, UnitTypeId.SquareMeters )

    data = [link_floor, link_room, area_m2,level.Name, offset_cm]
    table.append(data)

t.Commit()  #🔒


output.print_table(table_data=table,
    title="Floorify Report",
    columns=['Floor', 'Room', 'Area(m2)', 'Level', 'Offset (cm)'])
