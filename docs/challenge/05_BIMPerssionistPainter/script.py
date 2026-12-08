# -*- coding: utf-8 -*-
__title__   = "05 - BIMpressionist Painter"
__doc__     = """Version = 1.0
Date    = 01.01.2026
________________________________________________________________
Description:
Applies color-based graphic overrides to walls in the active view by grouping them based on a selected property (e.g., wall type).
Generates a legend in the pyRevit output showing color mapping, element counts, and selection links for each group.

________________________________________________________________
How-To:

1. Open a supported view: (Floor Plan, Section, Elevation, 3D, etc.)

2. Run the tool from pyRevit.

3. The script will:
- Collect all visible walls in the active view
- Group them by Wall Type Name (modifiable in code)
- Apply unique color overrides per group

4. Review results:
- Walls are visually color-coded in the view
- A legend appears in the pyRevit output panel

5. Use the legend:
- Click "Select All" to isolate specific wall groups
- Identify inconsistencies or duplicates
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

#🧱 GET PATTERNS
all_patterns  = FilteredElementCollector(doc).OfClass(FillPatternElement).ToElements()
solid_pattern = [i for i in all_patterns if i.GetFillPattern().IsSolidFill][0]

# MAIN
#░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░

#1️⃣ Get View
active_view = doc.ActiveView
#🚨Ensure correct view type
vt = ViewType
allowed_view_types = [vt.FloorPlan, vt.CeilingPlan, vt.Elevation, vt.ThreeD, vt.EngineeringPlan, vt.AreaPlan, vt.Section, vt.Detail]
if active_view.ViewType not in allowed_view_types:
    forms.alert("Current Active view is not supported", exitscript=True)

#2️⃣ Get elements and sort based on Property/parameter values
from collections import defaultdict
dict_values = defaultdict(list)

walls = FilteredElementCollector(doc, active_view.Id).OfClass(Wall).ToElements()
for el in walls:
    param_value = el.Name         # change sorting rules here
    dict_values[param_value].append(el)

# 🚨Ensure Elements
if not dict_values:
    forms.alert("Couldnt find any elements with matching properties. Please try again!", exitscript=True)

#🔓 Allow Changes with Revit API
t = Transaction(doc, 'BIMpressionist Painter')
t.Start()   #🔓 Allow Changes

#3️⃣ Prepare library of colors
pastel_colors = [
    Color(244, 204, 204),  # soft red
    Color(252, 229, 205),  # peach
    Color(255, 242, 204),  # pale yellow
    Color(217, 234, 211),  # light green
    Color(208, 224, 227),  # light teal
    Color(201, 218, 248),  # soft blue
    Color(207, 226, 243),  # sky blue
    Color(217, 210, 233),  # lavender
    Color(234, 209, 220),  # pink mauve
    Color(221, 126, 107),  # muted coral
    Color(234, 153, 153),  # dusty rose
    Color(249, 203, 156),  # warm apricot
    Color(255, 229, 153),  # soft gold
    Color(182, 215, 168),  # sage green
    Color(162, 196, 201),  # desaturated teal
    Color(159, 197, 232),  # light azure
    Color(164, 194, 244),  # periwinkle
    Color(180, 167, 214),  # muted violet
    Color(213, 166, 189),  # dusty pink
    Color(204, 153, 153),  # muted brick
    Color(230, 184, 175),  # warm blush
    Color(244, 204, 163),  # soft sand
    Color(255, 217, 102),  # mellow yellow
    Color(147, 196, 125),  # soft green
    Color(118, 165, 175),  # muted cyan
    Color(109, 158, 235),  # calm blue
    Color(142, 169, 219),  # faded indigo
    Color(143, 170, 220),  # misty blue
    Color(194, 123, 160),  # dusty magenta
    Color(166, 77, 121),   # muted plum
    Color(221, 178, 165),  # pale terracotta
    Color(234, 209, 165),  # beige gold
    Color(255, 235, 156),  # light straw
    Color(200, 230, 201),  # pale mint
    Color(178, 223, 219),  # light aqua
    Color(187, 222, 251),  # pale sky
    Color(197, 202, 233),  # soft indigo gray
    Color(225, 190, 231),  # pastel purple
    Color(248, 187, 208),  # pastel pink
    Color(255, 204, 188),  # light coral
    Color(255, 224, 178),  # light orange
    Color(255, 245, 157),  # pastel yellow
    Color(220, 237, 200),  # light lime
    Color(178, 235, 242),  # pale cyan
    Color(179, 229, 252),  # airy blue
    Color(207, 216, 220),  # cool gray-blue
    Color(240, 240, 240),  # soft neutral gray
    Color(224, 224, 224),  # mid neutral gray
    Color(210, 210, 210),  # slightly darker gray
    Color(245, 230, 240)   # very light pink-gray
]

#📃 matching length of lists
while len(pastel_colors) < len(dict_values.keys()):
    pastel_colors += pastel_colors

if len(pastel_colors) > len(dict_values):
    pastel_colors = pastel_colors[:len(dict_values)]

table_data = []
count = 0

for key, list_walls in dict_values.items():
    color = pastel_colors[count]
    count += 1
    
    #4️⃣ graphic override settings

    #⚙️ CREATE OVERRIDE SETTINGS
    override_settings = OverrideGraphicSettings()

    #⚙️ SURFACE FOREGROUND (PATTERN + COLOR)
    override_settings.SetSurfaceForegroundPatternId(solid_pattern.Id)
    override_settings.SetSurfaceForegroundPatternColor(color)

    #⚙️ CUT FOREGROUND ( PATTERN + COLOR)
    override_settings.SetCutForegroundPatternId(solid_pattern.Id)
    override_settings.SetCutForegroundPatternColor(color)
    
    #5️⃣🎨 Override Element Graphics
    for wall in list_walls:
        #🚨 Ensure  can be Hidden
        if wall.CanBeHidden(active_view):
            active_view.SetElementOverrides(wall.Id, override_settings)
        else:
            print('Element ({}) cannot be overridden. Verify and report to developer.'.format(wall.Id))
        
    
    #6️⃣ Prepare legend report
    r, g, b = color.Red, color.Green, color.Blue
    #color swatch (HTML)
    swatch = '<div style="width:18px;height:18px;border:1px solid #999;border-radius:3px;background:rgb({0},{1},{2});"></div>'.format(r,g,b)

    #linkify "select all" (selects all types of walls of this group)
    ids = [w.Id for w in list_walls]
    select_link = output.linkify(ids, title='Select All')

    table_data.append([swatch, key, len(list_walls), select_link])

t.Commit()  #🔒 Confirm Changes

# --- Output ---
output.print_md("**Elements override Legend (View: {})** ".format(active_view.Name))

#print legend report
if table_data:
    output.print_table(table_data=table_data, columns=['Color', 'Name', 'Amount', 'select all'])

