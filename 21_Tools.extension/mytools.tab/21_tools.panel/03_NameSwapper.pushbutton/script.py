# -*- coding: utf-8 -*-
__title__   = "03 - Name Swapper"
__doc__     = """Version = 1.0
Date    = 03.12.2026
________________________________________________________________
Batch rename selected Revit views using custom naming rules.
Add a prefix or suffix, find and replace specific text within
existing view names, and apply the changes across multiple
views in a single operation.

The tool automatically removes invalid characters and handles
duplicate view names to maintain valid Revit naming conventions.

________________________________________________________________
How-To:
1. Select the views you want to rename.
2. Enter an optional prefix and suffix.
3. Specify the text to find and its replacement.
4. Click Select to apply the naming rules.
5. Review the updated view names in the output window.

________________________________________________________________
Author: Nimisha"""

#IMPORTS
# --------------------------------------------------------------
#autodesk
from Autodesk.Revit.DB import *

#pyRevit
from pyrevit import script, forms, revit
from rpw.ui.forms import (FlexForm, Label, TextBox, Separator, Button)

#.NET imports
import clr
clr.AddReference('System')
from System.Collections.Generic import List

#VARIABLES
# --------------------------------------------------------------
doc    = __revit__.ActiveUIDocument.Document #type:Document
uidoc  = __revit__.ActiveUIDocument          # __revit__ is internal variable in pyRevit
app    = __revit__.Application
output = script.get_output()                 # pyRevit Output Menu

# Symbols Revit doesn't allow in view names
forbidden_symbols = "\:{}[]|;<>?`~"

#FUNCTIONS
#-------------------------------------------
#FUNCTION
def get_user_input():
    """Function to get user input with rpw.ui..forms.flexform"""
    components = [
        Label('Enter Prefix:'),     TextBox('prefix'),
        Label('Find:'),             TextBox('find'),
        Label('Replace:'),          TextBox('replace'),
        Label('Enter Suffix:'),     TextBox('suffix'),
        Separator(),
        Button('Rename')]
    form = FlexForm('Name Swapper', components)
    form.show()
    return form.values

#MAIN
#-------------------------------------------
# 1️⃣ Select Views
selected_views = forms.select_views()
# 🚨ensure user input
if not selected_views:
    forms.alert('No views selected. please select views', exitscript=True)

#2️⃣Define rules
user_input = get_user_input()

# 🚨Ensure user filled the form
if not user_input:
    forms.alert('No naming rules defined. Please try again.', exitscript=True)

PREFIX  = user_input['prefix']
FIND    = user_input['find']
REPLACE = user_input['replace']
SUFFIX  = user_input['suffix']

#3️⃣ Change view names
t = Transaction(doc, "Name Swapper - Rename Views")
t.Start()   #🔓
try:
    print('Renaming view names:')
    print('-'*50)

    for view in selected_views:
        old_name = view.Name
        new_name = old_name

        #Only Find/Replace if the user typed something in Find
        if FIND:
            new_name = PREFIX + new_name + SUFFIX
        
        # Add prefix and suffix (always)
        new_name = PREFIX + new_name + SUFFIX   

        #🚨 Clear forbidden symbols
        for sym in forbidden_symbols:
            if sym in new_name:
                new_name = new_name.replace(sym, '')
        #🚨 Ensure unique view names
        if new_name != old_name:
            for i in range(20):
                try: 
                    view.Name = new_name
                    break
                except Exception:
                    new_name += '*'   #if name already exists in model, then we add * and try again.
                
        #4️⃣ Report the change
        link_new_name = output.linkify(view.Id, view.Name)  # Clickable link to the view
        print('{} ➡️ {}'.format(old_name, link_new_name))

    t.Commit()   #🔒

except Exception as e:
    t.RollBack()  # ↩️ Undo everything if something goes wrong
    forms.alert('Something went wrong. No views were renamed.\n\n{}'.format(e))
