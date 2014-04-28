"""
The Details class was originally written for the Project page sidebar, whereas
the DetailsTab class is meant for tabs onthe Asset, Shot, etc page.

This is a somewhat hacky reimplementation of the original class. All this
needs to be reconfigured and refactored and cleaned up at some later poihnt.
"""
from qshot.qt import QtCore, QtGui, Qt, QtWebKit
import qshot.qt.icons as qicons
import qshot.config as CONFIG
TIP = CONFIG._set_tooltip
import qshot.gui.pages.details as details
import qshot.gui.pages.details_scratch as details_scratch
import qshot.gui.taskfilters as taskfilters
from qshot.loggers import register_logger, get_logname
_LOGNAME = get_logname(__file__)

class DetailsTab(details.Details):
	__debug = register_logger(_LOGNAME+'.QshotWindow').debug

	def __init__(self, parent, page_type, projectname, DADDY, standalone=False):
		self.__debug('')
		self.page_type = page_type # a/s
		self.projectname = projectname
		self.temp_html_file = ''
		self.current_quicktime = ''
		self.DADDY = DADDY
		self.config_page = self.DADDY.config_page
		self._standalone = standalone
		#self.SIDEBAR = sidebar
		self.__CURRENT_ENTITY = None

		if self.page_type=='Asset':
			import qshot.entities.asset.page.ui.asset_details_tab_ui as ui
		else:
			if self.page_type == 'Sequence' or projectname=='solan2':
				import qshot.entities.sequence.page.ui.sequence_details_ui as ui
			elif self.page_type == 'Shot' and projectname == 'solan':
				import qshot.entities.shot.page.ui.shot_details_solan_ui as ui
			else:
				import qshot.entities.shot.page.ui.shot_details_ui as ui

		super(DetailsTab, self).__init__(parent, ui, sidebar=False, standalone=standalone)
		TIP(self, self.page_type+'Details 78459')


	def on_taskbox_something_changed(self, what, step, data):
		self.__debug('')
		reload(details_scratch)
		details_scratch.on_taskbox_something_changed(self, what, step, data)


	def setupGui(self, ui):
		self.__debug('DetailsTab.setupGui')
		self.gui = super(DetailsTab, self).setupGui(ui)
		if self.SIDEBAR:
			return self.gui

		self.task_box = taskfilters.TaskFilters(self, self.page_type, None, self.projectname,
	                                        useBoringCombo=True)
		self.task_box.signal_something_changed2.connect(self.on_taskbox_something_changed)

		height = len(self.task_box.rows)*25
		if height < 60:
			height = 60
		self.gui.tasksContainer.setMinimumHeight(height+40)
		self.gui.tasksContainer.setMaximumHeight(height+40)
		layout = self.gui.tasksContainer.layout()
		if not layout:
			layout = QtGui.QHBoxLayout(self.gui.tasksContainer)
			self.gui.tasksContainer.setLayout(layout)
		#layout.addWidget(QtGui.QPushButton('FAEN'))
		layout.addWidget(self.task_box)
		if hasattr(self.gui, 'tasksContainerPlaceholder'):
			self.gui.tasksContainerPlaceholder.hide()

		try:
			#self.gui.solan_demoFrame.hide()
			self.gui.tearOff.setIcon(qicons.gui.open_in_new_window.getQIcon())
			self.gui.tearOff.hide()
		except:
			pass
		if hasattr(self.gui, 'button_revert'):
			self.gui.button_revert.hide()

		if hasattr(self.gui, 'webView'):
			self.gui.webView.setUrl(QtCore.QUrl(''))
			self.gui.webView.settings().setAttribute(QtWebKit.QWebSettings.PluginsEnabled, True)
			self.gui.webView.page().mainFrame().setScrollBarPolicy(QtCore.Qt.Vertical, QtCore.Qt.ScrollBarAlwaysOff)
			self.gui.webView.page().mainFrame().setScrollBarPolicy(QtCore.Qt.Horizontal, QtCore.Qt.ScrollBarAlwaysOff)
			self.gui.webView.setMinimumSize(QtCore.QSize(615, 400))
			self.gui.webView.hide()

			if hasattr(self.gui, 'thumbSucker23'):
				self.gui.thumbSucker23.clicked.connect(self.show_webview)

		if hasattr(self.gui, 'gridContainer'):
			import qshot.gui.pages.entity_tabs as entity_tabs
			self._WIDGETNAMEX = 'sdjksjdkjskjdksjjdskdjksj'

##			class ShotBox(entity_tabs.EntityTab):
##				_widget_namex = 'ShotBox'
##
##				def __init__(self, parent, config_page):
##					self._WIDGETNAMEX = parent._WIDGETNAMEX + '/ShotBox'
##					super(ShotBox, self).__init__(parent, 'Shot', config_page)
##					self.content.link_type = 'Shot'
##
##				def load(self, shit):
##					self.content.load(shit)
##
##			tab = ShotBox(self, self.config_page)
##			layout = QtGui.QVBoxLayout()
##			layout.addWidget(tab)
##			self.gui.gridContainer.setLayout(layout)

			import qshot.gui.pages.entity_grid as entity_grid
			args = dict(DADDY = self,
		            page_type      = self.config_page['page_type'],
		            projectname    = self.config_page['projectname'],
		            name           = self.config_page['page_type']+'/DetailsTab',
		            app_id         = self.config_page['app_id'],
		            parent_widget  = self,
		            classes        = self.config_page['classes2'],
		            gridConfig     = {'enableDragXXX': False,
		                              'acceptDropXXX': True,
		                              'thumbnailRatio': 1.7777777,
		                              'initialView': 'boxView'},
		            auto_load      = True
		            )
			self.GRID = entity_grid.Grid(**args)
			self.GRID.add_view()
			self.gui.grid_mainLayout = self.GRID.views().setupLayout(self)
			self.gui.gridContainer.setLayout(self.gui.grid_mainLayout)
			self.GRID.views().setLayout('boxView')
			self.GRID.CONTROLLER.signal_afterSelectionChanged.connect(
			    self._on_grid_selection_changed)
			self.GRID.CONTROLLER.signal_selectionChanged.connect(
			    self._on_grid_selection_changed2)
			#self.gui.grid_mainLayout.show()

		return self.gui


	def _on_grid_selection_changed(self, view, rows):
		self.__debug('')
		self.set_entity(rows[-1])

	def _on_grid_selection_changed2(self, view, rows):
		self.__debug('')
		ent = rows[-1].sourcedata
		#if ent['id'] != self.gui.f_id
		self.set_entity(ent)

##	def wheelEvent(self, event):
##		numDegrees = event.delta() / 8
##		numSteps = numDegrees / 15.0
##		mouseDirection = ('down','up')[event.delta()>0]
##		if mouseDirection=='down':
##			self.gui.gridCombo.selectNext()
##		else:
##			self.gui.gridCombo.selectPrevious()

	def set_values(self, rows):
		self.__debug('DetailsTab.set_values')
		if not rows:
			self.clear()
			return
		#if not self.SIDEBAR:
		rows = [rows[0]]

		# always update when switching, in case data has been changd in grid
		#if rows[0]['id']==self.__CURRENT_ENTITY:
		#	return
		self.__CURRENT_ENTITY = rows[0]['id'] # huh, why only id?

		super(DetailsTab, self).set_values(rows)
		if not self.SIDEBAR:
			self.set_taskbox_values(rows)

		import qshot.entities.shot.page.shot_details_scratch as scratch
		if 'jj' in __file__:
			print 'reload', scratch
			reload(scratch)
		scratch.set_values(self, rows)

		#self.set_filmstrip(self.initial_values[0])
		self.show_filmstrip() # always hide webview when loading new entity


	def set_taskbox_values(self, rows):
		self.__debug('DetailsTab.set_taskbox_values')
		reload(details_scratch)
		details_scratch.set_taskbox_values(self, rows[0])


	def show_webview(self):
		self.__debug('DetailsTab.show_webview')
		w = self.gui.webView.width()
		h = self.gui.thumbSucker23.height()
		self.gui.webView.resize(QtCore.QSize(w,h))
		self.gui.webView.setMinimumHeight(h)
		self.gui.webView.setMaximumHeight(h)
		self.gui.thumbSucker23.hide()
		self.gui.webView.setHtml('')
		self.gui.webView.show()
		QtGui.QApplication.processEvents()

		import qshot.gui.pages.details_scratch as scratch
##		if 'jj' in __file__:
##			print 'reload', scratch
##			reload(scratch)
		scratch.set_webviewBABY(self, self.initial_values)


	def show_filmstrip(self):
		self.__debug('DetailsTab.show_webview')
		h = self.gui.webView.height()
		self.gui.webView.hide()
		#self.gui.thumbSucker23.resize(QtCore.QSize(self.gui.thumbSucker23.width(),
		#                                           self.gui.webView.height()))
		#self.gui.thumbSucker23.setMinimumHeight(h)
		if hasattr(self.gui, 'thumbSucker23'):
			self.gui.thumbSucker23.show()
			self.gui.thumbSucker23.fitHeight()
		self.set_filmstrip(self.initial_values[0])
		self.gui.webView.setHtml('')


	def set_filmstrip(self, entity):
		self.__debug('')
		if hasattr(self.gui, 'thumbSucker'):
			if entity['thumbnail']:
				self.gui.thumbSucker.setSource(entity['thumbnail']['thumbnail'],
			                                   entity['thumbnail']['filmstrip'])
				self.gui.thumbSucker23.setSource(entity['thumbnail']['thumbnail'],
			                                    entity['thumbnail']['filmstrip'],
			                                    entity['thumbnail'].get('movie'))


	def clear(self): # from messy home version. test this!
		self.__debug('DetailsTab.clear')
		super(DetailsTab, self).clear()

		self.__debug('DetailsTab.clear clear webview')
		if hasattr(self.gui, 'webView'):
			self.gui.webView.setHtml('')
			self.current_quicktime = None
		self.__CURRENT_ENTITY = None






def demo_tab():
	import qshot.entities.project.page.ui.asset_details_ui as ui
	from qshot.qt.window import MainWindow

	class Demo(MainWindow):
		_app_id = ('x', 'y')
		def __init__(self, parent=None):
			super(Demo, self).__init__(parent)
			self.resize(270, 1000)

		def setupUi(self, parent):
			widget = QtGui.QWidget()
			self.setCentralWidget(widget)

			gui = ui.Ui_Form()
			gui.setupUi(widget)


			def on_save(x):
				import pprint
				text.setHtml('<pre>%s</pre>'%pprint.pformat(x))

			#gui.button_save.clicked.disconnect(gui.save)
			gui.button_save.clicked[bool].connect(on_save)


	Demo.launch(dark=True)

if __name__=='__main__':
	demo_tab()
