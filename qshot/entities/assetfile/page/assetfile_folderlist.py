from __future__ import print_function

import time
import sys, os
import qshot
from qshot import Path
from qshot.lib import qdebug
from qshot.lib.qdebug import widgets as qdebug_widgets
import qshot.qt
from qshot.qt import QtGui, QtCore, Qt
import qshot.qt.projexui
import qshot.config.tasks.status as cnf_status
import qshot.qt.projexui.widgets.xtreewidget.xtreewidget as xtree
from qshot import loggers
import qshot.gui.widgets.projectmenu as projectmenu
from qshot.qt.widgets.lineEdit import ClearableLineEdit
from qshot.api.gallery import folder_hierarchy
from qshot.qsix import unicode
from qshot.qsix import basestring

CACHE = Path(Path(__file__).parent, '_cache/pickle_%s_%s.pcl')
def _with(x):
	return True


class FolderBrowseWidget(QtGui.QWidget):
	folderSelected = QtCore.Signal(list)

	def __init__(self, parent, project=None, loadOnShow=True):
		super(FolderBrowseWidget, self).__init__(parent)
		self._project = project
		self._isLoaded = False
		self._loadOnShow = loadOnShow
		self.build()

	def build(self):
		self.folderList = SearchListWidget(self)
		mainLayout = QtGui.QVBoxLayout(self)
		self.folderList.entitySelectionChanged.connect(self.entitySelectionChanged)

		if _with(mainLayout):
			self.setLayout(mainLayout)
			mainLayout.addWidget(self.folderList)
			mainLayout.setContentsMargins(0,0,0,0)
			mainLayout.setSpacing(0)

		if qshot.DEBUGMODE:
			debugButtons = QtGui.QHBoxLayout()
			if _with(debugButtons):
				reloadButton = qdebug_widgets.makeReloadButton(self)
				wingButton = qdebug_widgets.makeWingButton(self)
				debugButtons.addWidget(wingButton)
				debugButtons.addWidget(reloadButton)
				debugButtons.addItem(QtGui.QSpacerItem(1, 1,
				                                       QtGui.QSizePolicy.Expanding,
				                                       QtGui.QSizePolicy.Minimum))
				mainLayout.insertLayout(0, debugButtons)

		self.setContentsMargins(10,5,5,0)

	def setProject(self):
		self._project = project
		self.load()

	def load(self):
		self.folderList.load(self._project)
		self._isLoaded = True

	def showEvent(self, event):
		if self._loadOnShow and not self._isLoaded:
			self.load()

	def entitySelectionChanged(self, selection):
		folders = []
		for x in selection:
			parts = x.split('/')
			if not ((len(parts)==4 and parts[3] in ('asset', 'footage', 'output'))
			        and not (len(parts)==5 and parts[3] == 'asset')):
				folders.append(x)
		if folders:
			self.folderSelected.emit(folders)

	def selectedData(self):
		self.folderList


class SearchListWidget(QtGui.QWidget):
	itemClicked = QtCore.Signal(object, int)
	entitySelectionChanged = QtCore.Signal(list)

	def __init__(self, parent):
		super(SearchListWidget, self).__init__(parent)
		self.setContentsMargins(0,0,0,0)
		lay = QtGui.QVBoxLayout(self)
		from qshot.qt.widgets.lineEdit import ClearableLineEdit

		self.searchLine = ClearableLineEdit(self)
		self.searchLine.setPlaceholderText('Filter Items')

		widget = FolderTreeWidget(self)
		isinstance(widget, xtree.XTreeWidget)
		header = QtGui.QTreeWidgetItem(['',"Name"])
		widget.setHeaderItem(header)

		widget.setColumnWidth(0, 40)
		widget.setMouseTracking(True)
		widget._hoverHack = True
		widget.setHoverMode(xtree.XTreeWidget.HoverMode.HoverItems)
		widget.setHoverBackground(QtGui.QBrush(QtGui.QColor('darkgreen')))
		widget.setFilteredColumns([1])
		widget.itemClicked.connect(lambda *x: self.itemClicked.emit(*x))
		widget.entitySelectionChanged.connect(lambda x: self.entitySelectionChanged.emit(x))
		widget.entitySelectionChanged.connect(lambda x: self.onSelectionChanged(x))
		self.listWidget = widget

		self.searchLine.textChanged.connect(self._onTextChanged)
		lay.addWidget(self.searchLine)
		lay.addWidget(self.listWidget)

	def _onTextChanged(self, text):
		text = text.split(',')
		text = ', '.join(x.strip() for x in text)
		self.listWidget.filterItems(text, filterColumnsHack=[0])

	def load(self, *args, **kwargs):
		self.listWidget.load(*args, **kwargs)

	def saveSettings(self, qsettings=None):
		if qsettings is not None:
			self.listWidget.saveSettings(qsettings)

	def onSelectionChanged(self, *x):
		self


class FolderTreeWidget(xtree.XTreeWidget):
	_log = loggers.getLogger(__name__+'.FolderTreeWidget')
	entitySelectionChanged = QtCore.Signal(list)

	def __init__(self, parent):
		super(FolderTreeWidget, self).__init__(parent)
		self = self
		header = QtGui.QTreeWidgetItem(['',"Name"])
		self.setHeaderItem(header)
		self.setDisabled(True)
		self.setVerticalScrollBarPolicy(QtCore.Qt.ScrollBarAlwaysOn)
		self.setHorizontalScrollBarPolicy(QtCore.Qt.ScrollBarAlwaysOn)
		#self.header().setResizeMode(1, QtGui.QHeaderView.Stretch)
		#self.header().hide()

##		self.setColumnCount(10)

		self.setMouseTracking(True)
		self._hoverHack = True
		self.setHoverMode(xtree.XTreeWidget.HoverMode.HoverRows)
		#self.setHoverBackground
		self.setHoverBackground(QtGui.QBrush(QtGui.QColor('darkgreen')))
		self.setSelectionMode(QtGui.QAbstractItemView.ExtendedSelection)
		#self.header().setStretchLastSection(True)
		self.setColumnWidth(1, 300)
		self.header().hide()

		#self.setStyleSheet("QTreeWidget::item:hover{background-color:#999966;}")

	def load(self, projectname):
		self._log.info("FolderTreeWidget.load('%s')" % projectname)
		self.setCursor(Qt.WaitCursor)

		# hackety hock - we set task/asset id on each item, then we'll use
		# these two dicts to get hold of actual entity data
		self.lazyAssModelHack = {}

		self.projectname = projectname
		self.clear()

		self._thread = LoadThread(self, projectname)
		self._thread.dataLoaded.connect(self._populate)
		self._thread.start()

	def _populate(self, hierarchy):
		for k in sorted(hierarchy.keys()):
			if k==' Unknown':
				continue
			folderItem = QtGui.QTreeWidgetItem(self, [k])
			self.setFirstItemColumnSpanned(folderItem, True)
			self._recurseFolders(1, folderItem, hierarchy[k])
		self.setEnabled(True)
		self.setCursor(Qt.ArrowCursor)

	def _recurseFolders(self, level, rootItem, entries):
		if ':files' in entries:
			return
		##	for f in entries[':files']:
		##		try:
		##			fname = Path(f['path']).name
		##		except:
		##			fname = f.text
		##		fileItem = QtGui.QTreeWidgetItem(rootItem, [fname])
		##		#fileItem.setData(0, 0, {'type': 'asset_category', 'data': f})
		##else:
		foldernames = sorted([x for x in entries.keys()])
		for fname in foldernames:
			folderItem = QtGui.QTreeWidgetItem(rootItem)
			if fname.endswith(':'):
				folderItem.setData(0, Qt.DisplayRole, unicode(fname)+'/')
			else:
				folderItem.setData(0, Qt.DisplayRole, unicode(fname))
			folderItem.setData(1, Qt.EditRole, fname.path)
			print(fname.path)
			self.setFirstItemColumnSpanned(folderItem, True)

			fname.children = entries[fname]
			fname.isfolder = True
			#widget.lazyAssModelHack[stupidHack] = fname
			self._recurseFolders(level+1, folderItem, entries[fname])

	def selectionChanged(self, *selection):
		super(FolderTreeWidget, self).selectionChanged(*selection)
		items = self.selectedItems()
		folders = []
		for it in items: # it = items[0]
			folderpath = it.data(1, QtCore.Qt.EditRole)
			if folderpath:
				folders.append(folderpath)
		if folders:
			self.entitySelectionChanged.emit(folders)
		super(FolderTreeWidget, self).selectionChanged(*selection)



class LoadThread(QtCore.QThread):
	dataLoaded = QtCore.Signal(dict)

	def __init__(self, parent, projectname):
		super(LoadThread, self).__init__(parent)
		self.projectname = projectname

	def run(self):
		data = fetch_the_shit_this_should_be_merged(self.projectname)
		self.dataLoaded.emit(data)

USE_CACHE = False
CACHE_FILE = r'c:\qvisten_pipeline\qshot-dev\qshot\qt\projexui\_cache\gallery_folders_%s.pcl'
def fetch_the_shit_this_should_be_merged(projectname):
	# caching assets, used when developing gui
	if not isinstance(projectname, basestring):
		projectname = projectname['code']

	if USE_CACHE:
		cache = Path(CACHE_FILE % projectname)
		try:
			hierch = cache.read(pickle=True)
			return hierch
		except:
			pass

	hierch = folder_hierarchy([['projectname', 'is', projectname]], False)

	if USE_CACHE is not False:
		cache = Path(CACHE_FILE % projectname, 'w')
		cache.write(hierch, pickle=True)
	return hierch

if __name__=='__main__':
	PROJECT = {'code': 'kardemommeby', 'name':'Kardemommeby', 'id':1008}
	import qshot.core
	qapp = QtGui.QApplication([])
	APPX = qshot.core.Application(id_2018=[qshot.__id2__,'Demo/GalleryBrowser'])
	widget = FolderBrowseWidget(None, PROJECT)
	widget.resize(600, 800)
	APPX.gui.apply_dark_scheme()

	def folderSelected(folder):
		print(folder)
	widget.folderSelected.connect(folderSelected)

	from qshot.qt.darkscheme import applyScheme
	applyScheme(widget)
	widget.show()
	qapp.exec_()
