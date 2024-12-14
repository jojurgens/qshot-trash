import datetime as dt
import qshot
from qshot import application
import qshot.lib.helpers as h
import qshot.icons2 as qicons
from qshot.qt import QtGui, QtCore, qtwidgets2 as qtw, qthelpers as qth
from qshot.gui.pages import entity_grid as gr
if qshot.debug.DEBUGGERI.qgrid==2:
	from qshot.qgrid2.stuff.group_summary import _floatToStr
else:
	from qshot.qgrid.qgrid3.stuff.group_summary import _floatToStr
from .. import app as qclock_app
from ..config import constants as const, SHOW_COMMENT_POPUP


from qshot import loggers
LOG = loggers.getLogger(__name__)

if qshot.TYPE_CHECKING:
	from ..app import Context, QClock
	from ..datatypes import QClockRow
	from qshot import qgrid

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

		self.subscribe(app)

		self.setFrameShape(QtGui.QFrame.NoFrame)
		with qtw.VBoxLayout(self) as self.mainLayout:
			self.setLayout(self.mainLayout)
			with qtw.HBoxLayout() as self.topHorizontalLayout:
				self.topHorizontalLayout.addItem(
					QtGui.QSpacerItem(1, 1, QtGui.QSizePolicy.Expanding, QtGui.QSizePolicy.Minimum)
				)
				self.toogleToolbarButton = qtw.PushButton(self, clicked=self.toggleToolbar)

			self.innerLayout = QtGui.QVBoxLayout()
			self.mainLayout.addLayout(self.innerLayout)
			self.innerLayout.setContentsMargins(20, 0, 0, 0)

		self.buildPage(app)
		self._addPageToLayout()

	def subscribe(self, app):
		app.subscribe(self, self._subscribe_props)

	def propsChanged(self, props):
		LOG.debug("propsChanged: '%s' (%s)" % (self.objectName(), self))
		self.page.pageGrid.LOADER.fillGrid(props[self._subscribe_props])

	def buildPage(self, app):
		"""Build a Qshot page for the panel's entity type"""
		# Note: while most of QClock is designed to be a standalone as
		# possible, this part digs deep into Qshot's internal spaghetti.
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
		result = self.app.set_taskwork_value(
			ids = [x['id'] for x in data['rows']],
			column = data['column'],
			value = data['value'],
			return_type = 'dict'
		)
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
	def buildPage(self, app): # type: (QClock) -> None
		super(ShinyNewGui, self).buildPage(app)
		self.grid.setGroupingNEW('qr_data_type')
		self.mainLayout.addWidget(SummaryWidget(self))

	def _addPageToLayout(self):
		self.innerLayout.addWidget(self.page.widget)

		# Some stupid page arg bug - fix later
		self.page.gui.rightPane.show()

		if self._hideToolBar:
			self.toggleToolbar(hide=True)

	def propsChanged(self, props):
		LOG.debug("[context] propsChanged, updating %s" % qth.simpleRepr(self))
		self.page.pageGrid.LOADER.fillGrid(
			props[self._subscribe_props], selectRowsAfterLoad=False
		)

	def toggleToolbar(self, show=None, hide=None):
		pass

	def _modelDataEdited(self, data):
		app = qshot.get_app(self) # type: QClock
		app.message_from_child(const.EDIT_WEEKVIEW, data)

	if SHOW_COMMENT_POPUP:
		def gridSelectionChanged(self, data):
			self.hidePopups()

		def hidePopups(self):
			self.editorPopup.hide()
			self.bubblePopup.hide()


class Grid(gr.PageGrid):
	SHITBALL_PARTY = QtCore.Signal(dict)
	if SHOW_COMMENT_POPUP:
		def __init__(self, *args, **kwargs):
			super(Grid, self).__init__(*args, **kwargs)
			self.VIEW.editorPopup = None # type: ignore
			self.VIEW.bubblePopup = None # type: ignore
			self.createPopups()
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
	else:
		def __init__(self, *args, **kwargs):
			super(Grid, self).__init__(*args, **kwargs)
			app = qshot.get_app(self)
			app.subscribe(self, ['_dates'])
			self.setObjectName('qclock-grid')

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

	def propsChanged(self, props):
		LOG.debug("[context] propsChanged: %s" % qth.simpleRepr(self))
		today = dt.date.today()
		columnConfigs = {col.code: col for col in self.COLUMNS._columns_}
		if 'mon' in columnConfigs:
			for i, day in enumerate(['mon', 'tue', 'wed', 'thu', 'fri', 'sat', 'sun']):
				date = props['_dates'][i]
				if date == today:
					columnConfigs[day].nicename = date.strftime('* %a\n%b %d')
				else:
					columnConfigs[day].nicename = date.strftime('%a\n%b %d')

				# I spent an hour locating this point in the code, so...
				columnConfigs[day]._QCLOCK_DAY_NAME_OVERRIDE = __file__


class SummaryWidget(qtw.Widget):
	"""
	Displays a summary of the total hours worked each day and the user's flex hours.

	- **Flex Hours Label**: Shows the current flex hours with tooltip explanations.
	- **Day Labels**: Displays total hours for each day of the week.
	- **Refresh Button**: Allows the user to manually refresh flex hours.

	**Functionality:**

	- Updates when the application context changes.
	- Calculates and displays total hours per day and week.
	- Changes label colors based on hours worked (e.g., highlighting overtime).
	- Provides tooltips and help information.
	"""

	_flexHelp = (
		'Shows how many hours of flexi time that you have,'
		'\nup until and including the current day.'
		'\nValues are shown per-week, so that you can'
		'\nstep back to previous weeks and see the status'
		'\nyou had at that point.'
		'\nNote that if you have just changed your hours,'
		'\nit may take up to a few minutes before the'
		'\nflexi hours number has been updated'
	)

	def __init__(self, parent):
		super(SummaryWidget, self).__init__(parent)
		app = qshot.get_app(self) # type: qclock_app.QClock
		app._app_connect(self)
		self.setMaximumHeight(40)
		with qtw.HBoxLayout(self) as self.mainLayout:
			self.setLayout(self.mainLayout)
			self.mainLayout.setContentsMargins(30,0,0,0)
			self.mainLayout.setSpacing(0)

			with qtw.VBoxLayout():
				qtw.Label('', maximumHeight=10, toolTip=self._flexHelp)
				self.flexHoursRefreshButton = qtw.PushButton(
					'',
					size = [20, 20],
					flat = True,
					clicked = self._requestRefresh,
					icon = qicons.actions.reload.QIcon,
					toolTip = self._flexHelp
				)
			self.flexHoursLabel = qtw.Label('', width=334)

			self.dayLabels = {}
			for day in ['mon', 'tue', 'wed', 'thu',
						'fri', 'sat', 'sun', 'total']:
				with qtw.VBoxLayout(contentsMargins=[0, 0, 0, 0]):
					qtw.Label(
						day,
						styleSheet = 'font-weight: bold; color:rgb(150,150,150)', #, background-color:yellow
						alignment = QtCore.Qt.AlignRight
					)
					self.dayLabels[day] = qtw.Label(
						'7.5', width=50, alignment = QtCore.Qt.AlignRight
					)
			self.mainLayout.addItem(
				QtGui.QSpacerItem(1, 1, QtGui.QSizePolicy.Expanding, QtGui.QSizePolicy.Fixed)
			)

	def contextChanged(self, context): # type: (Context) -> None
		"""Updates the displayed hours and flex hours when the context changes. """
		activity_rows = context.qclock_entries # type: list[QClockRow]
		days = {} # type: dict[str, float]
		total = 0
		for day in ['mon', 'tue', 'wed', 'thu', 'fri', 'sat', 'sun']:
			hours = sum([
				(x.qr_days[day]['tw_hours'] or 0)
				for x in activity_rows
			])
			days[day] = hours
			total += hours
			self.dayLabels[day].setText(_floatToStr(hours))

			# Change color of label when people are working too much
			textColor = ''
			if hours > 9:
				textColor = 'color:orange'
			elif not hours:
				# dim text if no hours worked
				textColor = 'color:rgb(150,150,150)'
			self.dayLabels[day].setStyleSheet(textColor)

		self.dayLabels['total'].setText(_floatToStr(total))
		if total > 40:
			self.dayLabels['total'].setStyleSheet('color:orange')
		elif total:
			self.dayLabels['total'].setStyleSheet('color:yellow')

		if context.flex_hours is None:
			hoursStr = ''
		elif context.flex_hours:
			hoursStr = (
				u'<font color=lightgrey><br>'
				u'<b>Flexi Hours: </b></font>'
				u'<font color=yellow>{flex:.1f}</font>'
				u'<font color=grey>{date}</font>'
			)
		else:
			hoursStr = '<font color=grey><b>Flexi Hours:</b> 0</font>'

		last_day_in_week = h.days_in_week(context.date.year, context.week)[1]
		if last_day_in_week > dt.date.today():
			last_day_in_week = ''
		else:
			last_day_in_week = ' (%s)' % last_day_in_week.strftime('%b %d')

		self.flexHoursLabel.setText(
			hoursStr.format(
				username = context.user['shortname'],
				flex = context.flex_hours,
				date = last_day_in_week
			)
		)

	def _requestRefresh(self):
		"""Requests a refresh of flex hours when the refresh button is clicked"""
		app = qshot.get_app(self)
		app.message_from_child('refresh_user_flexi_hours')

