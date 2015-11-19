"""Adds commands to existing qmenu"""
import nuke

def qmenu(menu=None):
    if not menu:
        menubar = nuke.menu('Nuke')
        menu = menubar.addMenu('&QMenu')

    menu.addSeparator()
    menu.addCommand('Qshot 3 beta wohoo!')