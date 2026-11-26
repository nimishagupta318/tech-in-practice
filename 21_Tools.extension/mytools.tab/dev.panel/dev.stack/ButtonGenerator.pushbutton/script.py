# -*- coding: utf-8 -*-
__title__   = "Buttons Generator"
__doc__     = """Version = 1.0
Date    = 26.11.2026
________________________________________________________________
Description:
Quick pyRevit Buttons Generator with a friendly UI form.
(original Script by EF)
________________________________________________________________
How-To:
- Create buttons (+Add Row)
- Pick Button Types 
- Write desired names
- Click Create (Buttons go to Dev.panel)
________________________________________________________________
Updates By: Nimisha"""

# IMPORTS
# ---------------------------------------------------------------------------
import os, re, json, shutil, webbrowser
from pyrevit import script, forms
from _paths import PATH_TEMPLATE_BASIC, PATH_TEMPLATE_WPF, get_path_dev_panel     # lib/_paths.py

# WPF Imports (pyrevit.forms above already loaded the WPF assemblies)
from System                       import Action, Uri
from System.Windows               import Window, Visibility
from System.Windows.Controls      import Control
from System.Windows.Input         import Key, Keyboard, ModifierKeys
from System.Windows.Media.Imaging import BitmapImage


#  ╦  ╦╔═╗╦═╗╦╔═╗╔╗ ╦  ╔═╗╔═╗
#  ╚╗╔╝╠═╣╠╦╝║╠═╣╠╩╗║  ║╣ ╚═╗
#   ╚╝ ╩ ╩╩╚═╩╩ ╩╚═╝╩═╝╚═╝╚═╝ VARIABLES
# ---------------------------------------------------------------------------
PATH_BASE      = os.path.dirname(__file__)
PATH_XAML      = os.path.join(PATH_BASE, 'Form.xaml')
PATH_ICON      = os.path.join(PATH_BASE, 'icon_pyrevit.png')
PATH_DEV_PANEL = get_path_dev_panel(__file__)        # Dev.panel of this button's tab (created on Create)
PATH_TARGET_PANEL = os.path.join(os.path.dirname(PATH_DEV_PANEL), '21_tools.panel')


# ╔╦╗╦ ╦╔═╗╔═╗╔═╗
#  ║ ╚╦╝╠═╝║╣ ╚═╗
#  ╩  ╩ ╩  ╚═╝╚═╝ BUTTON TYPES
# ---------------------------------------------------------------------------
class Kind(object):
    """One button type. name = type button UI_type_<name> in Form.xaml"""
    def __init__(self, name, suffix, base, label=None, template=None, max_children=0):
        self.name         = name
        self.suffix       = suffix                   # folder ending: '.stack'
        self.base         = base                     # default row name: 'Stack' -> Stack-1, Stack-2 ...
        self.label        = label or name            # text next to the type buttons
        self.template     = template                 # folder copied for PushButton / WPF
        self.max_children = max_children             # nested buttons (chips) it holds, 0 = none

PUSH     = Kind('PushButton', '.pushbutton', 'Button', template=PATH_TEMPLATE_BASIC)
WPF      = Kind('WPF',        '.pushbutton', 'WPF',    template=PATH_TEMPLATE_WPF)
URL      = Kind('URLButton',  '.urlbutton',  'URL',    label='URL')
STACK    = Kind('Stack',      '.stack',      'Stack',  max_children=3)
PULLDOWN = Kind('Pulldown',   '.pulldown',   'Menu',   max_children=99)    #lazy: pyRevit has no limit, 99 = never full
KINDS    = (PUSH, WPF, URL, STACK, PULLDOWN)



# ╔═╗╦ ╦╔╗╔╔═╗╔╦╗╦╔═╗╔╗╔╔═╗
# ╠╣ ║ ║║║║║   ║ ║║ ║║║║╚═╗
# ╚  ╚═╝╝╚╝╚═╝ ╩ ╩╚═╝╝╚╝╚═╝ FUNCTIONS
# ---------------------------------------------------------------------------
def show(flag):
    """True -> Visible, False -> Collapsed."""
    return Visibility.Visible if flag else Visibility.Collapsed


def create_button(path_parent, kind, name, children=(), url=''):
    """Create one button folder + its nested pushbuttons. Returns report lines, never raises."""
    folder_name = name + kind.suffix
    path_button = os.path.join(path_parent, folder_name)
    if os.path.exists(path_button):
        return ['[SKIP] "{}" already exists.'.format(folder_name)]

    try:
        if kind.template:                            # PushButton / WPF: copy template, set __title__
            shutil.copytree(kind.template, path_button, ignore=shutil.ignore_patterns('bundle.yaml'))  # its title would beat __title__
            path_script = os.path.join(path_button, 'script.py')
            with open(path_script, 'rb') as f:       # bytes + manual UTF-8: IronPython io.open ignores encoding
                text = f.read().decode('utf-8')
            text = re.sub(r'(?m)^__title__[^\r\n]*', u'__title__ = "{}"'.format(name), text, count=1)
            with open(path_script, 'wb') as f:
                f.write(text.encode('utf-8'))
        else:                                        # URL / Stack / Pulldown: plain folder
            os.makedirs(path_button)
        if kind in (URL, PULLDOWN):                  # these show their own icon
            shutil.copy(os.path.join(PUSH.template, 'icon.png'), path_button)
        if kind is URL:
            if '://' not in url and not url.startswith('mailto:'):
                url = 'https://' + url               # pyRevit can't open 'google.com'
            yaml = u'title: {}\nhyperlink: {}\n'.format(json.dumps(name), json.dumps(url))  # JSON string = valid YAML, escapes " and \
            with open(os.path.join(path_button, 'bundle.yaml'), 'wb') as f:
                f.write(yaml.encode('utf-8'))
    except Exception as e:
        return ['[ERR]  "{}": {}'.format(folder_name, e)]

    report = ['[OK]   {} "{}" {}'.format(kind.name, folder_name, url)]
    return report + [line for child in children for line in create_button(path_button, PUSH, child)]



# ╦═╗╔═╗╦ ╦
# ╠╦╝║ ║║║║
# ╩╚═╚═╝╚╩╝ FORM ROW
# ---------------------------------------------------------------------------
class Row(object):
    """One form row (RowTemplate in Form.xaml): name, type, chips (nested buttons) or URL."""

    def __init__(self, form, name, kind, children=()):
        self.form     = form
        self.kind     = kind
        self.children = []                           # nested button names, same order as the chips
        self.ui       = form.FindResource('RowTemplate').LoadContent()

        for k in KINDS:                              # k=k: each lambda keeps its own type
            getattr(self, 'UI_type_' + k.name).Click += lambda s, e, k=k: self.on_type_click(k)
        self.UI_remove.Click              += lambda s, e: form.remove_row(self)
        self.UI_name.TextChanged          += lambda s, e: self.set_error(None)
        self.UI_url.TextChanged           += lambda s, e: self.set_error(None)
        self.UI_chip_input.PreviewKeyDown += self.on_chip_keydown

        self.UI_name.Text = name
        for child in children:
            self.add_chip(child)
        self.set_type(kind)

    def __getattr__(self, name):
        """self.UI_x -> element x:Name="UI_x" in this row. Typo fails loud."""
        element = self.ui.FindName(name)
        if element is None:
            raise AttributeError(name)
        return element

    def set_type(self, kind):
        """Check the type button, show chips (Stack/Pulldown) or URL box.
        A default name follows the type: Button-1 -> Stack-1. Typed names stay."""
        base, _, number = self.UI_name.Text.rpartition('-')
        if kind is not self.kind and number.isdigit() and base in [k.base for k in KINDS]:
            self.UI_name.Text = self.form.unique_name(kind.base)
        self.kind = kind
        getattr(self, 'UI_type_' + kind.name).IsChecked = True
        self.UI_type_label.Text     = kind.label
        self.UI_chip_box.Visibility = show(kind.max_children)
        self.UI_url_box.Visibility  = show(kind is URL)
        self.refresh_chip_input()
        self.set_error(None)

    # CHIPS (nested buttons)
    #░░░░░░░░░░░░░░░░░░░░░░░░░
    def add_chip(self, text):
        """Add a chip. Skips empty text and duplicates (Windows names ignore case)."""
        text = text.strip()
        if not text or text.lower() in [c.lower() for c in self.children]:
            return
        chip = self.form.FindResource('ChipTemplate').LoadContent()
        chip.FindName('UI_chip_text').Text    = text
        chip.FindName('UI_chip_remove').Click += lambda s, e: self.remove_chip(text)
        self.UI_chip_wrap.Children.Insert(len(self.children), chip)    # chips sit before the input box
        self.children.append(text)
        self.refresh_chip_input()

    def remove_chip(self, text):
        index = self.children.index(text)            # chips are drawn in list order
        self.UI_chip_wrap.Children.RemoveAt(index)
        del self.children[index]
        self.refresh_chip_input()
        self.set_error(None)

    def flush_chip_input(self):
        """Typed text -> chips, commas split it: 'A, B' -> 2 chips. On Enter and on Create."""
        for part in self.UI_chip_input.Text.split(','):
            self.add_chip(part)
        self.UI_chip_input.Text = ''

    def refresh_chip_input(self):
        """Hide the chip input once the type is full (Stack = 3)."""
        self.UI_chip_input_box.Visibility = show(len(self.children) < self.kind.max_children)

    # ERROR + EVENTS
    #░░░░░░░░░░░░░░░░░░░░░░░░░
    def set_error(self, message):
        """Show message under Name with a red border. None clears it."""
        self.UI_name_error_text.Text  = message or ''
        self.UI_name_error.Visibility = show(message)
        if message:
            self.UI_name.BorderBrush = self.form.FindResource('DangerBrush')
        else:
            self.UI_name.ClearValue(Control.BorderBrushProperty)      # back to the TextBox style

    def on_type_click(self, kind):
        """Switch type, then put the cursor where this type needs typing."""
        self.set_type(kind)
        if kind is URL:
            self.form.focus_later(self.UI_url)
        elif kind.max_children:
            self.form.focus_later(self.UI_chip_input)

    def on_chip_keydown(self, sender, e):
        """Enter or comma = add chip(s). Backspace in an empty input = remove the last chip.
        Handled = True: the comma never lands in the text."""
        if e.Key in (Key.Enter, Key.OemComma):
            self.flush_chip_input()
            e.Handled = True
        elif e.Key == Key.Back and not self.UI_chip_input.Text and self.children:
            self.remove_chip(self.children[-1])
            e.Handled = True



# ╔═╗╔═╗╦═╗╔╦╗
# ╠╣ ║ ║╠╦╝║║║
# ╚  ╚═╝╩╚═╩ ╩ WPF FORM
# ---------------------------------------------------------------------------
class GeneratorForm(Window):
    """After Create: self.results = [(kind, name, children, url), ...]. None if cancelled."""

    def __init__(self):
        forms.wpf.LoadComponent(self, PATH_XAML)           # also wires Click="UIe_..." to methods below
        self.rows    = []
        self.results = None
        self.UI_title_icon.Source = BitmapImage(Uri(PATH_ICON))
        self.add_row(PUSH)
        self.add_row(STACK, ['BTN-A', 'BTN-B'])

    # ROWS
    #░░░░░░░░░░░░░░░░░░░░░░░░░
    def panel_names(self):
        """Button names in Dev.panel, lowercase, without type ending ('x.stack' -> 'x')."""
        if not os.path.isdir(PATH_DEV_PANEL):        # created on Create, may be missing here
            return set()
        return set(os.path.splitext(f)[0].lower() for f in os.listdir(PATH_DEV_PANEL))

    def unique_name(self, base):
        """First of base-1, base-2 ... free in the form and in Dev.panel."""
        taken = set(row.UI_name.Text.strip().lower() for row in self.rows) | self.panel_names()
        return next(n for n in ('{}-{}'.format(base, i) for i in range(1, 999)) if n.lower() not in taken)

    def add_row(self, kind=PUSH, children=()):
        row = Row(self, self.unique_name(kind.base), kind, children)
        self.rows.append(row)
        self.UI_rows.Children.Add(row.ui)
        self.UI_create_count.Text       = str(len(self.rows))
        self.UI_global_error.Visibility = Visibility.Collapsed       # a row fixes "add at least one row"
        return row

    def remove_row(self, row):
        self.rows.remove(row)
        self.UI_rows.Children.Remove(row.ui)
        self.UI_create_count.Text = str(len(self.rows))

    def focus_later(self, textbox):
        """Focus + select textbox after WPF finishes the click, else the clicked button keeps focus."""
        def run():
            textbox.Focus()
            textbox.SelectAll()                      # typing replaces the default text
        self.Dispatcher.BeginInvoke(Action(run))

    def find_problem(self, seen, kind, name, children, url):
        """First problem of one row as text, None if fine. seen = names of rows above."""
        BAD_CHARS = '\\/:*?"<>|'
        key    = name.lower()                        # pyRevit ids drop case + type ending: X.pushbutton = x.urlbutton
        bad    = sorted(set(c for c in name + ''.join(children) if c in BAD_CHARS))
        checks = [
            (not name,                                               'Enter a name for this row.'),
            (bad,                                                    u"Names can't contain: " + ' '.join(bad)),
            (any(n.lower().endswith(tuple(k.suffix for k in KINDS)) for n in [name] + children), 'Leave out ".pushbutton", ".stack" ...: Type adds it.'),
            (any(re.match(r'(con|prn|aux|nul|com\d|lpt\d)(\.|$)', n, re.I) for n in [name] + children), 'Windows reserves this name (CON, NUL, COM1 ...).'),
            (key in seen,                                            'Duplicate name: already used in another row.'),
            (kind is PULLDOWN and not children,                      'Pulldown needs at least 1 nested button.'),
            (kind is STACK and not 2 <= len(children) <= STACK.max_children, 'Stack needs 2 or 3 nested buttons.'),
            (kind is URL and not url,                                'URL Button needs a URL.'),
            (key in self.panel_names(),                              'Name already exists in Dev.panel.')]
        seen.add(key)
        return next((message for failed, message in checks if failed), None)

    # EVENTS (wired in Form.xaml)
    #░░░░░░░░░░░░░░░░░░░░░░░░░
    def UIe_title_drag(self, sender, e):    self.DragMove()
    def UIe_cancel(self, sender, e):        self.Close()
    def UIe_add_row(self, sender, e):       self.focus_later(self.add_row().UI_name)
    def UIe_link_navigate(self, sender, e): webbrowser.open(e.Uri.AbsoluteUri)

    def UIe_window_keydown(self, sender, e):
        if e.Key == Key.Enter and Keyboard.Modifiers == ModifierKeys.Control:
            self.UIe_add_row(sender, e)              # Ctrl+Enter = click on "Add row"
            e.Handled = True

    def UIe_create(self, sender, e):
        """Check every row; problem rows show red. All fine -> close with results."""
        if not self.rows:
            self.UI_global_error.Text       = 'Add at least one row before creating.'
            self.UI_global_error.Visibility = Visibility.Visible
            return

        results, seen, bad_rows = [], set(), []
        for row in self.rows:
            children = []
            if row.kind.max_children:                # chips left from another type stay unused
                row.flush_chip_input()
                children = row.children
            item    = (row.kind, row.UI_name.Text.strip(), children, row.UI_url.Text.strip())
            problem = self.find_problem(seen, *item)
            row.set_error(problem)
            if problem:
                bad_rows.append(row)
            results.append(item)

        if bad_rows:
            bad_rows[0].UI_name.BringIntoView()      # fix everything, then Create again
            return
        self.results = results
        self.Close()



# ╔╦╗╔═╗╦╔╗╔
# ║║║╠═╣║║║║
# ╩ ╩╩ ╩╩╝╚╝ MAIN
# ---------------------------------------------------------------------------
form = GeneratorForm()
form.ShowDialog()
if not form.results:
    script.exit()                                    # user cancelled

get_path_dev_panel(__file__, create=True)            # creates Dev.panel if missing
report = [line for item in form.results for line in create_button(PATH_TARGET_PANEL, *item)]
script.get_output().print_md('### Generator Report')
print('\n'.join(report))

# Reload pyRevit to show buttons
from pyrevit.loader import sessionmgr        
sessionmgr.reload_pyrevit()


# ---------------------------------------------------------------------------
# 🚨 Learn how to leverage Claude Code for pyRevit
visit = 'www.LearnRevitAPI.com/join-ai-lab-pyrevit-g' #👈👈👈
