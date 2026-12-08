# -*- coding: utf-8 -*-
__title__   = "04 - Flat Summarizer"
__doc__     = """Version = 1.0
Date    = 01.01.2026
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
Author: Erik Frits (from LearnRevitAPI.com)"""

# IMPORTS
#░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░
from Autodesk.Revit.DB import *

#pyRevit
from pyrevit import forms, script

#.NET Imports
import clr
clr.AddReference('System')
from System.Collections.Generic import List


# VARIABLES
#░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░
doc    = __revit__.ActiveUIDocument.Document #type:Document
uidoc  = __revit__.ActiveUIDocument          # __revit__ is internal variable in pyRevit
app    = __revit__.Application
output = script.get_output()                 # pyRevit Output Menu

# MAIN
#░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░
#🤖 Automate Your Boring Work Here


#1️⃣ Get all rooms
all_rooms = FilteredElementCollector(doc).OfCategory(BuiltInCategory.OST_Rooms).ToElements()
# print(all_rooms)


#2️⃣ Sort Rooms by Apartments
from collections import defaultdict
dict_flats = defaultdict(list)

for room in all_rooms:
    # Get Parameters
    #🚨 Verify Parameters Exist!
    try:
        building = room.LookupParameter("Building").AsString()
        flat = room.LookupParameter("Flat").AsString()
    except:
        forms.alert("Missing Room Parameter ['Building', 'Flat'].\nPlease verify and try again", exitscript=True)

    # if p_building and p_flat:
        #Reading parameter values
    # building = p_building.AsString()
    # flat = p_flat.AsString()
    
    if flat:
        key = "{}_{}".format(building, flat)
        # print(key)
        dict_flats[key].append(room)

#🚨 Ensure Appartment-Rooms in project
if not dict_flats:
    forms.alert("No Appartment Rooms. Please Verify and Try Again!", exitscript=True)

# Preview
# for k, v in dict_flats.items():
#     print(k, v)

t = Transaction(doc, "Flat Summariser")
t.Start() # 🔓



#3️⃣ Calculate Sums

for key, list_of_rooms in dict_flats.items():

    #SUM/COUNT Placeholders
    sum_m2_balcony = 0
    sum_m2_living = 0
    room_count = 0

    #DEV: SKIP ALL FLATS BUT ONE
    # if '100' not in key:
    #     continue

    #Calculate Sums/Counts
    for room in list_of_rooms:
        occupancy = room.get_Parameter(BuiltInParameter.ROOM_OCCUPANCY).AsString()
        if not occupancy: 
            print('Room is missing Occupancy parameter for correct calculation. Please verify room: {}'.format(output.linkify(room.Id)))
            continue

        #Get ROom Area in M2
        area_m2   = UnitUtils.ConvertFromInternalUnits(room.Area, UnitTypeId.SquareMeters)
        area_m2   = round(area_m2, 2)

        #Check Occupancy
        if occupancy.lower() == 'balcony':
            sum_m2_balcony += area_m2

        elif occupancy.lower() == 'living':
            sum_m2_living += area_m2

    # sum_m2_living = UnitUtils.ConvertFromInternalUnits(sum_ft_living, UnitTypeId.SquareMeters)
    # sum_m2_balcony = UnitUtils.ConvertFromInternalUnits(sum_ft_balcony, UnitTypeId.SquareMeters)
        
    # print('living: {}m2'.format(sum_m2_living))
    # print('balcony: {}m2'.format(sum_m2_balcony))

    # for room in list_of_rooms:
    #COunt Bedrooms
        room_name = room.get_Parameter(BuiltInParameter.ROOM_NAME).AsString().lower()
        if 'living' in room_name or 'bed' in room_name:
            room_count += 1


    # Convert SUMS to Internal Units 
    sum_sqft_living = UnitUtils.ConvertToInternalUnits(sum_m2_living, UnitTypeId.SquareMeters)
    sum_sqft_balcony = UnitUtils.ConvertToInternalUnits(sum_m2_balcony, UnitTypeId.SquareMeters)
    
    # Write Output Values
    for room in list_of_rooms:
        # Get Parameters 
        p_out_balcony = room.LookupParameter('[Sum m²] - Balcony') 
        p_out_living = room.LookupParameter('[Sum m²] - Living')
        p_out_count = room.LookupParameter('RoomCount')

        #🚨Ensure Output Parameters Exist
        if not p_out_balcony or p_out_living or p_out_count:
            forms.alert('Rooms missing output parameters [.....]', exitscript=True)

        #Write Output sums
        p_out_balcony.Set(sum_sqft_balcony)
        p_out_living.Set(sum_sqft_living)
        p_out_count.Set(str(room_count))

    # print('----/\----')

t.Commit() #🔒
# 4️⃣


#█████████████████████████████████████████████████████████████████████████
# Happy Coding!