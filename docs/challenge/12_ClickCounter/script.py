# -*- coding: utf-8 -*-
__title__   = "12 - Click Counter"
__doc__     = """Version = 1.0
Date    = 04.05.2026
________________________________________________________________
Description:
Click Counter tool where we'll be able to set our numbering rules and then click through elements one by one to renumber them.
________________________________________________________________
Author:21 Day Challenge"""

#IMPORTS
# --------------------------------------------------------------
from Autodesk.Revit.DB import *

#pyRevit
from pyrevit import forms, script, revit
from rpw.ui.forms import (FlexForm, Label, ComboBox, TextBox, Separator, Button, CheckBox)

#.NET Imports
import clr
clr.AddReference('System')
from System.Collections.Generic import List


#VARIABLES
# --------------------------------------------------------------
doc    = __revit__.ActiveUIDocument.Document #type:Document
uidoc  = __revit__.ActiveUIDocument          # __revit__ is internal variable in pyRevit
app    = __revit__.Application
output = script.get_output()                 # pyRevit Output Menu

#MAIN
# --------------------------------------------------------------

dict_cats = {'Walls': BuiltInCategory.OST_Walls,
                'Floors': BuiltInCategory.OST_Floors,
                'Rooms': BuiltInCategory.OST_Rooms,
                'Generic models': BuiltInCategory.OST_GenericModel,
                'Doors': BuiltInCategory.OST_Doors,
                'Windows': BuiltInCategory.OST_Windows,
                'Areas': BuiltInCategory.OST_Areas}
#0 Numbering rules
components = [Label('Pick category'), ComboBox('category', dict_cats),
            Label('Parameter name'), TextBox('p_name', Text="DoorNumber"),
            Label('Prefix'), TextBox('prefix', Text ="B_"),
            Label('Count Start'), TextBox('count_start', Text="1"),
            Label('Suffix'), TextBox('suffix', Text="_WV"),
            Separator(), Button('Set Renumbering Rules')]

form = FlexForm('Click Counter Rules', components)
form.show()

#🚨 ensure user input
if not form.values:
    forms.alert('No naming rules provided. Please try again', exitscript=True)

try:
    input = form.values
    count_start = int(input['count_start'])
    prefix = input['prefix']
    suffix = input['suffix']
    p_name = input['p_name']
    cat = input['category']
except:
    forms.alert("Count start should be an integer....please try again", exitscript=True)

with forms.WarningBar(title = 'Select {} to renumber'.format(cat)):

    #1 Pick doors
    while True:
        elem = revit.pick_element_by_category(cat)
        if not elem:
            break

        #2 Create New value
        value = "{}{:02d}{}".format(prefix, count_start, suffix)
        count_start += 1

        # Transaction
        t = Transaction(doc, "Click Counter")
        t.Start()

        #3 Get shared parameter
        p_number = elem.LookupParameter(p_name)

        #🚨 Ensure parameter exists
        if not p_number:
            t.RollBack()
            forms.alert("missing shared parameter {}".format(p_name), exitscript=True)

        # Set new value
        p_number.Set(value)

        t.Commit()