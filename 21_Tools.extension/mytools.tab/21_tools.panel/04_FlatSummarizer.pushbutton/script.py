# -*- coding: utf-8 -*-
__title__   = "04 - Flat Summarizer"
__doc__     = """Version = 1.0
Date    = 07.12.2026
________________________________________________________________
Description:
Aggregates room data by Building + Flat and calculates:
    - Total Living Area
    - Total Balcony Area
    - Room Count
Writes results back to room parameters so they can be used in tags and schedules.
________________________________________________________________
How-To:
1. Add required room parameters:
    - Building
    - Flat
2. Set room data:
    - Occupancy = Living or Balcony
    - Room Name contains Living or Bed (for counting)
3. Create output parameters:
    - [Sum m²] - Living
    - [Sum m²] - Balcony
    - RoomCount
4. Run the tool
5. Use tags/schedules to display results
________________________________________________________________
Author: Nimisha"""

#IMPORTS
# --------------------------------------------------------------
#autodesk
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

#SETTINGS
#-------------------------------------------
GROUP_PARAMS   = ['Building', 'Flat']     # Rooms with the same values = one apartment
TYPE_PARAM     = 'Occupancy'              # Parameter that says what kind of room it is

SUM_RULES = {                             # Room type ➡️ parameter for the total area
    'living':  '[Sum m²] - Living',       # (output parameters must be Area type)
    'balcony': '[Sum m²] - Balcony',
}

COUNT_PARAM    = 'RoomCount'              # Parameter for the room count (Text or Integer)
COUNT_KEYWORDS = ['living', 'bed']        # Room names containing these words are counted

#FUNCTIONS
#-------------------------------------------
def get_text(element, param_name):
    """Return a parameter's text value, or '' if it's missing or empty."""
    p = element.LookupParameter(param_name)
    if p and p.AsString():
        return p.AsString()
    return ''

#MAIN
#-------------------------------------------

#1️⃣ Get all placed rooms
all_rooms = FilteredElementCollector(doc).OfCategory(BuiltInCategory.OST_Rooms).ToElements()

rooms = []
for room in all_rooms:
    if room.Area > 0:          # Skip unplaced or unenclosed rooms
        rooms.append(room)

if not rooms:
    forms.alert('No placed rooms in this model.', exitscript=True)

#🚨 Check all parameters exist (before changing anything)
needed_params = GROUP_PARAMS + [TYPE_PARAM, COUNT_PARAM] + list(SUM_RULES.values())

missing = []
for name in needed_params:
    if not rooms[0].LookupParameter(name):
        missing.append(name)

if missing:
    forms.alert('Rooms are missing these parameters:\n\n{}'.format('\n'.join(missing)), exitscript=True)


#2️⃣ Group rooms by apartment
from collections import defaultdict
dict_flats = defaultdict(list)

for room in rooms:
    key_parts = []
    for name in GROUP_PARAMS:
        key_parts.append(get_text(room, name))

    if '' in key_parts:        # Skip rooms that don't belong to an apartment
        continue

    key = '_'.join(key_parts)
    dict_flats[key].append(room)

if not dict_flats:
    forms.alert('No apartment rooms found. Check the {} parameters.'.format(GROUP_PARAMS), exitscript=True)


#3️⃣ Calculate and write sums
t = Transaction(doc, 'Flat Summariser - Write Sums')
t.Start()   #🔓

try:
    print('Flat Summary:')
    print('-'*50)

    for key, list_of_rooms in dict_flats.items():

        # Start every total at 0
        totals = {}
        for room_type in SUM_RULES:
            totals[room_type] = 0
        room_count = 0

        for room in list_of_rooms:
            # Add area to the matching total
            room_type = get_text(room, TYPE_PARAM).lower()
            if room_type in totals:
                totals[room_type] += room.Area      # Internal units, no conversion needed

            # Count rooms by name
            room_name = room.get_Parameter(BuiltInParameter.ROOM_NAME).AsString() or ''
            for word in COUNT_KEYWORDS:
                if word in room_name.lower():
                    room_count += 1
                    break

        #4️⃣ Write results to every room in the apartment
        for room in list_of_rooms:
            for room_type, param_name in SUM_RULES.items():
                room.LookupParameter(param_name).Set(totals[room_type])

            p_count = room.LookupParameter(COUNT_PARAM)
            if p_count.StorageType == StorageType.String:
                p_count.Set(str(room_count))
            else:
                p_count.Set(room_count)

        #5️⃣ Report (convert to m² only for printing)
        report = []
        for room_type in totals:
            m2 = UnitUtils.ConvertFromInternalUnits(totals[room_type], UnitTypeId.SquareMeters)
            report.append('{}: {} m²'.format(room_type, round(m2, 2)))

        print('{} ➡️ {} | rooms: {}'.format(key, ' | '.join(report), room_count))

    t.Commit()  #🔒

except Exception as e:
    t.RollBack()  # ↩️ Undo everything if something goes wrong
    forms.alert('Something went wrong. No values were written.\n\n{}'.format(e))
#---------------------------------------------------------------------------