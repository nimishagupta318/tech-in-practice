# -*- coding: utf-8 -*-
__title__   = "03 - Name Swapper"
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
Author: Erik Frits (from LearnRevitAPI.com)"""

# IMPORTS
# ╦╔╦╗╔═╗╔═╗╦═╗╔╦╗╔═╗
# ║║║║╠═╝║ ║╠╦╝ ║ ╚═╗
# ╩╩ ╩╩  ╚═╝╩╚═ ╩ ╚═╝
#░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░
from Autodesk.Revit.DB import *

#pyRevit
from pyrevit import forms, revit, script



#.NET Imports
import clr
clr.AddReference('System')
from System.Collections.Generic import List


# VARIABLES
# ╦  ╦╔═╗╦═╗╦╔═╗╔╗ ╦  ╔═╗╔═╗
# ╚╗╔╝╠═╣╠╦╝║╠═╣╠╩╗║  ║╣ ╚═╗
#  ╚╝ ╩ ╩╩╚═╩╩ ╩╚═╝╩═╝╚═╝╚═╝
#░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░
doc    = __revit__.ActiveUIDocument.Document #type:Document
uidoc  = __revit__.ActiveUIDocument          # __revit__ is internal variable in pyRevit
app    = __revit__.Application
output = script.get_output()                 # pyRevit Output Menu
forbidden_symbols = "\:{}[]|;<>?`~"

#FUNCTION
def get_user_input():
    """Function to get user input with rpw.ui..forms.flexform"""
    from rpw.ui.forms import (FlexForm, Label, ComboBox, TextBox, Separator, Button, CheckBox)
    components = [
        Label('Enter Prefix:'),     TextBox('prefix'),
        Label('Find:'),             TextBox('find'),
        Label('Replace:'),          TextBox('replace'),
        Label('Enter Suffix:'),     TextBox('suffix'),
        Separator(),
        Button('Select')]
    form = FlexForm('Name Swapper:', components)
    form.show()

    return form.values


# MAIN
# ╔╦╗╔═╗╦╔╗╔
# ║║║╠═╣║║║║
# ╩ ╩╩ ╩╩╝╚╝
#░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░
#🤖 Automate Your Boring Work Here

# 1️⃣ Select views
# from pyrevit.forms import forms
selected_views = forms.select_views()

# 🚨ensure user input
if not selected_views:
    forms.alert('No views selected. please select views', exitscript=True)

#2️⃣Define rules

user_input = get_user_input()

# 🚨ensure user input
if not user_input:
    forms.alert('No naming rules defined. Please try again', exitscript=True)

PREFIX = user_input['prefix']
FIND = user_input['find']
REPLACE = user_input['replace']
SUFFIX = user_input['suffix']

# 3️⃣Change view name
t = Transaction(doc, __title__)
t.Start()   #🔓


print('Renaming view names:')
print('-'*50)
for view in selected_views:
    old_name = view.Name
    new_name = PREFIX  + old_name.replace(FIND, REPLACE) + SUFFIX

    #🚨Clear forbidden symbols (if any)
    for sym in forbidden_symbols:
        if sym in new_name:
            new_name = new_name.replace(sym, '')
    
    #🚨Ensure unique view name
    if new_name != old_name:
        for i in range(20):
            try:
                view.Name = new_name
                break
            except:
                new_name += '*'
                # print('Error! choose a unique name')
                # import traceback
                # print(traceback.format_exc())


    #4️⃣Report the change
    # Create Linkify Button
    link_new_name = output.linkify(view.Id, view.Name)  # Or it can take List Of ElementIds!
    print('{} ➡️ {}'.format(old_name, link_new_name) )


t.Commit()   #🔒


#███████████████████████████████████████████████████████████████████████████
# Happy Coding!
