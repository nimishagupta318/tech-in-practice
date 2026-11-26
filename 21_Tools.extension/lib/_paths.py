# -*- coding: utf-8 -*-
"""Common StarterKit paths for any tool in this extension.
Use:  from _paths import PATH_TEMPLATE_BASIC, get_path_dev_panel
(pyRevit puts lib/ itself on sys.path, so lib/__init__.py is never imported by tools)"""
import os

PATH_LIB            = os.path.dirname(os.path.abspath(__file__))
PATH_EXTENSION      = os.path.dirname(PATH_LIB)
PATH_TEMPLATES      = os.path.join(PATH_LIB, '_templates')
PATH_TEMPLATE_BASIC = os.path.join(PATH_TEMPLATES, '01_gen_basic.pushbutton')
PATH_TEMPLATE_WPF   = os.path.join(PATH_TEMPLATES, '01_gen_wpf.pushbutton')


def get_path_dev_panel(path_inside_tab, create=False):
    """Dev.panel of the tab that holds path_inside_tab (pass a button's __file__).
    create=True makes the folder when missing."""
    path_tab       = os.path.abspath(path_inside_tab).split('.tab' + os.sep)[0] + '.tab'
    path_dev_panel = os.path.join(path_tab, 'Dev.panel')
    if create and not os.path.isdir(path_dev_panel):
        os.makedirs(path_dev_panel)
    return path_dev_panel
