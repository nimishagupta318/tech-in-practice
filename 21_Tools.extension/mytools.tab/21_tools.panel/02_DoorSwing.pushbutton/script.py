# -*- coding: utf-8 -*-
__title__   = "02 - Door Swing"
__doc__     = """Version = 1.1
Date    = 30.11.2026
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
Author: Nimisha"""

#IMPORTS
# --------------------------------------------------------------
#autodesk
from Autodesk.Revit.DB import BuiltInCategory, FilteredElementCollector, Transaction, ElementId, BuiltInParameter, Document

#pyRevit
from pyrevit import script, revit, forms

#.NET imports
import clr
clr.AddReference('System')
from System.Collections.Generic import List

#VARIABLES
#-------------------------------------------
doc    = __revit__.ActiveUIDocument.Document #type:Document
uidoc  = __revit__.ActiveUIDocument          # __revit__ is internal variable in pyRevit
app    = __revit__.Application
output = script.get_output()                 # pyRevit Output Menu

#MAIN
#-------------------------------------------
#PROOF OF CONCEPT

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