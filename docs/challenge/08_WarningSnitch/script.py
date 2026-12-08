# -*- coding: utf-8 -*-
__title__   = "08 - Warning Snitch"
__doc__     = """Version = 1.0
Date    = 18.04.2026
________________________________________________________________
Description:
Collects all Revit model warnings, groups them by type, and
prints an interactive report table in the pyRevit output panel.
Each row shows the warning description, clickable element links,
element count, affected categories, and associated levels.

________________________________________________________________
How-To:
1. Run the tool — it reads all active warnings from the current document.
2. Select one or more warning types from the list dialog.
3. Review the generated report table in the pyRevit output panel.
4. Click the element links in the "Select" column to highlight the offending elements directly in the Revit canvas.
________________________________________________________________
Author: Erik Frits (from LearnRevitAPI.com)"""

#Imports
#--------------------------------------------------------------------------------------------
from Autodesk.Revit.DB import *

#pyRevit
from pyrevit import forms, script

#.NET Imports
import clr
clr.AddReference('System')
from System.Collections.Generic import List

#VARIABLES
#--------------------------------------------------------------------------------------------
doc    = __revit__.ActiveUIDocument.Document #type:Document
uidoc  = __revit__.ActiveUIDocument          # __revit__ is internal variable in pyRevit
app    = __revit__.Application
output = script.get_output()                 # pyRevit Output Menu

#MAIN
#--------------------------------------------------------------------------------------------

#1 Get all warnings
all_warnings = doc.GetWarnings() #this is the class of faliure messages in revit API

#2 Sort warnings by description
from collections import defaultdict
sorted_warnings = defaultdict(list)

for warn in all_warnings:
    #read Warnings Description
    desc = warn.GetDescriptionText()
    sorted_warnings[desc].append(warn)

#Ensure Warnings in Project
if  not sorted_warnings:
    forms.alert('No warnings in model!', exitscript=True)

#3 UI forms: select warning Types
sel_warn_names = forms.SelectFromList.show(sorted_warnings.keys(), button_name='Select', multiselect=True, title='Select Warning Types')

#Ensure user selection
if not sel_warn_names:
    forms.alert('Nothing selected.\nPlease try again', exitscript=True)


table_data = []
for warn_desc, list_warn in sorted_warnings.items():
    #Ensure Only Selected Warning Types
    if warn_desc not in sel_warn_names:
        continue

    for warn in list_warn:
        data = []
        #4 Get warning elements
        fail_el_ids = warn.GetFailingElements() #will give element id
        add_elem_ids = warn.GetAdditionalElements() #will give element id
        warn_el_ids = list(fail_el_ids) + list(add_elem_ids)
        warn_el = [doc.GetElement(e_id) for e_id in warn_el_ids]

        #Get Categories
        cats = {el.Category.Name for el in warn_el if el.Category}
        cats = ','.join(cats)

        #Get levels
        levels = []
        for el in warn_el:
            if el.LevelId and el.LevelId != ElementId.InvalidElementId:
                lvl = doc.GetElement(el.LevelId)
                levels.append(lvl.Name)
        levels = set(levels)
        levels = (','.join(levels))

        #Linkify
        link = output.linkify(warn_el_ids) # =desc[:100] means the number of characters you want to print
        #Add data to table
        data = [warn_desc, link, len(warn_el_ids), cats, levels]
        table_data.append(data)
    
#Print table
output.print_table(
    table_data=table_data,
    title = 'The Warning Snitch Report',
    columns=["Warning Type","Select", "Amount", "Categories, Levels"])

#--------------------------------------------------------------------------------------------
# END!