# -*- coding: utf-8 -*-
__title__   = "02 - Door Swing"
__doc__     = """Version = 1.0
Date    = 05.03.2026
________________________________________________________________
Description:
This tool checks the swing orientation of all doors in the project. It identifies whether each door is Mirrored or Regular and writes the result into the Comments parameter of the door.
________________________________________________________________
How-To:
1. Open your Revit project.
2. Click Door Swing in the pyRevit panel.
3. The tool scans all doors in the model.
4. Each door is checked to see if it is Mirrored or Regular.
5. The result is written into the Comments parameter.
________________________________________________________________
Author: Design Technology team at fivD"""

# ╦╔╦╗╔═╗╔═╗╦═╗╔╦╗╔═╗
# ║║║║╠═╝║ ║╠╦╝ ║ ╚═╗
# ╩╩ ╩╩  ╚═╝╩╚═ ╩ ╚═╝
#░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░
from Autodesk.Revit.DB import *

#pyRevit
from pyrevit import forms, script

#.NET Imports
import clr
clr.AddReference('System')
from System.Collections.Generic import List


# ╦  ╦╔═╗╦═╗╦╔═╗╔╗ ╦  ╔═╗╔═╗
# ╚╗╔╝╠═╣╠╦╝║╠═╣╠╩╗║  ║╣ ╚═╗
#  ╚╝ ╩ ╩╩╚═╩╩ ╩╚═╝╩═╝╚═╝╚═╝
#░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░
doc    = __revit__.ActiveUIDocument.Document #type:Document
uidoc  = __revit__.ActiveUIDocument          # __revit__ is internal variable in pyRevit
app    = __revit__.Application
output = script.get_output()                 # pyRevit Output Menu

# ╔╦╗╔═╗╦╔╗╔
# ║║║╠═╣║║║║
# ╩ ╩╩ ╩╩╝╚╝
#░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░
#🤖 Automate Your Boring Work Here

# #PROOF OF CONCEPT

# #0️⃣ Pick Single Object
# from Autodesk.Revit.UI.Selection import ObjectType
# ref  = uidoc.Selection.PickObject(ObjectType.Element)
# door = doc.GetElement(ref)

# #2️⃣ FIND DOOR SWING (.MIRRORED)
# print(door.Mirrored)
# value = 'Mirrored' if door.Mirrored else 'Regular'

# #3️⃣ WRITE TO ANOTHER PARAMETER
# # Get Built-In Parameter
# param = door.get_Parameter(BuiltInParameter.ALL_MODEL_INSTANCE_COMMENTS)
# #🔓 Use Transaction To Allow Changes In The Project.
# t = Transaction(doc, 'ChangeName')
# t.Start()   #🔓
# param.Set(value)    
# t.Commit()  #🔒 Confirm Changes


#REFACTOR CODE

#1️⃣ GET ALL DOORS
cat = BuiltInCategory.OST_Doors
all_doors = FilteredElementCollector(doc).OfCategory(cat).WhereElementIsNotElementType().ToElements()

#🔓 Use Transaction To Allow Changes In The Project.
t = Transaction(doc, 'ChangeName')
t.Start()   #🔓

for door in all_doors:
    #2️⃣ FIND DOOR SWING (.MIRRORED)
    value = 'Mirrored' if door.Mirrored else 'Regular'

    if door.GroupId == ElementId.InvalidElementId:

        #3️⃣ WRITE TO ANOTHER PARAMETER
        # Get Built-In Parameter
        param = door.get_Parameter(BuiltInParameter.ALL_MODEL_INSTANCE_COMMENTS)
        param.Set(value)
        
    
t.Commit()  #🔒 Confirm Changes
#███████████████████████████████████████████████████████████████████████████
# Happy Coding!!