# -*- coding: utf-8 -*-
__title__   = "15 - Workset Grabber"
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
Author: 21 Day challenge"""

# IMPORTS
#░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░
from Autodesk.Revit.DB import *

#pyRevit
from pyrevit import forms, script

#.NET Imports
import clr
clr.AddReference('System')
from System.Collections.Generic import List


# variables
#-----------------------------------------------------------
doc    = __revit__.ActiveUIDocument.Document #type:Document
uidoc  = __revit__.ActiveUIDocument          # __revit__ is internal variable in pyRevit
app    = __revit__.Application
output = script.get_output()                 # pyRevit Output Menu




# MAIN
#-----------------------------------------------------------
#🤖 Automate Your Boring Work Here

#🚨 Ensure Worksharing Model!
if not doc.IsWorkshared:
    forms.alert('Project is not workshared! \nPlease Try again', exitscript=True)

# workset_table = doc.GetWorksetTable()

#1 get worksets
worksets = FilteredWorksetCollector(doc).OfKind(WorksetKind.UserWorkset).ToWorksets()
dict_worksets = {w.Name: w for w in worksets}

#2 ask user to select workset
sel_workset_names = forms.SelectFromList.show(sorted(dict_worksets.keys()), title = 'Select your workset', multiselect= True)
if sel_workset_names:
    sel_worksets = [dict_worksets[w_name] for w_name in sel_workset_names]
else:
    #🚨 Ensure Workset Selected
    forms.alert('No worksets selected. \nPlease try again.', exitscript=True)

#3 get workset elements(basic option)
list_workset_filter = [ElementWorksetFilter(workset.Id) for workset in sel_worksets]
list_filters = List[ElementFilter](list_workset_filter)
wk_filter = LogicalOrFilter(list_filters)
elem_ids = FilteredElementCollector(doc).WhereElementIsNotElementType().WhereElementIsViewIndependent().WherePasses(wk_filter).ToElementIds()

#🚨 Ensure Workset Elements
if not elem_ids:
    forms.alert('No workset elements found.\nPlease try again.', exitscript=True)

#4 Change Selection
List_el_ids = List[ElementId](elem_ids)
uidoc.Selection.SetElementIds(List_el_ids)