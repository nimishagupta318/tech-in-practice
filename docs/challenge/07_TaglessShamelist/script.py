# -*- coding: utf-8 -*-
__title__   = "07 - Tagless Shame-List"
__doc__     = """Version = 1.0
Date    = 13.04.2026
________________________________________________________________
Description:
Scans selected views for untagged Door elements and generates
a clickable report in the pyRevit output window. Each view
section lists missing-tag counts and links directly to the
offending elements — so you can't ignore them.

________________________________________________________________
How-To:
1. Run the script — a view selector dialog will appear.
2. Select one or more Floor Plan, Ceiling Plan, Section, or Elevation views to audit.
3. Review the output report — each untagged door is a clickable link that navigates to the element in Revit.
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

rvt_year = int(app.VersionNumber)          # this will tell us what version of revit this is. 2021 or 2022.....

cat = BuiltInCategory.OST_Doors
cat_tags = BuiltInCategory.OST_DoorTags

#FUNCTIONS
#🚨API changes before 2022!
def get_tagged_elem_ids(f_all_elem_tags):
    """Helper function to get tagged elem ids depending on revit API Version."""
    if rvt_year > 2021:
        return [elem_id for tag in f_all_elem_tags for elem_id in tag.GetTaggedLocalElementIds()]
    else:
        return [tag.GetTaggedLocalElement().ID for tag in f_all_elem_tags]

# ╔╦╗╔═╗╦╔╗╔
# ║║║╠═╣║║║║
# ╩ ╩╩ ╩╩╝╚╝
#░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░
#1️⃣Get views
selected_views = forms.select_views(title='Select Legend Views', filterfunc=lambda x: x.ViewType in [ViewType.FloorPlan, ViewType.CeilingPlan, ViewType.Section, ViewType.Elevation])

#🚨 Ensure selected views
if not selected_views:
    forms.alert('No view selected. Please try again', exitscript=True)

output.print_md('# Tagless Sheetlist for {}'.format(cat))
for view in selected_views:
    #2️⃣ GET ALL ELEMENTS AND TAGS (IN VIEW)
    all_elems = FilteredElementCollector(doc, view.Id).OfCategory(cat).WhereElementIsNotElementType().ToElements()
    all_elem_tags = FilteredElementCollector(doc, view.Id).OfCategory(cat_tags).WhereElementIsNotElementType().ToElements()

    if not all_elems:
        continue

    if not all_elem_tags:
        continue

    #3️⃣ FIND ALL MISSING TAG ELEMENTS
    tagged_elem_ids = get_tagged_elem_ids(all_elem_tags) #🚨API changes before 2022!
    untagged_elems        = [elem       for elem  in all_elems if elem.Id not in tagged_elem_ids]
    untagged_elem_ids     = [elem.Id    for elem  in untagged_elems]
    untagged_elem_ids_str = [str(el_id) for el_id in untagged_elem_ids]

    #4️⃣ CREATE REPORT
    #Print View
    view_name = '{} ({})'.format(view.Name,view.ViewType)
    link_view = output.linkify(view.Id, view.Name)
    output.print_md("### View: {}".format(link_view))
    output.print_md('**Missing Tag Elements: {}**'.format(len(untagged_elems)))

    #print untagged elements
    for elem in untagged_elems:
        cat_name = elem.Category.Name
        elem_type_id = elem.GetTypeId()
        elem_type = doc.GetElement(elem_type_id)
        family = elem_type.Family

        elem_name = '{}: {}_{}'.format(cat_name, family.Name,elem.Name)
        link = output.linkify(elem.Id, elem.Name)
        output.print_md(' - {}'.format(link))
    output.print_md('---')

#███████████████████████████████████████████████████████████████████████████
# Happy Coding!