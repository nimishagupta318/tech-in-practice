# -*- coding: utf-8 -*-
__title__   = "00 - Template"
__doc__     = """Version = 1.3
Date    = 30.11.2026
________________________________________________________________
Description:
Use this to start a new button
________________________________________________________________
How-To:
1. Copy to folder
2. rename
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

#FUNCTIONS
#-------------------------------------------


#MAIN
#-------------------------------------------

#---------------------------------------------------------------------------