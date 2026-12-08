# -*- coding: utf-8 -*-
__title__   = "01 - InPlace Hunter"
__doc__     = """Version = 1.0
Date    = 01.01.2026
________________________________________________________________
Description:
Finds all In-Place Families in your Revit model and shows them in a simple, clickable list.
Use this tool to quickly locate, review, and clean up in-place elements without searching manually.

________________________________________________________________
How-To:
1. Click InPlace Hunter in the pyRevit panel.
2. A report will appear listing all in-place elements.
3. Click any item in the list to zoom to that element in the model.
4. Review, clean up, or update the element as needed.
________________________________________________________________
Author: NG"""

#IMPORTS
#░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░
from Autodesk.Revit.DB import *

#pyRevit
from pyrevit import forms, script

#.NET Imports
import clr
clr.AddReference('System')
from System.Collections.Generic import List


#VARIABLES
#░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░
doc    = __revit__.ActiveUIDocument.Document #type:Document
uidoc  = __revit__.ActiveUIDocument          # __revit__ is internal variable in pyRevit
app    = __revit__.Application
output = script.get_output()                 # pyRevit Output Menu

#ONE WAY TO DO THE SCRIPT
#░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░

# #1️⃣ Get All Elements
# elements = FilteredElementCollector(doc).OfClass(FamilyInstance).ToElements()

# #2️⃣ Find In-Place Elements
# in_place_elems = []
# for elem in elements:
#     elem_type_id = elem.GetTypeId()             # Get Type Id (Universal)
#     elem_type    = doc.GetElement(elem_type_id) # Convert ElementId to Element
#     elem_family  = elem_type.Family             # Get Family
#     if elem_family.IsInPlace:                # Check IsInPlace Property
#         # print('InPlace Element:', elem.Id)
#         in_place_elems.append(elem)

# #3️⃣Create Interactive Report
# output.print_md('## In-Place Element Report:')
# output.print_md('---')



# for elem in in_place_elems():
#     cat_name = 'Category: ' + elem.Category.Name
#     #👉 Create Linkify Object
#     link = output.linkify(elem.Id, cat_name)  # Create Linkify (can be list of elem_ids too)
#     print(link)
#---------------------------------------------------------------------------

# Other way to do it:

#FUNCTIONS
#░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░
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
#░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░
#1️⃣+2️⃣ Get in place elements
in_place_elems = get_in_place_elements()

#🚨Check if Inplace in the project
if not in_place_elems:
    forms.alert('No In-place Elements in the project. Great Job!!!', exitscript=True) #pyRevit ignores everything after this

#3️⃣Create Interactive Report
output.print_md('## In-Place Element Report:')
output.print_md('---')

for elem in in_place_elems:
    cat_name = 'Category: ' + elem.Category.Name
    #👉 Create Linkify Object
    link = output.linkify(elem.Id, cat_name)  # Create Linkify (can be list of elem_ids too)
    print(link)

print('Execution is Finished')
print('There area {} In-Place Elements in the Project'.format(len(in_place_elems)))