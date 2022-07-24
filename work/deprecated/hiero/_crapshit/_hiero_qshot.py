from __future__ import print_function
import os, sys # sys.version
import __main__
sys.path.append(r'C:\qvisten_pipeline\qshot-dev')
sys.path.append(r'S:\pipeline\external\python\site-packages-py26-64')
sys.path.append(r'C:\qvisten_pipeline\programfiles\rv\qvisten')
sys.path.insert(0, r'C:\qvisten_pipeline\programfiles\rv\qvisten\pyqt_py26_maya')
print('Added that shit')

import MySQLdb

if 0:
    import sip
    sip.setapi(u'QDate', 2)
    sip.setapi(u'QDateTime', 2)
    sip.setapi(u'QString', 2)
    sip.setapi(u'QTextStream', 2)
    sip.setapi(u'QTime', 2)
    sip.setapi(u'QUrl', 2)
    sip.setapi(u'QVariant', 2)
    from PyQt4 import QtGui, QtCore
    __main__.QT_VERSION = 'PyQt4'
else:
    from PySide import QtGui, QtCore
    __main__.QT_VERSION = 'PySide'

import qshot.qt
print(qshot.qt.__version__)

import qshot.gui.main
QSHOT = qshot.gui.main.QshotWindow()
#QSHOT.show()

QPAGE = QSHOT.currentPage()

import hiero.ui as hiero_ui
wm = hiero_ui.windowManager()

page = QPAGE.view().parent()
page.setWindowTitle("Qshot CutList")
page.setObjectName('qshot_cutlist')
wm.addWindow(page)

sideBar = QPAGE.sidebar
sideBar.setWindowTitle("q Search")
sideBar.setObjectName( 'qshot_search')
wm.addWindow(sideBar)

grid = QPAGE.view().parent()
grid.setWindowTitle("q Shots")
grid.setObjectName('qshot_grid')
wm.addWindow(grid)

notes = QPAGE.note_widget
notes.setWindowTitle('q Notes')
notes.setObjectName('qshot_notes')
wm.addWindow(notes)

explore = QPAGE.sub_tabs.tabs['Explore']
explore.setWindowTitle('q File Browser')
explore.setObjectName('qshot_explore')
wm.addWindow(explore)

versions = QPAGE.sub_tabs.tabs['Version']
versions.setWindowTitle('q Versions')
versions.setObjectName('qshot_shot_versions')
wm.addWindow(versions)

tasks = QPAGE.sub_tabs.tabs['Task']
tasks.setWindowTitle('q Tasks')
tasks.setObjectName('qshot_shot_tasks')
wm.addWindow(tasks)
##PAGE = QSHOT.currentPage()
##    PAGE = QSHOT.currentPage()
##    sideBar = PAGE.sidebar
##    grid = PAGE.view().parent()
##    notes = PAGE.note_widget
