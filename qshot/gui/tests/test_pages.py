from __future__ import division

__all__ = ['doPageTest', 'runAllPageTests']

import sys
import qshot
from qshot import _CRASHPRINT
import qshot.qt
from qshot.qt import QtGui, QtCore, Qt
QTest = qshot.qt._import_qtest()
from qshot import loggers
from qshot import loggers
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

TEST_CONTEXTMENUS = False
CRASHPRINT = True
LOG = loggers.getLogger('qshot.QTEST')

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
		LOG.info(' ** Running custom page tests on %s' % page.page_type)
		result = page._qtTest() # type: ignore

	if hasattr(page, 'pageGrid'):
		LOG.debug(' ** Running grid click test on %s' % page.page_type)
		view = page.pageGrid.view3()
		view.selectRows(0)
		QtGui.QApplication.processEvents() # ok
		QTest.mouseClick(view, Qt.RightButton)
		QtGui.QApplication.processEvents()
		LOG.debug(' ** Finished grid click test on %s' % page.page_type)

	if hasattr(page, 'sub_tabs') and page.sub_tabs:
		LOG.debug(' ** Running subtab tests on %s' % page.page_type)
		view = page.pageGrid.view3()
		# attempt to make SubTab visible by setting QSplitter sizes
		splitter = page.GUI.page_layout.centerSplitter
		hSplitSize = splitter.sizes()
		if hSplitSize[1] < 40:
			if _CRASHPRINT: LOG.debug('crashtest i23e90id39eu')
			splitter.setSizes([hSplitSize[0]//2,hSplitSize[0]//2])
			QtGui.QApplication.processEvents()
			if _CRASHPRINT: LOG.debug('crashtest wfwqefqwf')

		# attempt to make RightTab visible by setting QSplitter sizes
		splitter = page.GUI.page_layout.mainSplitter
		vSplitSize = splitter.sizes()
		if _CRASHPRINT: LOG.debug('crashtest adfwasgsafg')
		QtGui.QApplication.processEvents()
		if _CRASHPRINT: LOG.debug('crashtest fawsrgq323')
		if vSplitSize[1] < 40:
			splitter.setSizes([vSplitSize[0]//2,vSplitSize[0]//2])
			if _CRASHPRINT: LOG.debug('crashtest f34rgg')
			QtGui.QApplication.processEvents()
			if _CRASHPRINT: LOG.debug('crashtest 3ryhh6456')

		# todo: Fix load when tab is first shown
		for i, tab in enumerate(page.sub_tabs.tabs.values()):
			if not hasattr(qshot.qt, '_RUNNING_QTEST'):
				return
			LOG.debug(' ** Set subtab %s' % tab)
			if _CRASHPRINT: LOG.debug('crashtest wedf3rd332t')
			page.sub_tabs.setCurrentWidget(tab)
			QtGui.QApplication.processEvents()
			if _CRASHPRINT: LOG.debug('crashtest 32233er333')
			view.clearSelection()
			if _CRASHPRINT: LOG.debug('crashtest 345t355345')
			view.selectRows(0)
			if _CRASHPRINT: LOG.debug('crashtest 45535t')
		LOG.debug(' ** Finished subtab tests on %s' % page.page_type)


def runAllPageTests(
	    window, # type: main.QshotWindow
	    callback=None,
	    noJusthisPage=None
	):
	from qshot.gui import main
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
		'Sequence',
		'Shot',
		'Overview',
		'Asset',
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

	for i, etyp in enumerate(pages):
		if not hasattr(qshot.qt, '_RUNNING_QTEST'):
			return
		message = '%i of %i: %s' % (i+1, len(pages), etyp)
		callbackMessage(message)
		LOG.notice(message)
		print('***%s***' % message)
		LOG.notice('*** TESTING %s ***' % message)
		page = window.setPage(etyp)
		doPageTest(page)

	if '-sqlite' not in sys.argv:
		window.setProject(default_projects['kardemommeby'])
		page = window.setPage('Slate')
		doPageTest(page)

	restore()
	callbackMessage('Done')


def processEvents():
	QtGui.QApplication.processEvents()