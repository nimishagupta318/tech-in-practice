# -*- coding: utf-8 -*-
__title__   = "14 - Workset Police"
__doc__     = """Version = 2.0
Date    = 2026.05.23
________________________________________________________________
Description:
Automatically assigns elements to the correct worksets based
on category and structural usage.

Rules:
- Doors, Windows           -> Architecture workset
- Structural Framing/Cols  -> Structure workset
- Walls, Floors, Roofs     -> Structure (if structural param)
                                Architecture (if not)
- Groups                   -> Groups workset

________________________________________________________________
How-To:
1. Open a workshared Revit model.
2. Run the script.
3. Review the output report for moved/skipped elements.
________________________________________________________________
Author:  21 Day challenge"""

# IMPORTS
from Autodesk.Revit.DB import *

#pyRevit
from pyrevit import forms, script, revit

#.NET Imports
import clr
clr.AddReference('System')
from System.Collections.Generic import List

# variables
#-----------------------------------------------------------
doc    = __revit__.ActiveUIDocument.Document
uidoc  = __revit__.ActiveUIDocument
app    = __revit__.Application
output = script.get_output()

# GUARDS
#-----------------------------------------------------------
# Firm workset name fragments (lowercase)
# Edit these to match your firm's workset naming convention.
WORKSET_ARCH_KEY   = 'architecture'
WORKSET_STR_KEY    = 'structure'
WORKSET_GROUPS_KEY = 'groups'


#FUNCTIONS
#-----------------------------------------------------------
def get_workset(worksets, keyword):
    """Return first workset whose name contains keyword (case-insensitive).
    Returns None if not found."""
    matches = [w for w in worksets if keyword.lower() in w.Name.lower()]
    return matches[0] if matches else None


def is_structural(elem):
    """Check structural usage via Revit API parameters rather than type name.
    Works for Walls, Floors, and Roofs."""
    # Walls: WALL_STRUCTURAL_USAGE_PARAM — 0 = Non-bearing, >0 = structural
    p = elem.get_Parameter(BuiltInParameter.WALL_STRUCTURAL_USAGE_PARAM)
    if p is not None:
        return p.AsInteger() != 0

    # Floors: FLOOR_PARAM_IS_STRUCTURAL — 1 = structural
    p = elem.get_Parameter(BuiltInParameter.FLOOR_PARAM_IS_STRUCTURAL)
    if p is not None:
        return p.AsInteger() == 1

    # Roofs: no direct structural BIP — fall back to type name check
    # using narrow, explicit keywords to avoid false positives
    try:
        type_name = elem.Name.lower()
        return ('structural' in type_name and 'finish' not in type_name)
    except Exception:
        return False


def collect_by_categories(cat_list):
    """Collect non-type instances across multiple categories
    using native ElementMulticategoryFilter (no pyRevit wrapper)."""
    cat_ids = List[ElementId]([ElementId(c) for c in cat_list])
    multi_filter = ElementMulticategoryFilter(cat_ids)
    return FilteredElementCollector(doc)\
        .WherePasses(multi_filter)\
        .WhereElementIsNotElementType()\
        .ToElements()


def change_worksets(elements, target_workset, label=''):
    """Move elements to target_workset. Returns (moved_count, skipped list)."""
    moved   = 0
    skipped = []

    target_id = target_workset.Id.IntegerValue

    for el in elements:
        try:
            param = el.get_Parameter(BuiltInParameter.ELEM_PARTITION_PARAM)
            if param is None or param.IsReadOnly:
                skipped.append((el.Id, 'param None or read-only'))
                continue

            current_id = param.AsInteger()
            if current_id == target_id:
                continue  # already on correct workset

            param.Set(target_id)
            moved += 1

        except Exception as e:
            skipped.append((el.Id, str(e)))

    return moved, skipped


def print_report(label, moved, skipped):
    """Print a section summary to the pyRevit output window."""
    output.print_html(
        '<br><b>{}</b> &mdash; Moved: <span style="color:#68d391">{}</span> '
        '&nbsp;|&nbsp; Skipped: <span style="color:#fc8181">{}</span>'
        .format(label, moved, len(skipped))
    )
    for el_id, reason in skipped:
        output.print_html(
            '&nbsp;&nbsp;&nbsp;&#9888; El {} &mdash; {}'
            .format(output.linkify(el_id), reason)
        )


# MAIN
#-----------------------------------------------------------
# Guard 1: Workshared model check 
if not doc.IsWorkshared:
    forms.alert(
        'This model is not workshared.\nWorkset Police requires a workshared model.',
        title='Workset Police',
        exitscript=True
    )

# Collect all user worksets 
worksets = FilteredWorksetCollector(doc)\
    .OfKind(WorksetKind.UserWorkset)\
    .ToWorksets()

workset_arch   = get_workset(worksets, WORKSET_ARCH_KEY)
workset_str    = get_workset(worksets, WORKSET_STR_KEY)
workset_groups = get_workset(worksets, WORKSET_GROUPS_KEY)

#Guard 2: Required worksets must exist
missing = []
if not workset_arch:   missing.append('"{}"'.format(WORKSET_ARCH_KEY))
if not workset_str:    missing.append('"{}"'.format(WORKSET_STR_KEY))
if not workset_groups: missing.append('"{}"'.format(WORKSET_GROUPS_KEY))

if missing:
    forms.alert(
        'Could not find worksets containing: {}\n\n'
        'Edit the keyword constants at the top of the script '
        'to match your firm\'s workset names.'
        .format(', '.join(missing)),
        title='Workset Police',
        exitscript=True
    )

# Element collection
bic = BuiltInCategory

# Architecture-only categories (unambiguously non-structural)
arc_elems = list(collect_by_categories([
    bic.OST_Doors,
    bic.OST_Windows,
]))

# Structure-only categories (unambiguously structural)
str_elems = list(collect_by_categories([
    bic.OST_StructuralFraming,
    bic.OST_StructuralColumns,
]))

# Ambiguous categories: classified by structural API parameter
for elem in collect_by_categories([bic.OST_Walls, bic.OST_Floors, bic.OST_Roofs]):
    if is_structural(elem):
        str_elems.append(elem)
    else:
        arc_elems.append(elem)

# Groups: collect model groups only, skip detail groups
# Group.GroupType.Name check is unreliable — use Category instead.
# Detail groups have category OST_IOSDetailGroups; model groups have OST_IOSModelGroups.
groups = [
    g for g in FilteredElementCollector(doc).OfClass(Group).ToElements()
    if g.Category is not None
    and g.Category.Id == ElementId(BuiltInCategory.OST_IOSModelGroups)
]

#Print pre-run summary
output.print_html('<h3>&#128110; Workset Police — v2.0</h3>')
output.print_html(
    'Architecture workset: <b>{}</b><br>'
    'Structure workset: <b>{}</b><br>'
    'Groups workset: <b>{}</b>'
    .format(workset_arch.Name, workset_str.Name, workset_groups.Name)
)
output.print_html(
    '<br>Elements queued &mdash; '
    'Arch: <b>{}</b> &nbsp;|&nbsp; '
    'Str: <b>{}</b> &nbsp;|&nbsp; '
    'Groups: <b>{}</b>'
    .format(len(arc_elems), len(str_elems), len(groups))
)

# Transaction
t = Transaction(doc, 'Workset Police')
t.Start()
try:
    arc_moved,   arc_skip   = change_worksets(arc_elems, workset_arch,   'Architecture')
    str_moved,   str_skip   = change_worksets(str_elems, workset_str,    'Structure')
    grp_moved,   grp_skip   = change_worksets(groups,    workset_groups, 'Groups')
    t.Commit()

except Exception as e:
    if t.HasStarted() and not t.HasEnded():
        t.RollBack()
    output.print_html(
        '<br><span style="color:#fc8181"><b>Transaction failed and was rolled back.</b></span><br>{}'
        .format(str(e))
    )
    raise

# Output report
output.print_html('<br><b>--- Results ---</b>')
print_report('Architecture', arc_moved, arc_skip)
print_report('Structure',    str_moved, str_skip)
print_report('Groups',       grp_moved, grp_skip)

total_moved   = arc_moved + str_moved + grp_moved
total_skipped = len(arc_skip) + len(str_skip) + len(grp_skip)

output.print_html(
    '<br><b>Total moved: <span style="color:#68d391">{}</span> &nbsp;|&nbsp; '
    'Total skipped: <span style="color:#fc8181">{}</span></b>'
    .format(total_moved, total_skipped)
)