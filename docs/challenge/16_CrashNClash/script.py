# -*- coding: utf-8 -*-
__title__   = "16 - Crash-n-Clash"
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

#1 get elems
category = BuiltInCategory.OST_PipeCurves
category_name = LabelUtils.GetLabelFor(category)

all_elems = FilteredElementCollector(doc)\
            .OfCategory(category)\
            .WhereElementIsNotElementType()\
            .ToElements()

#🚨Ensure elems
if not all_elems:
    forms.alert("No {} in Project. Please make some and then try!".format(category_name), exitscript=True)

table = []

#2 Find intersections
for elem in all_elems:
    try:

        #Get elem BoundingBox
        bb_elem = elem.get_BoundingBox(None)
        if not bb_elem:
            continue
        
        # quick filter - BoundingBox Interesection
        outline = Outline(bb_elem.Min, bb_elem.Max)

        bb_filter = BoundingBoxIntersectsFilter(outline)

        # slow filter - Element interesects element
        elem_filter = ElementIntersectsElementFilter(elem)
        #Get intersecting walls
        walls = FilteredElementCollector(doc)\
                    .OfClass(Wall)\
                    .WhereElementIsNotElementType()\
                    .WherePasses(bb_filter)\
                    .WherePasses(elem_filter)\
                    .ToElements()

        #3 Prepare table data
        if walls:
            link_elems = output.linkify(elem.Id, elem.Name)
            link_walls = [output.linkify(wall.Id, wall.Name) for wall in walls]
            link_walls = ', '.join(link_walls)

            elem_level = doc.GetElement(elem.LevelId)

            data = [link_elems, link_walls, elem_level.Name]
            table.append(data)
    except:
        print('There was an error: ')
        import traceback
        print(traceback.print_exc())
        print('Element will be skipped')
        
# Display table results
output.print_table( table_data=table, title= "crash-n-clash report",
                    columns= ["Pipe", "Intersecting walls", "pipe level"])
