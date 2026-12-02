# -*- coding: utf-8 -*-
__title__   = "02 - Door Swing"
__doc__     = """Version = 1.1
Date    = 30.11.2026
________________________________________________________________
Description:
This tool checks the swing orientation of all doors in the project. 
It identifies whether each door is Mirrored or Regular and writes the result into the Comments parameter of the door.
Note: doors inside groups are skipped, and existing Comments are overwritten.
________________________________________________________________
How-To:
1. Open your Revit project.
2. Click Door Swing in the pyRevit panel.
3. The tool scans all doors in the model.
4. Each door is checked to see if it is Mirrored or Regular.
5. The result is written into the Comments parameter.
6. A summary report shows how many doors were updated.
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
#1️⃣ GET ALL DOORS
cat = BuiltInCategory.OST_Doors
all_doors = FilteredElementCollector(doc).OfCategory(cat).WhereElementIsNotElementType().ToElements()

# Counters for the summary report
count_mirrored = 0
count_regular  = 0
count_skipped  = 0

#🔓 Use Transaction To Allow Changes In The Project.
t = Transaction(doc, 'Door Swing - Write Comments')
t.Start()   #🔓
try: 
    for door in all_doors:
        #2️⃣ FIND DOOR SWING (.MIRRORED)
        value = 'Mirrored' if door.Mirrored else 'Regular'

        # Doors inside groups can't be edited individually, so they are skipped
        if door.GroupId == ElementId.InvalidElementId:
            #3️⃣ WRITE TO COMMENTS PARAMETER
            # Get Built-In Parameter
            param = door.get_Parameter(BuiltInParameter.ALL_MODEL_INSTANCE_COMMENTS)
            param.Set(value)
            # 🚨 Make sure the parameter exists and can be edited
            if param and not param.IsReadOnly:
                param.Set(value)
                if value == 'Mirrored':
                    count_mirrored += 1
                else:
                    count_regular += 1
            else:
                count_skipped += 1
        else:
            count_skipped += 1
    t.Commit()  #🔒 Confirm Changes
except Exception as e:
    t.RollBack()  # ↩️ Undo everything if something goes wrong
    forms.alert('Something went wrong. No changes were made.\n\n{}'.format(e))
    script.exit()

#4️⃣ SUMMARY REPORT
output.print_md('## Door Swing Report')
output.print_md('---')
output.print_md('🔁 **Mirrored:** {}'.format(count_mirrored))
output.print_md('✅ **Regular:** {}'.format(count_regular))
output.print_md('⏭️ **Skipped (in groups or locked):** {}'.format(count_skipped))