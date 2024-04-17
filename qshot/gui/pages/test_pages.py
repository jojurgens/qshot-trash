from __future__ import print_function, absolute_import, division
from qshot.qsix import range2
import qshot
import qshot.constants as c
import qshot.qt
from qshot.qt import QtGui, QtCore, Qt
QTest = qshot.qt._import_qtest()
import qshot.config as CONFIG
from . import main, main_config

ROWNUMBER = 0
if qshot.TYPE_CHECKING:
	import qshot.qgrid as qg

if qshot._NAVIGATION_HELPER:
	from qshot.entities.shot.page.shot_menu import ViewContextMenu
	ViewContextMenu._qtTest

	from qshot.entities.shot.page.shot_page import Page
	Page._qtTest

if 1:
	def doPageTest(page):
		if not hasattr(qshot.qt, '_RUNNING_QTEST'):
			return

		if hasattr(page, '_qtTest'):
			page._qtTest()

		if page.page_type in ('Overview', 'Help'):
			return
		view = page.pageGrid.view3() # type:  qg.TreeView
		view.selectRows(0)
		QtGui.QApplication.processEvents() # ok
		QTest.mouseClick(view, Qt.RightButton)
		QtGui.QApplication.processEvents()

		if page.sub_tabs:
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


def runAllPageTests(window, callback=None, noJusthisPage=None):
	currentProject = window.project
	currentPageType = window.currentPage().page_type

	isinstance(window, main.QshotWindow)
	qshot.qt._RUNNING_QTEST = 'pages'

	def callbackMessage(text):
		if callable(callback):
			callback(text)

	def restore():
		window.setPage(currentPageType, currentProject)

	if qshot.database_config().sqlite:
		project = qshot.api.find('Project')[0]
	else:
		project = qshot.api.ProjectCache.get('kardemommeby')
	window.setProject(project)

	pages = [
		'Overview',
		'Asset',
		'Sequence',
		'Slate',
		'Shot',
		'Take',
		'Version',
		qshot.constants.GALLERY,
		'Playlist',
		'Project',
		'User',
		'Task',
		'Note',
		'Overview',
		'ColumnSchema',
		'Help',
	]
	if not qshot._MAC:
		pages.append('Render')
	if qshot.USERNAME in qshot.config.Permissions.show_taskwork_page:
		pages.append('TaskWork')
		pages.append('TaskWorkPivot')
		pages.append('Hours')

	from qshot.apps.qproject import ENTITY_TYPES
	pages.extend([
		etyp for etyp in ENTITY_TYPES
		if etyp not in ('TaskWork', 'TaskWorkPivot')
	])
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