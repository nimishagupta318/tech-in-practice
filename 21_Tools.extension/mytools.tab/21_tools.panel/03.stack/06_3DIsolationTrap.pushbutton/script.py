# -*- coding: utf-8 -*-
#IMPORTS
# --------------------------------------------------------------
import datetime

#AUTODESK
from Autodesk.Revit.DB import *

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

view3d_type_id = doc.GetDefaultElementTypeId(ElementTypeGroup.ViewType3D)
all_groups = FilteredElementCollector(doc).OfClass(Group).ToElements()

#FUNCTIONS
#-------------------------------------------
def create_new_3d_view(isolate_ids):
        #⚠️ Single View
        new_view = View3D.CreateIsometric(doc, view3d_type_id)

        #Convert python list to .NET List!
        list_isolate_ids = List[ElementId](isolate_ids)

        #Isolate elements
        new_view.IsolateElementsTemporary(list_isolate_ids)
        new_view.ConvertTemporaryHideIsolateToPermanent()

        return new_view

#MAIN
#-------------------------------------------
#1️⃣ Get all groups
all_group_types = FilteredElementCollector(doc).OfClass(GroupType)
dict_group_types = {Element.Name.GetValue(g): g for g in all_group_types}

#🚨 Ensure Group Types
if not dict_group_types:
        forms.alert("No groups in the project. Try again", exitscript=True)

#2️⃣ User Input: Select groups
sel_group_type_names = forms.SelectFromList.show(dict_group_types.keys(), button_name='Select Group Types', title='Select Groups to Isolate', multiselect=True)

#🚨 Ensure UI Selection
if not sel_group_type_names:
        forms.alert("No groups selected. Select groups and try again!", exitscript=True)

#create list of selected group type names
sel_group_types = [dict_group_types[g_name] for g_name in sel_group_type_names]
#get all group instances of selected types
group_type_names = [Element.Name.GetValue(g) for g in sel_group_types]

#3️⃣ Choose view mode (asked before anything changes)
view_mode = forms.alert("Would you like Single / Multiple views?",
                        title='Select View Mode',
                        options=["Single View (all groups)", "Multiple Views (each)"])

if not view_mode:
        forms.alert("No view mode selected. Nothing was created.", exitscript=True)


#🔓 allow changes with Revit API
t = Transaction(doc, '3D Isolation Trap')
t.Start()     #🔓 Allow Changes

new_views = []
report_rows = []   # [view, number of groups, number of elements]

try:
        #4️⃣ Create and Isolate Single View/Multiple Views
        if view_mode == "Single View (all groups)":
                all_groups_to_isolate = [g for g in all_groups if g.Name in group_type_names] # Get and filter Group Instances
                keep_ids = [el_id for group in all_groups_to_isolate for el_id in group.GetMemberIds()] #Get Group Elements
                new_view = create_new_3d_view(keep_ids)
                new_view.Name = 'Isolated Groups' + datetime.datetime.now().strftime(" (%y%m%d_%H%M%S)")
                new_views.append(new_view)
                report_rows.append([new_view, len(all_groups_to_isolate), len(keep_ids)])


        elif view_mode == "Multiple Views (each)":
                for group_name in group_type_names:
                        # Get and filter Group Instances
                        all_groups_to_isolate = [g for g in all_groups if g.Name == group_name]
                        el_isolate_ids = [el_id for g in all_groups_to_isolate for el_id in g.GetMemberIds()]
                        #create new views
                        new_view = create_new_3d_view(el_isolate_ids)
                        new_view.Name = group_name + datetime.datetime.now().strftime(" (%y%m%d_%H%M%S)")
                        new_views.append(new_view)
                        report_rows.append([new_view, len(all_groups_to_isolate), len(el_isolate_ids)])
        t.Commit()
except Exception as e:
        t.RollBack()  # ↩️ Undo everything if something goes wrong
        forms.alert('Something went wrong. No views were created.\n\n{}'.format(e), exitscript=True)

#5️⃣ Open the first new view
if new_views:
        uidoc.ActiveView = new_views[0]

#6️⃣ Summary Report
output.print_md("## New 3D Views Report")
output.print_md("- **Mode:** {}".format(view_mode))
output.print_md("- **Views created:** {}".format(len(new_views)))
output.print_md("- **Groups isolated:** {}".format(sum(row[1] for row in report_rows)))
output.print_md("- **Elements isolated:** {}".format(sum(row[2] for row in report_rows)))

table_data = [[output.linkify(row[0].Id, row[0].Name), row[1], row[2]] for row in report_rows]
output.print_table(table_data=table_data, columns=['View', 'Groups', 'Elements'])
#---------------------------------------------------------------------------