# -*- coding: utf-8 -*-
__title__   = "09 - Auto-Planner"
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
Author: Erik Frits (from LearnRevitAPI.com)"""

#Imports
#---------------------------------------------------------------------------------------------
from Autodesk.Revit.DB import *
from collections import defaultdict

#pyRevit
from pyrevit import forms, script

#.NET Imports
import clr
clr.AddReference('System')
from System.Collections.Generic import List
from System import Int64

#VARIABLES
#---------------------------------------------------------------------------------------------
doc    = __revit__.ActiveUIDocument.Document #type:Document
uidoc  = __revit__.ActiveUIDocument          # __revit__ is internal variable in pyRevit
app    = __revit__.Application
output = script.get_output()                 # pyRevit Output Menu

#Global variables
rvt_year = int(app.VersionNumber)
active_view = doc.ActiveView
offset_ft = UnitUtils.ConvertToInternalUnits(50, UnitTypeId.Centimeters)

#FUNCTION
#---------------------------------------------------------------------------------------------
def get_el_by_int_id(id_int):
    if rvt_year >= 2024:
        elem_id = ElementId(Int64(id_int))
    else:
        elem_id = ElementId(id_int)
    return doc.GetElement(elem_id)

#Function to get all room and sort based on their appartment number in department parameter. Returns Dictionary {app_number: list_rooms}
def get_sorted_app_rooms():
    #Get all rooms
    all_rooms = FilteredElementCollector(doc).OfCategory(BuiltInCategory.OST_Rooms).ToElements()
    f_dict_apps = defaultdict(list)

    #Sort rooms
    for room in all_rooms:
        p_dept = room.get_Parameter(BuiltInParameter.ROOM_DEPARTMENT)
        dept = p_dept.AsString()
        # Check if room is placed and has an area
        if dept and room.Area > 0:
            f_dict_apps[dept].append(room)
    return f_dict_apps

#Create new Boundingbox based on list of provided elements. Returns BoundingBoxXYZ
def create_combined_bb(f_list_rooms):
    # Use very large/small numbers to start
    bb_min = [1000000.0, 1000000.0, 0.0]
    bb_max = [-1000000.0, -1000000.0, 0.0]

    for room in f_list_rooms:
        # Get bounding box of the room in the context of the NEW view
        bb = room.get_BoundingBox(None) # Use None for model space or pass the new_view
        if not bb: continue 

        # Corrected Logic:
        # Check X
        if bb.Min.X < bb_min[0]: bb_min[0] = bb.Min.X
        if bb.Max.X > bb_max[0]: bb_max[0] = bb.Max.X
        
        # Check Y (Fixed the indices below)
        if bb.Min.Y < bb_min[1]: bb_min[1] = bb.Min.Y
        if bb.Max.Y > bb_max[1]: bb_max[1] = bb.Max.Y

    new_bb = BoundingBoxXYZ()
    # Apply the offset to create a margin around the apartment
    new_bb.Min = XYZ(bb_min[0] - offset_ft, bb_min[1] - offset_ft, 0)
    new_bb.Max = XYZ(bb_max[0] + offset_ft, bb_max[1] + offset_ft, 0)
    
    return new_bb

#Convert Units
def sum_rooms_m2(f_list_rooms):
    total_m2 = 0
    for room in f_list_rooms:
        m2 = UnitUtils.ConvertFromInternalUnits(room.Area, UnitTypeId.SquareMeters)
        m2 = round(m2, 2)
        total_m2 += m2
    return total_m2
#MAIN
#---------------------------------------------------------------------------------------------
#Check if there are any rooms in the model at all
all_rooms = FilteredElementCollector(doc).OfCategory(BuiltInCategory.OST_Rooms).ToElements()
if not all_rooms:
    forms.alert("No rooms found in the model. Please place rooms before running the script.", 
                title="Missing Rooms", exitscript=True)

# #Check if the 'Department' parameter is used
# dict_apps = defaultdict(list)
# for room in all_rooms:
#     p_dept = room.get_Parameter(BuiltInParameter.ROOM_DEPARTMENT)
#     dept = p_dept.AsString() if p_dept else None
#     # Check if room has department AND is placed (Area > 0)
#     if dept and room.Area > 0:
#         dict_apps[dept].append(room)
# if not dict_apps:
#     forms.alert("The 'Department' parameter is empty for all rooms.\n\n"
#                 "Please add Apartment numbers to the Department field of your rooms.", 
#                 title="Department Not Added", exitscript=True)

dict_apps = get_sorted_app_rooms()
if not dict_apps:
    forms.alert("No apartments in the model.", exitscript=True)
    
t = Transaction(doc, "new view")
t.Start()


#Iterate through groupped apartments
table_data = []
for app_number, list_rooms in dict_apps.items():

    #Create new FloorPlan for Apartments
    room = list_rooms[0]
    viewFamilyTypeId = doc.GetDefaultElementTypeId(ElementTypeGroup.ViewTypeFloorPlan)
    new_view = ViewPlan.Create(doc, viewFamilyTypeId, room.LevelId)

    #Calculate new BoundingBox
    new_bb = create_combined_bb(list_rooms)

    #Crop views
    new_view.CropBox = new_bb
    new_view.CropBoxVisible = True
    new_view.CropBoxActive = True

    #Prepare data for table
    room_ids = [r.Id for r in list_rooms]
    link_rooms = output.linkify(room_ids, "Select {} Rooms".format(len(room_ids)))
    link_view = output.linkify(new_view.Id, new_view.Name)

    total_m2 = sum_rooms_m2(list_rooms)
    data_row = [app_number, link_view, link_rooms, total_m2]
    table_data.append(data_row)

t.Commit()

#Print Auto-Planner Table
output.print_table(
    table_data=table_data,
    title="Auto-Planner Report",
    columns=['Apartment #', 'New View', 'Apartment Rooms', 'Total Area m²'],
    formats=['**{}**', '', '', '{}m²']
)
#---------------------------------------------------------------------------------------------
# Happy Coding!