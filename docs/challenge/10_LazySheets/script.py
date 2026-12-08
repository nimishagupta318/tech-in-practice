# -*- coding: utf-8 -*-
__title__   = "10 - Lazy Sheets"
__doc__     = """Version = 1.0
Date    = 01.01.2026
________________________________________________________________
Description:
Automatically creates a new Sheet for every selected View. 
The tool filters for unplaced views, prompts for a Titleblock, 
centers the view on the sheet, and generates a final report.
________________________________________________________________
How-To:
1. Run the tool from the pyRevit toolbar.
2. Select the unplaced Views you wish to create sheets for.
3. Select the Titleblock to be used for the new sheets.
4. Wait for the Progress Bar to finish.
5. Review the generated report with clickable links to new sheets.
________________________________________________________________
Author: Erik Frits (from LearnRevitAPI.com)"""

# IMPORTS
#---------------------------------------------------------------
from Autodesk.Revit.DB import *

#pyRevit
from pyrevit import forms, script
from pyrevit.forms import ProgressBar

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

all_viewports = FilteredElementCollector(doc).OfClass(Viewport).ToElements()
random_sheet_id = FilteredElementCollector(doc).OfClass(ViewSheet).FirstElementId()

#FUNCTIONS
#-------------------------------------------------------------------------------
#🚨Ensure Viewports and Sheets in Project
if not all_viewports or not random_sheet_id:
    forms.alert('No Viewport or sheets in the project. please verify and try again.Ensure atleast one viewport and sheet in project', exitscript=True)
# function for filtering elements fro pyrevit.forms.select_views
def is_uplaced(f_view):
    placed_view_ids = [vp.ViewId for vp in all_viewports]
    if not Viewport.CanAddViewToSheet(doc, random_sheet_id, f_view.Id):
        return False
    if f_view.Id not in placed_view_ids and not f_view.IsTemplate:
        return True

# MAIN
#-------------------------------------------------------------------------------
#🤖 Automate Your Boring Work Here

#1️⃣select Views (Unplaced)
views = forms.select_views('Select views to place on sheets', filterfunc=is_uplaced )

#🚨 Ensure Views
if not views:
    forms.alert('No Views Selected. Please Try Again', exitscript=True)

#🔓 Transaction To Allow Changes
t = Transaction(doc, 'Lazy Sheets')
t.Start() #🔓 Allow Changes
#2️⃣Select Titleblocks
tb_id = forms.select_titleblocks(title='Select TitleBlock for new sheets')
#🚨 Ensure Title Block Selected
if not tb_id:
    forms.alert('No TitleBlock Selected Please Try Again. Please Try Again', exitscript=True)

with ProgressBar(cancellable=True) as pb:

    table_data =[]
    n_views = len(views)

    tb = None
    for n, view in enumerate(views):

        #3️⃣Create new sheets
        new_sheet = ViewSheet.Create(doc, tb_id)
        new_sheet.Name = view.Name

        #4️⃣Place views on Sheets

        #🚨Per formance boost: make sure you only get it once!
        if not tb:
            tb = FilteredElementCollector(doc, new_sheet.Id).OfCategory(BuiltInCategory.OST_TitleBlocks).WhereElementIsNotElementType().FirstElement()
            bb = tb.BoundingBox[new_sheet]
            centroid = (bb.Min + bb.Max)/2

        new_viewport = Viewport.Create(doc, new_sheet.Id, view.Id, centroid)

        #5️⃣Show final report
        sheet_name = '{} - {}'.format(new_sheet.SheetNumber, new_sheet.Name)
        link_view = output.linkify(view.Id, view.Name)
        link_sheet = output.linkify(new_sheet.Id, sheet_name)
        
        #🚨Ensure VIewTemplate Is Set
        view_template_id = view.ViewTemplateId
        if view_template_id == ElementId.InvalidElementId:
            vt_name = '-'
        else:
            view_template = doc.GetElement(view_template_id)
            vt_name = view_template.Name

        data = [link_sheet, link_view, view.ViewType, view.Scale, view.DetailLevel, vt_name]
        table_data.append(data)

        #➕Add ProgressBar
        if pb.cancelled:
            t.RollBack()
            forms.alert('Lazy Sheets Cancelled. No changes applied', exitscript=True)
            break
        else:
            pb.update_progress(n, n_views)

#Final Report
output.print_table(table_data=table_data, columns=['Sheet', 'View', 'Scale', 'Detail Level', 'Template'], title='Lazy Sheets')
t.Commit() #🔒 Confirm Changes