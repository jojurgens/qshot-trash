from __future__ import division

__all__ = ['doPageTest', 'runAllPageTests']

import sys
import qshot
##import qshot.constants as c
import qshot.qt
from qshot.qt import QtGui, QtCore, Qt
QTest = qshot.qt._import_qtest()
##import qshot.config as CONFIG
from qshot.gui import main
##
##ROWNUMBER = 0

if qshot.TYPE_CHECKING:
	from qshot.gui import main
	from qshot.gui.pages.entity_page import EntityPage
	import qshot.qgrid as qg

if qshot._NAVIGATION_HELPER:
	from qshot.entities import _all as ents
	ents.shot_page.Page._qtTest
	ents.asset_page.Page._qtTest
	ents.project_page.Page._qtTest
	ents.user_page.Page._qtTest

"""

		self.sidebar.boxes[c.sb_asset_type].listWidget.selectByValue(
			1, 'Char', emitSignals=True
		)
"""
def doPageTest(page):
	# type: (EntityPage) -> None
	if not hasattr(qshot.qt, '_RUNNING_QTEST'):
		return

	if hasattr(page, '_qtTest'):
		# Run the custom tests first. These should ensure that something
		# is actually loaded in the grid when they finish
		result = page._qtTest() # type: ignore

	if hasattr(page, 'pageGrid'):
		view = page.pageGrid.view3()
		view.selectRows(0)
		QtGui.QApplication.processEvents() # ok
		QTest.mouseClick(view, Qt.RightButton)
		QtGui.QApplication.processEvents()

	if hasattr(page, 'sub_tabs') and page.sub_tabs:
		view = page.pageGrid.view3()
		# attempt to make SubTab visible by setting QSplitter sizes
		splitter = page.GUI.page_layout.centerSplitter
		hSplitSize = splitter.sizes()
		if hSplitSize[1] < 40:
			splitter.setSizes([hSplitSize[0]//2,hSplitSize[0]//2])
			QtGui.QApplication.processEvents()

		# attempt to make RightTab visible by setting QSplitter sizes
		splitter = page.GUI.page_layout.mainSplitter
		vSplitSize = splitter.sizes()
		QtGui.QApplication.processEvents()
		if vSplitSize[1] < 40:
			splitter.setSizes([vSplitSize[0]//2,vSplitSize[0]//2])
			QtGui.QApplication.processEvents()

		# todo: Fix load when tab is first shown
		for i, tab in enumerate(page.sub_tabs.tabs.values()):
			if not hasattr(qshot.qt, '_RUNNING_QTEST'):
				return
			page.sub_tabs.setCurrentWidget(tab)
			QtGui.QApplication.processEvents()
			view.clearSelection()
			view.selectRows(0)


def runAllPageTests(
	    window, # type: main.QshotWindow
	    callback=None,
	    noJusthisPage=None
	):
	from qshot.config.projects import default_projects
	from qshot.apps import qproject

	currentProject = window.project
	currentPageType = window.currentPage().page_type

	isinstance(window, main.QshotWindow)
	qshot.qt._RUNNING_QTEST = 'pages'

	def callbackMessage(text):
		if callable(callback):
			callback(text)

	def restore():
		window.setPage(currentPageType, currentProject)

	if window.project['id'] not in (
		default_projects['default']['id'],
		default_projects['alternate']['id'],
	):
		if qshot.database_config().sqlite:
			project = qshot.api.find('Project')[0]
		else:
			project = qshot.api.ProjectCache.get('kardemommeby')

		window.setProject(project)

	pages = [
		'Overview',
		'Asset',
		'Sequence',
		'Shot',
		'Version',
		qshot.constants.GALLERY,
		'Playlist',
		'Project',
		'User',
		'Task',
		'Note',
		'ColumnSchema',
		'Help',
	]
	if not qshot._MAC:
		pages.append('Render')

	if qshot.USERNAME in qshot.config.Permissions.show_taskwork_page:
		pages.append('TaskWork')
		pages.append('TaskWorkPivot')
		pages.append('Hours')

	# add all existing pages except...
	skip_pages = [
		'TaskWork', 'TaskWorkPivot',
		'Take', # a bit buggy, and doesn't matter
		'Department', 'Role', 'Position', 'Client', 'Service', 'ProjectService',
		'UserService', 'ProjectCost', 'SoftwareAssignment',
	]
	pages.extend([
		etyp for etyp in qproject.ENTITY_TYPES if etyp not in skip_pages
	])
	if '-sqlite' in sys.argv:
		window.setProject(default_projects['default'])
	else:
		window.setProject(default_projects['kardemommeby'])
	page = window.setPage('Slate')
	doPageTest(page)
	window.setProject(currentProject)

	for i, etyp in enumerate(pages):
		if not hasattr(qshot.qt, '_RUNNING_QTEST'):
			return
		callbackMessage('%i of %i: %s' % (i+1, len(pages), etyp))
		page = window.setPage(etyp)
		doPageTest(page)

	restore()
	callbackMessage('Done')


def processEvents():
	QtGui.QApplication.processEvents()