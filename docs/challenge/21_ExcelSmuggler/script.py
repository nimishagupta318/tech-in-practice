# -*- coding: utf-8 -*-
__title__   = "21 - Excel Smuggler (Export)"

# IMPORTS
#░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░
from Autodesk.Revit.DB import *
from pyrevit import forms, script
import datetime, os
import xlsxwriter

# VARIABLES
#░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░
doc    = __revit__.ActiveUIDocument.Document #type:Document
uidoc  = __revit__.ActiveUIDocument          # __revit__ is internal variable in pyRevit
output = script.get_output()                 # pyRevit Output Menu

# FUNCTIONS
#░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░

def gen_filename():
    """Generate a unique filename for the Excel File."""
    timestamp  = datetime.datetime.now().strftime('%Y%m%d%H%M%S')
    filename   = 'Sheet_Export_{}.xlsx'.format(timestamp)

    path_base      = os.path.dirname(os.path.abspath(__file__))
    path_dir_excel = os.path.join(path_base, 'Excel-Exports')

    #🚨 Ensure Excel Folder Exists! 
    if not os.path.exists(path_dir_excel):
        os.makedirs(path_dir_excel)

    return os.path.join(path_dir_excel, filename)


def write_excel_data(filename, data):
    """Write data to an Excel file."""
    
    # Create Excel File + WorkSheet
    with xlsxwriter.Workbook(filename) as workbook:

        # 🚨 Ensure File Is Created.
        try:
            worksheet = workbook.add_worksheet('Sheet_Export')

            # Create bold format for headers
            bold_format = workbook.add_format({'bold': True})

            # Write Data
            for row, row_data in enumerate(data):
                if row == 0:
                    worksheet.write_row(row, 0, row_data, bold_format)
                else:
                    worksheet.write_row(row, 0, row_data)

        except:
            forms.alert('Error writing Excel file. Please try again.\n\nSend this error to Devleoper. (Dont worry, nothing changed!)', exitscript=True)
            print('Send this error to Devleoper. (Dont worry, nothing changed!)')
            import traceback
            print(traceback.format_exc())


#MAIN
#░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░

# Get Sheets
#------------------------------
from pyrevit import forms
sheets = forms.select_sheets(title = 'Select Sheets to Export Data')

#🚨 Ensure Sheets Selected
if not sheets:
    forms.alert('No Sheets Selected. Please Try Again', exitscript=True)


# Get & Sort Data
#------------------------------
headers = ["Sheet ID", "Sheet Name", "Sheet Number", "Checked By", "Placed View Names"]
data = [headers,]

for sheet in sheets:
    # Gather Sheet Data
    sheet_id          = str(sheet.Id)
    sheet_name        = sheet.Name
    sheet_number      = sheet.SheetNumber
    sheet_check_by    = sheet.get_Parameter(BuiltInParameter.SHEET_CHECKED_BY).AsString()
    sheet_check_by    = sheet_check_by if sheet_check_by else '' #🚨 Solve if value is None
    placed_view_ids   = sheet.GetAllPlacedViews()
    placed_views      = [doc.GetElement(view_id) for view_id in placed_view_ids]
    placed_view_names = [view.Name for view in placed_views]
    placed_view_names = ','.join(placed_view_names)
    

    # Add Row Values to Data
    row = [sheet_id, sheet_name, sheet_number, sheet_check_by, placed_view_names]
    data.append(row)


# Export to Excel
#------------------------------
filename = gen_filename()
write_excel_data(filename, data)


# Report To Revit
#------------------------------
output.print_table(table_data = data[1:], 
                    columns=headers,
                    title="Sheet Export Report")