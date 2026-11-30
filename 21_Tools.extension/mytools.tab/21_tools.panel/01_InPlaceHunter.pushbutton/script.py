# -*- coding: utf-8 -*-
__title__   = "01 - InPlace Hunter"
__doc__     = """Version = 1.3
Date    = 30.11.2026
________________________________________________________________
Description:
Finds all In-Place Families in your Revit model and shows them in a simple, clickable list.
Use this tool to quickly locate, review, and clean up in-place elements without searching manually.

________________________________________________________________
How-To:
1. Click In-Place Hunter in the pyRevit panel.
2. A report will appear listing all in-place elements.
3. Click any item in the list to zoom to that element in the model.
4. Review, clean up, or update the element as needed.
________________________________________________________________
Author: Nimisha"""

#IMPORTS
# --------------------------------------------------------------
#autodesk
from Autodesk.Revit.DB import FilteredElementCollector, FamilyInstance, ElementId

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

#FUNCTIONS
#-------------------------------------------
def get_in_place_elements():
    """ Function to get all FamilyInstance Elements and filter In-Place Elements """
    #1️⃣ Get All Elements
    elements = FilteredElementCollector(doc).OfClass(FamilyInstance).ToElements()
    
    #2️⃣ Find In-Place Elements
    in_place_elems = []
    for elem in elements:
        #🚨Try/Except to handle Elements without Types/Families
        try:
            elem_type_id = elem.GetTypeId()             # Get Type Id (Universal)

            if elem_type_id == ElementId.InvalidElementId:
                continue

            elem_type    = doc.GetElement(elem_type_id) # Convert ElementId to Element
            elem_family  = elem_type.Family             # Get Family
            if elem_family.IsInPlace:                # Check IsInPlace Property
                # print('InPlace Element:', elem.Id)
                in_place_elems.append(elem)
        except:
            pass
    return in_place_elems


#MAIN
#-------------------------------------------

# 1️⃣+ 2️⃣ Filter In-Place families
in_place_elems = get_in_place_elements()

#🚨Check if Inplace in the project
if not in_place_elems:
    forms.alert('No In-place Elements in the project. Great Job!!!', exitscript=True) #pyRevit ignores everything after this

# 3️⃣ Interactive report
output.print_md('## In-Place Element Report:')
output.print_md('---')

# 🚨Ensure model contains In-Place families
if not in_place_elems:
    output.print_md('✅ No in-place families found.')
else:
    output.print_md('**{} elements found** · {}'.format(
        len(in_place_elems),
        output.linkify([el.Id for el in in_place_elems], 'Select all')))

    rows = [[el.Category.Name if el.Category else '—',
            el.Symbol.Family.Name, output.linkify(el.Id)] for el in in_place_elems]

    output.print_table(table_data=rows, columns=['Category', 'Family', 'Element'])
#---------------------------------------------------------------------------