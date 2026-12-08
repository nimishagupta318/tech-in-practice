# -*- coding: utf-8 -*-
__title__   = "11 - Dream Picker"
__doc__     = """Version = 1.0
Date    = 01.01.2026
________________________________________________________________
Description:
An element auditing tool that groups your current selection by 
Workset. It generates a formatted report displaying Category, 
Element Name, and clickable IDs for quick navigation.

Perfect for checking if elements are on the correct worksets 
without digging through the Properties palette one by one.

________________________________________________________________
How-To:
1. Select the elements you want to audit in the Revit model.
2. Run this tool from the pyRevit ribbon.
3. Review the organized tables in the output window.
4. Click on the blue 'Element ID' links to find specific elements back in your Revit views.
________________________________________________________________
Author: 21 day challenge"""

#IMPORTS
#---------------------------------------------------------------
#Auotdesk
from Autodesk.Revit.DB import *

#pyRevit
from pyrevit import revit, forms, script

#.NET Imports
import clr
clr.AddReference('System')
from System.Collections.Generic import List
from System import Int64


#VARIABLES
#---------------------------------------------------------------
doc    = __revit__.ActiveUIDocument.Document #type:Document
uidoc  = __revit__.ActiveUIDocument          # __revit__ is internal variable in pyRevit
app    = __revit__.Application
output = script.get_output()                 # pyRevit Output Menu

#Global variables
rvt_year = int(app.VersionNumber)

#FUNCTION
#---------------------------------------------------------------
def get_el_by_int_id(id_int):
    if rvt_year >= 2024:
        elem_id = ElementId(Int64(id_int))
    else:
        elem_id = ElementId(id_int)
    return doc.GetElement(elem_id)

#MAIN
#---------------------------------------------------------------
#🤖 Automate Your Boring Work Here


#1.Get User Selection
selection_ids = uidoc.Selection.GetElementIds()

if not selection_ids:
    forms.alert("Please select elements in the model first!", exitscript=True)

#2.Extract Data
element_data = []
workset_table = doc.GetWorksetTable()

for e_id in selection_ids:
    el = doc.GetElement(e_id)
    if not el: continue
    
    # Get Workset Name
    workset = workset_table.GetWorkset(el.WorksetId)
    ws_name = workset.Name if workset else "No Workset"
    
    # Get Category
    cat = el.Category.Name if el.Category else "Other"
    
    # Get Name (Type/Family Name)
    try:
        el_name = Element.Name.GetValue(el) # More robust way to get name
    except:
        el_name = "N/A"

    element_data.append({
        'Workset': ws_name,
        'Category': cat,
        'Name': el_name,
        'Id': el.Id
    })

#3.Sort Data by Workset
sorted_elements = sorted(element_data, key=lambda k: k['Workset'])

# 4. Define Table Printer
def print_workset_table(ws_name, data):
    # Using markdown for H2 Header
    output.print_md("## Workset: {}".format(ws_name))
    
    # Format data for the table
    formatted_rows = []
    for item in data:
        row = [
            item['Category'], 
            item['Name'], 
            output.linkify(item['Id'])
        ]
        formatted_rows.append(row)
    
    # Print the actual table
    output.print_table(
        table_data=formatted_rows, 
        columns=["Category", "Element Name", "Element ID"]
    )
    print("-----------------")

#5.Execute Grouping and Printing
print("WORKSET AUDIT REPORT")
print("=" * 50)

current_ws = None
temp_data = []

for item in sorted_elements:
    if item['Workset'] != current_ws:
        if current_ws is not None:
            print_workset_table(current_ws, temp_data)
        
        current_ws = item['Workset']
        temp_data = []
    
    temp_data.append(item)

#Print the last group
if temp_data:
    print_workset_table(current_ws, temp_data)