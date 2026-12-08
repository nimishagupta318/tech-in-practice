# -*- coding: utf-8 -*-
__title__   = "17 - Shared Param Smuggler"
__doc__     = """Version = 1.0
Date    = 01.01.2026
________________________________________________________________
Description:
Create a tool that can batch import shared parameters. 

Ask user what shared paramters to load, then a few additional settings like:
Instance or Type
Categories
Parameter Group
Varies by Group

And then import all of them at once saving a lot of time and nerves to our users.
________________________________________________________________
How-To:
1. Read shared param file
2. check loaded params
3. ask user to select params to import
4. ask settings: type/isntance, categories/param.groups
5. import shared params

________________________________________________________________
Author: 21 day challenge"""

# IMPORTS
#---------------------------------------------------------------
from Autodesk.Revit.DB import *

#pyRevit
from pyrevit import forms, script

#.NET Imports
import clr
clr.AddReference('System')
from System.Collections.Generic import List


#VARIABLES
#---------------------------------------------------------------
doc    = __revit__.ActiveUIDocument.Document #type:Document
uidoc  = __revit__.ActiveUIDocument          # __revit__ is internal variable in pyRevit
app    = __revit__.Application
output = script.get_output()                 # pyRevit Output Menu
rvt_year = int(app.VersionNumber)

#FUNCTIONS
#---------------------------------------------------------------
def get_loaded_parameters():
    """Function to get loaded parameters in Revit Project"""
    loaded = []
    bm = doc.ParameterBindings
    itor = bm.ForwardIterator()
    while itor.MoveNext():
        d = itor.Key
        loaded.append(d.Name)
    return loaded

def get_dict_of_shared_param_file(loaded):
    """Read default SharedParameterFite and return contents 
        as Dictionary white filtering already loaded parameters."""
    sp_file = app.OpenSharedParameterFile()
    f_dict_p_def = {}

    #🚨Ensure SharedParameter file
    if not sp_file:
        forms.alert("There is no SharedParameterFile selected. Please try again", exitscript=True)
    
    for group in sp_file.Groups:
        for p_def in group.Definitions:
            if p_def.Name not in loaded:
                key = '[{}] {}'.format(group.Name, p_def.Name)
                f_dict_p_def[key] = p_def

    #🚨Ensure Shared params
    if not f_dict_p_def:
        forms.alert("No SharedParameters available to load", exitscript=True)
    return f_dict_p_def

def ask_user_for_cat_set():
    #ask user to select categories
    all_cats = doc.Settings.Categories
    all_cats = [cat for cat in all_cats if cat.AllowsBoundParameters]
    #Instance/Type Categories
    dict_cats = {cat.Name: cat for cat in all_cats}

    selection = forms.SelectFromList.show(sorted(dict_cats.keys()), multiselect=True, title = 'Select Categories', button_name = 'Confirm')
    sel_cats = [dict_cats[cat_name] for cat_name in selection]

    #🚨Ensure user selection
    if not sel_cats:
        forms.alert("no category selected. Please try again", exitscript = True)
    #CategorySet
    f_cat_set = CategorySet()
    for cat in sel_cats:
        f_cat_set.Insert(cat)
    return f_cat_set

def get_user_param_sel():
    """Function to get user selected Parameters"""
    selection = forms.SelectFromList.show(sorted(dict_p_def.keys()), multiselect=True, title = __title__, button_name = 'ImportSharedParameter')
    #🚨Ensure user selection
    if not selection:
        forms.alert('No Shared Parameters selected to be imported. Please try again', exitscript=True)
    p_def_to_load = [dict_p_def[p_name] for p_name in selection]
    return p_def_to_load

#MAIN
#---------------------------------------------------------------
#🤖 Automate Your Boring Work Here
#1 check loaded parameters
loaded = get_loaded_parameters()

#2 read ShareParamter file
dict_p_def = get_dict_of_shared_param_file(loaded)

# TODO ensure SharedParameters (after filtering loaded)
#3 ask user to select parameters to import
p_def_to_load = get_user_param_sel()

#4 ask user for additional settings
sel_bindings = forms.alert("import as Instance/Type?", options=["Instance", "Type"])

#🚨Ensure user Selection
if not sel_bindings:
    forms.alert("no binidgs selected(Instacne/Type). Please try again", exitscript=True)

cat_set = ask_user_for_cat_set()

#4.3 bindings
binding = InstanceBinding(cat_set) if sel_bindings == 'Instance' else TypeBinding(cat_set)

# Version-safe approach:
if rvt_year < 2024:
    p_group = BuiltInParameterGroup.PG_ANALYSIS_RESULTS
else:
    p_group = GroupTypeId.AnalysisResults

#5 Import selected Shared Parameters
param_map = doc.ParameterBindings

t = Transaction(doc, "Shared Param Smuggler")
t.Start() #🔓
for p_def in p_def_to_load:
    try:
        param_map.Insert(p_def, binding, p_group)
    except:
        print('⚠️ Couldnot import {}parameter. Please double check'.format(p_def.Name))
        import traceback
        print(traceback.format_exc())

t.Commit() #🔒

# #6 Varies by group
# t = Transaction(doc, 'SetVariesByGroup')
# t.Start()

# binding_map = doc.ParameterBindings
# it          = binding_map.ForwardIterator()

# while it.MoveNext():
#     definition = it.Key

#     if 'EF' in definition.Name:
#         try:
#             definition.SetAllowVaryBetweenGroups(doc, True)
#             print('SetVaryByGroup: {}'.format(definition.Name))
#         except:
#             pass
#             #import traceback
#             #print(traceback.format_exc()) 
#             #> Param Doesn't Support VaryByGroup

# t.Commit()

#---------------------------------------------------------------