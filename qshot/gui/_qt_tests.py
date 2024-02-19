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

class EditColumnTest(object):
	def __init__(self, window):
		self.window = window
		self.app = qshot.connect_app2018(self, window.app)

	def columnClick(self, view, name, rowNum, doubleClick=False):
		columnOrder = view.getColumnOrder()
		col = view.columns().get(name) # name='description'
		index = view.model().index(rowNum, col.num)
		rect = view.visualRect(index)
		if doubleClick:
			# Can't get mouseDClick to work until we've actually physically
			# doubleclicked that column in the gui
			## QTest.mouseDClick(view.viewport(), Qt.LeftButton, Qt.NoModifier, rect.center())
			## editor = view.delegates[col.code].eeditor
			editor = view.edit(index)
		else:
			QTest.mouseClick(view.viewport(), Qt.LeftButton, Qt.NoModifier, rect.center())
			editor = None
		return col, index, rect, editor

	def setPage(self, pageType, projectname):
		page = self.window.setPage(pageType, projectname)
		view = page.pageGrid.view3()
		view.selectionModel().clearSelection()
		return page, view

	def editAssetDescription(self):
		page, view = self.setPage('Asset', qshot.config.default_projects['kardemommeby'])
		view.showColumn('description')

		# Double click and write into description cell
		col, index, rect, editor = self.columnClick(view, 'description', ROWNUMBER, True)
		import datetime as dt
		value = str(dt.datetime.now())
		QTest.keyClicks(editor, value)
		QtGui.QApplication.processEvents()
		QTest.keyPress(editor, Qt.Key_Enter)
		#QTest.keyRelease(editor, Qt.Key_Enter)
		##QTest.keyClicks(view.focusWidget(), Qt.Key_Enter, Qt.NoModifier, 10)
		## click outsi
		#rect = view.visualRect(view.model().index(ROWNUMBER, 0))
		#QTest.mouseClick (view.viewport(), Qt.LeftButton, Qt.NoModifier, rect.center())
		#rowId = index.internalPointer()
		rowDataX = index.internalPointer().rowInfo('row', index2017=index,
		                                           caller='editAssetDescription')

		rowId = rowDataX['id']
		entry = self.app.api.registry_set_column_value[-1]
		assert entry == ['Asset', [rowId], 'description', value]
		#item.rowInfo(index2017=index)
		QtGui.QApplication.processEvents()

def editColumnTest(window):# old and broken
	tester = EditColumnTest(window)
	tester.editAssetDescription()

if 1:
	def doPageTest(page):
		if getattr(qshot.qt, '_RUNNING_QTEST', None) is False:
			return

		if hasattr(page, '_qtTest'):
			page._qtTest()

		if page.page_type in ('Overview', 'Help'):
			return
		view = page.pageGrid.view3()
		import qshot.qgrid as qg
		isinstance(view, qg.TreeView)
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
				if getattr(qshot.qt, '_RUNNING_QTEST', None) is False:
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


def clickXlistWidgetTest(widget, visibleOnly=True, clicks=666):
	from random import randint
	items = []
	if visibleOnly:
		length = clicks
	else:
		itemCount = len(widget.lazyAssModelHack)
		length = itemCount if itemCount < clicks else clicks

	widget.progress = QtGui.QProgressDialog('Sir ClickAlot', 'Screw this',
	                                        0, length, widget)
	widget.progress.setWindowTitle('Sir ClickAlot')
	widget.progress.setWindowModality(QtCore.Qt.WindowModal)
	widget.progress.show()
	widget.progress.accepted.connect(lambda: setattr(widget, 'STOP'))
	count = 1

	def doClick(item, num, count):
		if widget.progress.wasCanceled():
			return False
		ch = item.child(num)
		if ch is None:
			return True
		widget.clearSelection()
		ch.setSelected(True)
		widget.progress.setValue(count)
		widget.progress.setLabelText('%i of %i' % (count, length))
		QtGui.QApplication.processEvents()
		return True

	if visibleOnly:
		item = widget.topLevelItem(0)
		while count < 666:
			num = randint(1, 30)
			if not doClick(item, num, count):
				break
			count += 1
	else:
		count = 1
		for i in range2(widget.topLevelItemCount()):
			item = widget.topLevelItem(i)
			for num in range2(item.childCount()):
				if not doClick(item, num, count):
					break
				count += 1

	widget.progress.hide()
	widget.progress.deleteLater()
	del widget.progress

def runGalleryTest(window):
	import qshot
	from qshot.qt import QtGui

	window.setProject('kardemommeby')
	window.setPage('Asset')
	page = window.currentPage()
	pageGui = page.gui

	# Select Gallery subtab
	pageGui.sub_tabs.setCurrentWidget(page.gui.sub_tabs.tabs['gallery'])

	# Reveal tab
	splitter = pageGui.page_layout.centerSplitter
	hSplitSize = splitter.sizes()
	if hSplitSize[1] < 40:
		splitter.setSizes([hSplitSize[0] // 2,
						   hSplitSize[0] // 2])
		QtGui.QApplication.processEvents()

	# selevt char
	# Cycle throuugh shit
	qshot.refresh()
	# Seect char on asset page
	assList = page.sidebar.boxes[c.sb_asset_type].listWidget
	assList.selectByValue(0, 'Char', clearSelection=True, emitSignals=True)

	galleryGrid = pageGui.sub_tabs.tabs['gallery'].content.pageGrid
	galleryGrid.viewManager._vm_setLayout('gridView')
	clickGridTest(window, afterClick=selectGalleryItem)


def selectGalleryItem(window, view, *swallow, **andIgnore):
	# Make sure we on asset oafe and gallery tab is visible
	galleryPage = window.currentPage().gui.sub_tabs.tabs['gallery'].content
	galleryView = galleryPage.pageGrid.view3()
	clickGridTest(galleryView, clicks=5)
	qshot.qt._RUNNING_QTEST = 'clickTest'

def clickGridTest(windowOrGrid, clicks=100, doubleClick=False, afterClick=None):
	"""
	Just click the main grid in currently visible page lots of times.
	This is to test for a crash that would happen with PyQt5"""
	qshot.qt._RUNNING_QTEST = 'clickTest'
	if hasattr(windowOrGrid, 'model'):
		view = windowOrGrid
		window = view.CONTROLLER.appGrid.window
	else:
		window = windowOrGrid
		grid = windowOrGrid.currentPage().pageGrid
		view = grid.view3()
	w, h  = view.width(), view.height()
	##if view.columns().get('thumbnail'):##	view.setColumnWidths({'thumbnail': 20})
	rowHeight = view.gridConfig['delegates'].get('thumbnailWidth') \
		or view.gridConfig['delegates']['delegateRowHeight']
	rows_y = [0]
	for x in range2(int(h//rowHeight)):
		rows_y.append(int(rows_y[-1]+rowHeight-5))

	y = 0
	for i in range2(clicks):
		if getattr(qshot.qt, '_RUNNING_QTEST', False) is False:
			break
		if doubleClick:
			QTest.mouseDClick(view.viewport(), Qt.RightButton, Qt.NoModifier, QtCore.QPoint(20, rows_y[y]))
		else:
			QTest.mouseClick(view.viewport(), Qt.LeftButton, Qt.NoModifier, QtCore.QPoint(20, rows_y[y]))
		if afterClick:
			afterClick(window, view, rows_y[y])
		if y==len(rows_y)-1:# or y>view.model().rowCount():
			y = 0
		else:
			y += 1
		QtGui.QApplication.processEvents() # ok

def processEvents():
	QtGui.QApplication.processEvents()