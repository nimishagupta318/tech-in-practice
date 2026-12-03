# -*- coding: utf-8 -*-
__title__   = "02 - Door Swing"
__doc__     = """Version = 1.2
Date    = 03.12.2026
________________________________________________________________
Description:
This tool checks the swing orientation of all doors in the project. 
For each door it records:
- Hand:     Flipped left/right compared to the original family?
- Facing:   Flipped in/out compared to the original family?
- Mirrored: Is the door geometry a mirror image of the family?
The result is written into the Comments parameter of each door.
Note: doors inside groups are skipped, and existing Comments are overwritten.
________________________________________________________________
How-To:
1. Open your Revit project.
2. Click Door Swing in the pyRevit panel.
3. The tool scans all doors in the model.
4. Each door's Hand, Facing and Mirrored state is written into Comments.
5. A summary report shows how many doors were updated.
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
count_updated = 0 
count_mirrored = 0
count_skipped  = 0

#🔓 Use Transaction To Allow Changes In The Project.
t = Transaction(doc, 'Door Swing - Write Comments')
t.Start()   #🔓
try:
    for door in all_doors:
        #2️⃣ READ DOOR STATE
        if door.HandFlipped:
            hand = "Flipped"
        else:
            door = "Original" #left/Right
        if door.FacingFlipped:
            dacing = "Flipped"
        else: facing = "Original"
        if door.Mirrored:
            mirror = "Yes"
        else:
            mirror = "No"

        value = 'Hand: {}| Facing: {}| Mirrored: {}'.format(hand, facing, mirror)

        # Doors inside groups can't be edited individually, so they are skipped
        if door.GroupId == ElementId.InvalidElementId:
            #3️⃣ WRITE TO COMMENTS PARAMETER
            # Get Built-In Parameter
            param = door.get_Parameter(BuiltInParameter.ALL_MODEL_INSTANCE_COMMENTS)
            # 🚨 Make sure the parameter exists and can be edited
            if param and not param.IsReadOnly:
                param.Set(value)
                count_updated +=1
                if door.Mirrored:
                    count_mirrored += 1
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

output.print_md('✅ **Doors Updated:** {}'.format(count_updated))
output.print_md('🔁 **Of which Mirrored:** {}'.format(count_mirrored))
output.print_md('⏭️ **Skipped (in groups or locked):** {}'.format(count_skipped))