import os,sys
# ------------------------------------------------------------------------------
if __name__=='__main__':
	import imp; x = os.path.dirname(__file__)
	while os.path.basename(x) != 'qshot': x = os.path.dirname(x)
	imp.load_module('startup', *imp.find_module('startup', [x])).startup()
	del(x,imp)
# ------------------------------------------------------------------------------

#os.environ['QSHOT_SQLITE'] = 'True'

from qshot.qt import QtGui, QtCore, QtWebKit, Qt, set_windows_app_id
import qshot
import qshot.sql.model as m
import qshot.icons2 as qicons
import qshot.gui.main_config as main_config
import qshot.gui.widgets.projectmenu as projectmenu
import qshot.qt.widgets.stateful as stateful
import qshot.qt.window
import qshot.qt.projexui.xtreewidget as xtreewidget
import qshot.qt.qtwidgets as qtw
import projexui.widgets.xtreewidget.xtreewidget as _ide_nav_helper # IDE navigation helper
import qshot.gui.misc

import qshot.entities.publishevent.page.publishevent_page as publishevent_page
import qshot.entities.publishfile.page.publishfile_page as publishfile_page
import qshot.qt.tank.debug as qtdb
import qshot.entities.publishfile.page.publishfile_scratch as scratch
import actions
import context

class PublishedWindow(qshot.qt.window.MainWindow):
	__id__ = qshot.__id__[0], qshot.__id__[1]+'-PublishedWindow3'

	def __init__(self, parent, pageConfig, project=None):
		super(PublishedWindow, self).__init__(parent,
		                                      _refactor_restoreSettings = True,
		                                      app_id=self.__id__)
		set_windows_app_id('PublishedWindow')
		self.config_global = main_config.Config(self, app_id=self.__id__)
		self._actions = {
		    'open': actions.OpenAction(self),
		}
		self.context = None

		self.pageConfig = pageConfig
		project = project or (self.qsettings().value('project') or 'odd')
		if isinstance(project, basestring):
			self.project = {'code': project}
		else:
			self.project = project

		self.page_type = 'Asset'
		self.currentEntity = None
		self.setWindowTitle('Qshot Loader')
		self.setWindowIcon(qicons.Icon(r"C:\qvisten_pipeline\qshot-dev\qshot\apps\published\load4.png").QIcon)
		#http://icons.iconarchive.com/icons/designbolts/thin-download/512/Download-Button-icon.png

		self.widget = qtw.qWidget(self, 'dentralWidget')
		self.setCentralWidget(self.widget)
		self.build()

	def closeEvent(self, event):
		if 'maya' in sys.executable:
			self.hide()
			print 'DONT DIE ON ME, ARGENTINA'
			event.ignore()
		else:
			super(PublishedWindow, self).closeEvent(event)

	def build(self):
		layout = qtw.qHBoxLayout(self.widget, 'mainLayout')

		self._buildSidebar() # ads self.projectButton, self.assetList

		self.leftLayout = qtw.qVBoxLayout(None, 'sideBarLayout')
		self.leftLayout.addWidget(self.projectButton)
		self.leftLayout.addWidget(self.assetList)
		self.assetList.setMinimumWidth(150)
		layout.addLayout(self.leftLayout)

		self.fileList = publishfile_page.standalone(self, None)
		self.fileList.widget.signal_view_doubleclicked.connect(self.onFileListDoubleClick)
		layout.addWidget(self.fileList.widget)

		self.fileList.GRID.CONTROLLER.\
		    signal_afterSelectionChanged_DATA.connect(lambda *x: self._onFileListClicked(*x))

		self.fileList.toolBar.filters_changed.connect(
		    lambda *x: self._onFileListFiltersChanged())

		self.notePanel    = self.fileList.sidePanel.tabs['NotePanelXYZ']


	def _buildSidebar(self):
		self.projectButton = projectmenu.ProjectMenuButton(self)
		if self.project:
			self.projectButton.setProject(self.project['code'])
			self.projectButton.setText(self.project.get('name', self.project['code']))
		self.projectButton.changed.connect(lambda prj: self.setProject(prj))

		self.assetList = xtreewidget.AssetTocWidget(self)
		self.assetList.load(self.project.get('code'))
		self.assetList.setMaximumWidth(180)
		self.assetList.itemClicked.connect(lambda *x: self._onAssetListClicked(self.assetList, *x))

	def setContext(self, rowdata):
		self.context = context.Context(**rowdata['context_data'])
		return self.context

	def clearContext(self):
		self.context = None

	def _onAssetListClicked(self, widget, item, column):
		if item:
			key = item.data(1,Qt.EditRole)
			self.currentEntity = widget.mod
			self.loadFileList([self.currentEntity])
		else:
			self.fileList.clear()

	def _onFileListFiltersChanged(self):
		self.loadFileList([self.currentEntity])

	def onFileListDoubleClick(self, view, index):
		item = index.internalPointer()
		data = item.sourceData()
		self.setContext(data)
		filepath = data['code']

		self._actions['open'].execute(filepath, self.context)


	def loadFileList(self, entities):
		page = self.fileList
		#self.fileList.load(entities[0])
		reload(scratch)

		filters = page.toolBar.getFilters()
		files = scratch.load(entities[0], **filters)

		page.GRID._afterLoad(files, emit_selection_changed=True,
		                                     caller='FileStructure Page.load')

		v = page.GRID.view()
		v.selectRows(0)


	def _onFileListClicked(self, view, itemData):
		if not itemData:
			self.clearContext()

		if not self.publishPanelVisible():
			return
		panel = self.publishPanel()
		page = panel.content

		if not itemData:
			panel.clear()
			return
		sourceData = itemData[0]['sourcedata']
		self.setContext(sourceData)

		if sourceData['id'] is None:
			# imaginary file that doesnt actually exist yet, and so won't have any PublishEvents
			panel.clear()
			return
		# quickfix with SqlAlchemy
		# projfile_id = projectfile.sourcedata['id']
		projectfile_db = m.ProjectFile.find_one(m.ProjectFile.id==sourceData['id'])

		# Get ALL the PublishEvents on given file. This is completely stupid,
		# since normally we only want the LATEST event, but fuckit
		publishevents = projectfile_db.publish_events

		# infinite recurse on extract() - fuck it
		publishevents = [x.__dict__.copy() for x in publishevents]
		for x in publishevents:
			x['entity_type'] = 'PublishEvent'


		#-----------------------------------------------------------------------
		""" HACKY CODE ALERT"""
		# `code` column is replaced with a number counting from newest record and down
		# worst hack of the week, to get sorting to work
		shatapp = dict((x['created_at'], x) for x in publishevents)
		dates = sorted(shatapp.keys())
		#dates.reverse()
		files2 = []
		for i, d in enumerate(dates):
			x = shatapp[d]
			x['_CODE'] = x['code']
			x['code'] = i
			files2.append(x)
		files2.reverse()
		#publishevents =
		#-----------------------------------------------------------------------

		page.GRID._afterLoad(files2, emit_selection_changed=True,
		                     caller='FileStructure Page.load')
		import qshot.scratch
		reload(qshot.scratch)
		qshot.scratch.HAHAHHAHAHAHAH(self, projectfile_db, publishevents)


	def _onPublishEventSelected(self, view, rowdata):
		print '_onPublishEventSelected'

	def reloadFileLists(self):
		self.projectFilesTab.reloadShit()

	def selectedEntities(self):
		return self.projectFilesTab.content

	def setProject(self, projectname):
		if not isinstance(projectname, basestring):
			projectname = projectname['code']
		self.assetList.load(projectname)
		self.settingsWrite()

	def settingsWrite(self):
		qsettings = super(PublishedWindow, self).settingsWrite()
		qsettings.setValue('project', self.project['code'])
		self.config_global.save_widgets(qsettings)
		self.config_global.save_grids(qsettings)
		self.assetList.saveSettings(qsettings)
##		self.restoreSettings()

	def publishPanel(self):
		self.__publishPanel = self.fileList.sidePanel.tabs['PublishEvent']
		return self.__publishPanel

	def publishPanelVisible(self):
		panel = self.publishPanel()
		#if 'LazyWidget' in str(panel):
		#	return False
		yes = panel.isVisible() and panel.width() > 20 and panel.width() > 20
		print 'publishPanelVisible', yes
		return yes




##	def restoreSettings(self):
##		qsettings = super(PublishedWindow, self).restoreSettings()
##		if not self.project:
##			if qsettings.value('project'):
##				self.setProject(qsettings.value('project'))


"""
layout w splitters

	def build(self):
		self.widget = QtGui.QWidget(self)
		self.setCentralWidget(self.widget)
		layout = QtGui.QHBoxLayout(self.widget)

		self._buildSidebar() # ads self.projectButton, self.assetList

		self.mainFileList = publishfile_page.standalone(self, None)
		self.childFileList = publishfile_page.standalone(self, None)
		self.publishList = publishevent_page.standalone(self, None)

		panel = QtGui.QLabel('BOING')

		# LAYOUT ---------------------------------------------------------------

		leftLayout = QtGui.QVBoxLayout(None)
		leftLayout.addWidget(self.projectButton)
		leftLayout.addWidget(self.assetList)
		self.assetList.setMinimumWidth(150)
		layout.addLayout(leftLayout)

		splitter1 = stateful.StatefulSplitter(self, 'PublishedWindow-splitter1')
		splitter1.setOrientation(Qt.Horizontal)
		layout.addWidget(splitter1)

		splitter2 = stateful.StatefulSplitter(self, 'PublishedWindow-splitter2')
		splitter2.setOrientation(Qt.Vertical)
		splitter1.addWidget(splitter2)
		splitter1.addWidget(self.publishList.widget)

		splitter2.addWidget(self.mainFileList.widget)
		splitter2.addWidget(self.childFileList.widget

		self.mainFileList.GRID.CONTROLLER.\
		    signal_afterSelectionChanged_DATA.connect(lambda *x: self._onFileListClicked(*x))

		self.mainFileList.toolBar.filters_changed.connect(
		    lambda *x: self._onFileListFiltersChanged())
"""


SINGLETON_WIDGETS = {}

def gui(class_, parent=None, run=True, *args, **kwargs):
	name = str(class_)
	if 'maya' in sys.executable and name in SINGLETON_WIDGETS:
		SINGLETON_WIDGETS[name].show()
		return SINGLETON_WIDGETS[name]

	if 'maya' in sys.executable and parent is None:
		from qshot.qt import mayaWindow
		parent = mayaWindow()
	if run:
		app = QtGui.QApplication.instance() or QtGui.QApplication([])


	def _trackObjects(window):
		def getChildren(widgets):
			if not isinstance(widgets, list):
				qtdb.monitor_qobject_lifetime(widgets, str(widgets))
			else:
				for w in widgets:
					if isinstance(w, QtGui.QWidget):
						qtdb.monitor_qobject_lifetime(w, str(w))
						getChildren(w.children())
					elif isinstance(w, QtCore.QObject):
						qtdb.monitor_qobject_lifetime(w, str(w))

		getChildren(window.children())

	@qtdb.dbg_info
	def launch(class_, *args):
		window = class_(*args)
		_trackObjects(window.widget)

		if qshot.STANDALONE:
			import qshot.qt.darkscheme as dar
			dar.applyScheme(window.widget)

		# preselect gunn
		index = window.assetList.model().index(0,0).child(0, 0)
		window.assetList.setCurrentIndex(index)
		window._onAssetListClicked(window.assetList.currentItem(), 1)

		window.show()
		return window

	window = launch(PublishedWindow, parent, None)
	if 'maya' in sys.executable:
		SINGLETON_WIDGETS[name] = window
		import qshot.configg.colors.dark_stylesheet as sheet
		window.setStyleSheet(sheet.QHEADER)
	if run:
		sys.exit(app.exec_())
	else:
		return window


if __name__=='__main__':
	app = QtGui.QApplication.instance() or QtGui.QApplication([])
	window = PublishedWindow(None, None)
	import qshot.qt.darkscheme as scheme
	scheme.applyScheme(window)
	window.show()
	sys.exit(app.exec_())