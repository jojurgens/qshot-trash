# pyright: reportGeneralTypeIssues=false
# pyright: reportOptionalMemberAccess=false

from qshot.qsix import unicode
import datetime as dt
import qshot
from qshot import application
from qshot.gui.pages import entity_grid as gr
from qshot.qt import QtGui, QtCore, qtwidgets2 as qtw
from .. import app as qclock_app
from .. import config
from ..config import constants as const, SHOW_COMMENT_POPUP

from qshot import loggers
from qshot.qsix import unicode
LOG = loggers.getLogger(__name__)


class TaskWorkFrame(QtGui.QFrame):
	gridSelectionChangedSignal = QtCore.Signal(dict)
	dataSavedSignalFromQlockPanel = QtCore.Signal(str, object)
	_hideToolBar = True
	_qshotClass = application.EntityWindow.taskwork
	_title = 'Qshot Tasks'
	_what = 'Tasks'
	_subscribe_props = 'tasks'

	from qshot.entities.taskwork.page.taskwork_page import Page as _pageClass

	def __init__(self, parent, app, user, date, showSubmitButton=False):
		super(TaskWorkFrame, self).__init__(parent)
		isinstance(app, qclock_app.QClock)
		self.setObjectName(self.__class__.__name__)

		if config.SUBSCRIBE:
			self.subscribe(app)
		else:
			app._app_connect(self)

		self.setFrameShape(QtGui.QFrame.NoFrame)
		with qtw.VBoxLayout(self) as self.mainLayout:
			self.setLayout(self.mainLayout)
			with qtw.HBoxLayout() as self.topHorizontalLayout:
				#self._makeLabel(self._title)
				self.topHorizontalLayout.addItem(QtGui.QSpacerItem(1, 1, QtGui.QSizePolicy.Expanding,
																   QtGui.QSizePolicy.Minimum))
				self.toogleToolbarButton = qtw.PushButton(self, clicked=self.toggleToolbar)

			self.innerLayout = QtGui.QVBoxLayout()
			self.mainLayout.addLayout(self.innerLayout)
			self.innerLayout.setContentsMargins(20, 0, 0, 0)

		self.buildPage(app)
		self._addPageToLayout()

	if config.SUBSCRIBE:
		def subscribe(self, app):
			app.subscribe(self, self._subscribe_props)

		def propsChanged(self, props):
			print("propsChanged: '%s' (%s)" % (self.objectName(), self))
			self.page.pageGrid.LOADER.fillGrid(props[self._subscribe_props])
	else:
		def contextChanged(self, context):
			self.page.pageGrid.LOADER.fillGrid(context[self._subscribe_props])

	def buildPage(self, app):
		"""Build a Qshot page for the panel's entity type"""
		# Note: while mkost of QClock is designed to be a standalone as
		# possible,  this part digs deep into Qshot's internal spaghetti.
		# So wait for Jo to wake up if you get stuck here...
		args = {
		    'auto_load': False,
		    'gridConfig': {'showSwitchWidget': False, 'showingInQClock': True},
		    'has_right_sidebar': True,
		    'has_sidebar': False,
		    'objectName2018': 'QClock2/TaskWork',
		    'viewLayout_box': False,
		    'viewLayout_card': False
		}
		# FixMe: Passing classes to Page is anbsolute spaghetti terror
		classes = self._pageClass._config_overrides['classes']#.copy() # ugly old spaghetti
		classes[qshot.constants.PAGE_GRID] = Grid
		page = self._pageClass(parent = self,
		                       APPX = app,
		                       project = qshot.config.default_projects['NO_PROJECT'],
		                       **args) # type: qshot.gui.pages.entity_page.EntityPage
		isinstance(page, qshot.gui.pages.entity_page.EntityPage)
		#page.config_page.has_right_sidebar = False # must be forced, fix later
		page.buildPage()
		self.grid = page.PANELS._mainGrid()
		self.toolbar = page.PANELS.mainPage.toolBar
		self.page = page
		#self.toolbar.hide()

		self.grid.SHITBALL_PARTY.connect(lambda x: self._modelDataEdited(x))
		self.grid.signal_gridSelectionChanged.connect(
		    self.gridSelectionChangedSignal)

	def _addPageToLayout(self):
		self.innerLayout.addWidget(self.toolbar)
		self.innerLayout.addWidget(self.grid.VIEW)

		# Some stupid page arg bug - fix later
		if self.page.gui.rightPane:
			self.page.gui.rightPane.hide()

		if self._hideToolBar:
			self.toggleToolbar(hide=True)

	def _modelDataEdited(self, data):
		LOG.info('_modelDataEdited')
		assert data['rows'][0]['entity_type']=='TaskWork'
		result = self.app.set_taskwork_value(ids = [x['id'] for x in data['rows']],
											 column = data['column'],
											 value = data['value'],
											 return_type = 'dict')
		"""
		# Move this to app: Returning only the changed columns AS WELL AS any
		# other affected columns - eg frames/seconds when changing cut_in/out
		changed = []
		for row in result:
			changed.append({'entity_type': row['entity_type'],
				            'id': row['id'],
				            data['column']: row[data['column']]})

		if hasattr(self.page.pageGrid.gridUpdater, 'updateRows'):
			# Update the source data and delete any cached attributes on each row.
			# This method is removed in Qshot 3.8
			self.page.pageGrid.gridUpdater.updateRows(changed, caller='qclock._modelDataEdited')
		"""
	def _makeLabel(self, text):
		label = qtw.Label(text)
		font = QtGui.QFont()
		font.setPointSize(12)
		font.setBold(True)
		font.setWeight(75)
		label.setFont(font)
		return label

	def toggleToolbar(self, show=None, hide=None):
		if self.toolbar.isVisible() or (hide is True and show is not True):
			self.toolbar.hide()
			self.toogleToolbarButton.setText('Add...')
		else:
			self.toolbar.show()
			self.toogleToolbarButton.setText('Hide')


class WorkFrame(TaskWorkFrame):
	_qshotClass = application.EntityWindow.work
	from qshot.entities.work.page.work_page import Page as _pageClass

	_title = 'Qore Activities'
	_what = 'Activities'
	_subscribe_props = 'activities'

	showPopupMessageSignal = QtCore.Signal(unicode)

	def __init__(self, *args, **kwargs):
		super(WorkFrame, self).__init__(showSubmitButton=False, *args, **kwargs)
		self._previousFilters = None
		self.toogleToolbarButton.hide()

	def buildPage(self, *args, **kwargs):
		super(WorkFrame, self).buildPage(*args, **kwargs)
		from qshot.entities.work.page import work_page, work_toolbar
		isinstance(self.toolbar, work_toolbar.ToolBar)
		isinstance(self.page, work_page.Page)
		self.page.pageGrid._dataSavedSignalFromPageGrid.connect(self._onSave)


	#if config.SUBSCRIBE:
	#	def propsChanged(self, props):
	#		self.page.pageGrid.LOADER.fillGrid(props[se])
	#else:
	#	def contextChanged(self, context):
	#		self.page.pageGrid.LOADER.fillGrid(context.activities)

	def _onSave(self, grid, args):
		self.showPopupMessageSignal.emit('Data saved to Qore')

	def _modelDataEdited(self, data):
		self.app.update_fm_activities(data['rows'], data['column'], data['value'])


class ShinyNewGui(TaskWorkFrame):
	_hideToolBar = True
	_subscribe_props = 'qclock_entries'

	def __init__(self, *args, **kwargs):
		super(ShinyNewGui, self).__init__(*args, **kwargs)
		self.toogleToolbarButton.hide()

		if SHOW_COMMENT_POPUP:
			from . import comment_popup
			self.editorPopup, self.bubblePopup = comment_popup.createPopups(self)
			self.grid.VIEW.mousePressed.connect(self.gridSelectionChanged)
			#self.grid.signal_gridSelectionChanged.connect(self.gridSelectionChanged2)

	from qshot.entities.qclock.page.qclock_page import Page as _pageClass
	def buildPage(self, app):
		super(ShinyNewGui, self).buildPage(app)
		self.grid.setGroupingNEW('source')
		self.mainLayout.addWidget(SummaryWidget(self))

	def _addPageToLayout(self):
##		self.splitter = QtGui.QSplitter(self)
		self.innerLayout.addWidget(self.page.widget)
##		self.splitter.addWidget(self.page.widget)
##		self.splitter.addWidget(QtGui.QPushButton('skdjsksjd'))
##		self.innerLayout.addWidget(self.grid.VIEW)

		# Some stupid page arg bug - fix later
##		if self.page.gui.rightPane:
		self.page.gui.rightPane.show()

		if self._hideToolBar:
			self.toggleToolbar(hide=True)

	#def contextChanged(self, context):
	#	self.page.pageGrid.LOADER.fillGrid(context.qclock_entries,
	#									   selectRowsAfterLoad=False)


	if config.SUBSCRIBE:
		def propsChanged(self, props):
			print("propsChanged: '%s' (%s)" % (self.objectName(), self))
			self.page.pageGrid.LOADER.fillGrid(props[self._subscribe_props],
											   selectRowsAfterLoad=False)
	else:
		def contextChanged(self, context):
			self.page.pageGrid.LOADER.fillGrid(context[self._subscribe_props],
										   selectRowsAfterLoad=False)
	def toggleToolbar(self, show=None, hide=None):
		pass

	def _modelDataEdited(self, data):
		app = qshot.get_app(self)
		app.message_from_child(const.EDIT_WEEKVIEW, data)


	if SHOW_COMMENT_POPUP:
		def gridSelectionChanged(self, data):
			self.hidePopups()

		def hidePopups(self):
			self.editorPopup.hide()
			self.bubblePopup.hide()

	#def gridSelectionChanged2(self, data):
	#	self.hidePopups()


class Grid(gr.PageGrid):
	SHITBALL_PARTY = QtCore.Signal(dict)
	if SHOW_COMMENT_POPUP:
		def __init__(self, *args, **kwargs):
			super(Grid, self).__init__(*args, **kwargs)
			self.VIEW # type: qshot.qgrid2.view.TreeView
			self.VIEW.editorPopup = None # type: ignore
			self.VIEW.bubblePopup = None # type: ignore
			self.createPopups()
			if config.SUBSCRIBE:
				app = qshot.get_app(self)
				app.subscribe(self, ['_dates'])
			self.setObjectName('qclock-grid')

		def _bubbleCLicked(self):
			self.VIEW.bubblePopup.hide()
			self.VIEW.editorPopup.show()
			self.VIEW.editorPopup.raise_()
			self.VIEW.editorPopup.textEdit.setFocus()

		def createPopups(self):
			from qshot.apps.qclock.gui.comment_popup import createPopups
			if self.VIEW.editorPopup:
				self.VIEW.editorPopup.deleteLater()
				self.VIEW.bubblePopup.deleteLater()
			self.VIEW.editorPopup, self.VIEW.bubblePopup = createPopups(self.VIEW)
			self.VIEW.bubblePopup.clicked.connect(self._bubbleCLicked)

			def load(self, *args, **kwargs):
				self.VIEW.QMODELINDEX_BURN_IN_HELL = True
				self.VIEW.editorPopup.hide(save=False)
				self.VIEW.bubblePopup.hide()
				super(Grid, self).load(*args, **kwargs)
				self.VIEW.QMODELINDEX_BURN_IN_HELL = False

	def load(self, *args, **kwargs):
		assert not kwargs.pop('slectRows', None)
		slectedRows = [x['id'] for x in self.selectedData()]
		super(Grid, self).load(slectRows=slectedRows, scrollTo=False,
							   *args, **kwargs)

	def _onDataChanged(self, data):
		"""
		Intercept standard Qshot saving functionality and just push signal
		straight up to app. This is just a feeble attempt at untangling 12 years of
		spaghetti"""
		self.SHITBALL_PARTY.emit(data)

	if config.SUBSCRIBE:
		def propsChanged(self, props):
			print("propsChanged: '%s' (%s)" % (self.objectName(), self))
			headers = {col.code: col for col in self.COLUMNS._columns_}
			if 'mon' in headers:
				for i, day in enumerate(['mon', 'tue', 'wed', 'thu',
										 'fri', 'sat', 'sun']):
					date = props['_dates'][i]
					if dt.date.today() in self.context._dates:
						headers[day].nicename = date.strftime('%a\n')
					else:
						headers[day].nicename = date.strftime('%a\n%b %d')
	else:
		def contextChanged(self, context):
			headers = {col.code: col for col in self.COLUMNS._columns_}
			if 'mon' in headers:
				for i, day in enumerate(['mon', 'tue', 'wed', 'thu',
										 'fri', 'sat', 'sun']):
					date = context._dates[i]
					if dt.date.today() in context._dates:
						headers[day].nicename = date.strftime('%a\n')
					else:
						headers[day].nicename = date.strftime('%a\n%b %d')


class SummaryWidget(qtw.Widget):
	def __init__(self, parent):
		super(SummaryWidget, self).__init__(parent)
		app = qshot.get_app(self)
		app._app_connect(self)
		self.setMaximumHeight(40)
		with qtw.HBoxLayout(self) as self.mainLayout:
			self.setLayout(self.mainLayout)
			self.mainLayout.setContentsMargins(0,0,0,0)
			self.mainLayout.setSpacing(0)

			if qshot.DEBUGMODE:
				from qshot.lib.qdebug.widgets import build_debugbar
				self.debugBar = build_debugbar(self)
				self.debugBar.setFixedWidth(145)
				self.mainLayout.addWidget(self.debugBar)
			else:
				qtw.Label('', width=278)

			self.dayLabels = {}
			for day in ['mon', 'tue', 'wed', 'thu',
						'fri', 'sat', 'sun', 'total']:
				with qtw.VBoxLayout(contentsMargins=[0,0,0,0]):
					qtw.Label(day,
							  styleSheet = 'font-weight: bold; color:rgb(150,150,150)', #, background-color:yellow
							  alignment = QtCore.Qt.AlignRight)
					self.dayLabels[day] = qtw.Label('7.5',
													width=50,
													alignment = QtCore.Qt.AlignRight)
			self.mainLayout.addItem(QtGui.QSpacerItem(1, 1,
											  QtGui.QSizePolicy.Expanding,
											  QtGui.QSizePolicy.Fixed))

	def contextChanged(self, context):
		entries = context.qclock_entries
		days = {}
		total = 0
		for day in ['mon', 'tue', 'wed', 'thu',
					'fri', 'sat', 'sun']:
			hours = sum([(x['days'][day].get('hours', 0) or 0) for x in entries])
			days[day] = hours
			total += hours
			self.dayLabels[day].setText(str(hours))

			# Change color of label when people are working too much
			textColor = ''
			if hours > 9:
				textColor = 'color:orange'
			elif not hours:
				# dim text if no hours worked
				textColor = 'color:rgb(150,150,150)'
			self.dayLabels[day].setStyleSheet(textColor)

		self.dayLabels['total'].setText(str(total))
		if total > 40:
			self.dayLabels['total'].setStyleSheet('color:orange')
		elif total:
			self.dayLabels['total'].setStyleSheet('color:yellow')

