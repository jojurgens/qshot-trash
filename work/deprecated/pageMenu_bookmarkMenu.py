from __future__ import print_function
from __future__ import division
import qshot
from qshot.qt import QtGui, QtCore, Qt
from qshot.qsix import range2
QTest = qshot.qt._import_qtest()
import qshot.config as CONFIG
import main, main_config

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

def editColumnTest(window):
	tester = EditColumnTest(window)
	tester.editAssetDescription()

def cycleAllPages(window):
	isinstance(window, main.QshotWindow)

	def setPage(typ):
		page = window.setPage(typ)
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
				page.sub_tabs.setCurrentWidget(tab)
				QtGui.QApplication.processEvents() # ok
				view.clearSelection()
				view.selectRows(0)

	def testProject():
		page = window.setPage('Project')
		#if hasattr(box, 'sidebar'):
		box = page.sidebar.boxes['status']
		box.listWidget.selectByValue(1, 'Active', emitSignals=True)
		QtGui.QApplication.processEvents() # ok
		setPage('Project')

	testProject()
	setPage('User')
	setPage('Task')
	try:
		setPage('Note')
	except Exception as err:
		print('QTEST NOTE PAGE FAIL')
		print(repr(err))

	#page = window.setPage('Asset')
	def testAsset():
		QTest.mouseClick(window.gui.pageLink_Asset, Qt.LeftButton)
		page = window.currentPage()
		page.sidebar.boxes['assetType2'].listWidget.selectByValue(1, 'Char', emitSignals=True)
		setPage('Asset')
		QTest.mouseClick(page.toolBar.createButton, Qt.LeftButton)
		QtGui.QApplication.processEvents() # ok
		page._pageWindows['createEntity'][-1].close()
	#for i, tab in enumerate(page.sub_tabs.tabs):
	#	page.sub_tabs.setCurrentIndex(i)

	window.setProject(CONFIG.default_projects['kardemommeby'])
	QTest.mouseClick(window.gui.pageLink_Overview, Qt.LeftButton)
	testAsset()
	setPage('Sequence')
	setPage('Slate')
	setPage('Shot')
	setPage('Take')
	setPage('Version')
	setPage(qshot.constants.GALLERY)
	setPage('Playlist')

	setPage('Skattefunn')
	if qshot.USERNAME in qshot.config._GDPR:
		setPage('TaskWork')
		setPage('Work')
		#setPage('Qa_hours')
		#setPage('Qa_activities')
	setPage('GitLog')
	setPage('SmLightSetup')
	setPage('ColumnSchema')
	setPage('Computer')
	setPage('Help')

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
		c = item.child(num)
		if c is None: # KNUTSEN FUCKFAIL HERE!
			return True
		widget.clearSelection()
		c.setSelected(True)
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

	#window.setProject('accellerator')
	window.setPage('Asset')
	page = window.page()
	pageGui = page.gui

	# Select Gallery subtab
	pageGui.sub_tabs.setCurrentWidget(page.gui.sub_tabs.tabs['gallery'])

	# Reveal tab
	splitter = pageGui.page_layout.centerSplitter
	hSplitSize = splitter.sizes()
	if hSplitSize[1] < 40:
		splitter.setSizes([hSplitSize[0]//2,hSplitSize[0]//2])
		QtGui.QApplication.processEvents()

	# selevt char
	# Cycle throuugh shit
	qshot.refresh()
	# Seect char on asset page
	assList = page.sidebar.boxes['assetType2'].listWidget
	assList.selectByValue(0, 'Char', clearSelection=True, emitSignals=True)

	galleryGrid = pageGui.sub_tabs.tabs['gallery'].content.pageGrid
	galleryGrid.viewManager._vm_setLayout('gridView')
	clickGridTest(window, afterClick=selectGalleryItem)


def selectGalleryItem(window, view, *swallow, **andIgnore):
	# Make sure we on asset oafe and gallery tab is visible
	galleryPage = window.currentPage().gui.sub_tabs.tabs['gallery'].content
	galleryView = galleryPage.pageGrid.view3()
	clickGridTest(galleryView, clicks=5)
	QtGui.qApp.RUNNING_CLICKTEST = True

def clickGridTest(windowOrGrid, clicks=100, doubleClick=False, afterClick=None):
	"""
	Just click the main grid in currently visible page lots of times.
	This is to test for a crash that would happen with PyQt5"""
	QtGui.qApp.RUNNING_CLICKTEST = True
	if hasattr(windowOrGrid, 'model'):
		view = windowOrGrid
		window = view.CONTROLLER.appGrid.window
	else:
		window = windowOrGrid
		grid = windowOrGrid.currentPage().pageGrid
		view = grid.view3()
	w, h  = view.width(), view.height()
	##if view.columns().get('thumbnail'):##	view.setColumnWidths({'thumbnail': 20})
	rowHeight = view.gridConfig['delegates'].get('thumbnailWidth', 35)

	rows_y = [0]
	for x in range2(int(h//rowHeight)):
		rows_y.append(int(rows_y[-1]+rowHeight-5))

	y = 0
	for i in range2(clicks):
		if not hasattr(QtGui.qApp, 'RUNNING_CLICKTEST'):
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
		#print(i, view.selectedIndexes())
	if hasattr(QtGui.qApp, 'RUNNING_CLICKTEST'):
		del QtGui.qApp.RUNNING_CLICKTEST

def processEvents():
	QtGui.QApplication.processEvents()