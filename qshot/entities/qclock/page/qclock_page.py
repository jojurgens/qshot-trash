from qshot.qt import QtGui
from qshot.qsix import reload
from qshot import constants as c
from qshot import loggers
from qshot import Path
from qshot.api import taskwork as api_taskwork
import qshot.gui.menus
from qshot.qt import pyqode
import qshot.gui.pages.entity_page as entity_page
import qshot.entities.qclock.form.qclock_form as form
import qshot.entities.qclock.page.qclock_menu as menu
import qshot.apps.qclock.config as qclock_config

if qshot.TYPE_CHECKING:
	from qshot._typing import qclock_toolbar # type: ignore # noqa

class DebigWidget(QtGui.QWidget):
	def __init__(self, parent, *args, **kwargs):
		super(DebigWidget, self).__init__(parent)
		lay = QtGui.QHBoxLayout(self)
		self.setLayout(lay)
		self.editor = pyqode.CodePanel(self)
		lay.addWidget(self.editor)

	def _formBuilt(self, *args, **kwargs):
		pass

	def loadPanel(self, parentPageData):
		data = parentPageData[0].__dict__.copy()
		sql_query = data.pop('_QUERY')
		[data.pop(k, None) for k in ('_db_row', 'entity_type', 'icon', 'hello', )]
		days = {}#data.pop('days')
		for d, daydata in data.pop('qr_days').items():
			dayentry = {}
			for k in ('activity', 'qr_date', 'tw_id', 'tw_hours', 'tw_comment'):
				if daydata.get(k):
					dayentry[k] = daydata[k]
			days[d] = dayentry
		data['DAYS'] = days
		data['qr_task']['entity_type'] = 'Task'
		data['qr_task'] = qshot._entity_hash(data['qr_task'])
		data['TASKGROUP'] = data.pop('qr_taskgroup')

		# and then some
		data2 = {}
		for k, v in data.items():
			data2[k.replace('qr_', '')] = v


		import pprint
		text = '%s\n%s\n%s' % (
			pprint.pformat(data2).replace("u'", "'").replace('L,', ',').replace('\t', '    '),
			'*' * 50,
			sql_query.replace('`', '')
		)

		tempfile = Path(__file__).parent / '.temp.py'
		tempfile.write(text)
		self.editor.openFile(tempfile)


def _qclockSidePanels():
	panels = [(
		'Form', {
			'class': form.Form,
			'trf_pageType': qshot.constants.QCLOCK_DATA,
			'trf_hello': 'f3fqf',
			'code': 'version',
			'name': 'Details',
			'icon': 'qicons.actions.edit_document'
			}
		)
	]

	if qclock_config.QCLOCK_DEV:
		panels.append((
			'Debug', {
				'class': DebigWidget,
				'trf_pageType': 'piss',
				'trf_hello': 'f3fqf',
				'code': 'version',
				'name': 'Debug',
				'icon': 'qicons.actions.edit_document'
			}
		))
	return panels


class Page(entity_page.EntityPage):
	page_type = qshot.constants.QCLOCK_DATA
	_log = loggers.getLogger(__name__+'.Page')

	_config_overrides = {
	    'gridConfig2017': {
	        'defaultGrouping': 'qr_data_type',
			'overrideSavedGrouping': True,
			'preserveSourceDataType': True
	    },

	    'pageConfig2017': {
	        'has_sidebar': True,
	        'sidebar_width': 300,
			'auto_load': True,
	        'side_tabs': _qclockSidePanels(),
		},
	    c.PAGE_CLASSES: {
	        c.QGRID_MENU: menu.ViewContextMenu
	    },
	}

	def __init__(self, *x, **xx):
		super(Page, self).__init__(*x, **xx)
		if qshot.TYPE_CHECKING:
			self.toolBar = self.toolBar # type: qclock_toolbar.ToolBar
	"""
	def buildPage(self, *args, **kwargs):
		super(Page, self).buildPage(*args, **kwargs)
		if qshot.TYPE_CHECKING:
			self.toolBar = self.toolBar # type: qclock_toolbar.ToolBar
	"""
	def _on_hotkey_pressed(self, hotkey):
		if hotkey in ('Escape','Esc','esc') and qshot._RUNNING_QCLOCK:
			self.pageGrid.hidePopups()
		else:
			super(Page, self)._on_hotkey_pressed(hotkey)

	def _init_slots_after_build(self):
		super(Page, self)._init_slots_after_build()
		self.toolBar.submitButtonClicked.connect(self.submitToApproval)

	def submitToApproval(self):
		self._setStatus('rev')

	def _setStatus(self, status):
		if 0:
			# Merge overlapping functionality
			from qshot.entities.qclock.page import qclock_page
			qclock_page.Page._setStatus
			qclock_page.Page.setTaskWorkStatus2

			from qshot.entities.taskwork.page import taskwork_page
			taskwork_page.Page.approveSelected

			from qshot.entities.taskworkpivot.page import taskworkpivot_page
			taskworkpivot_page.Page._setStatus

		rows = self._pageEntities()

		reload(api_taskwork)
		#timerange = self._pageApp.context._dates # type: list[dt.date]
		rows = api_taskwork.convert_stupid_schema(
			rows, timerange=self._pageApp.context._dates
		)

		valid, message = api_taskwork.validate_hours_before_submit(
			rows, self._pageApp.context._dates
		)
		rows = [row for row in rows if row['hours']]

		if not valid:
			if not self.app18.window.showInfo(
				message='\n'.join(message),
				title="Not much to do here'"
			):
				return
		else:
			if not self.app18.window.showQuestion(
			    text=message + '\nAre you sure you want to bla bla bla and so on?',
			    title='Submitarooni!',
			    moveToCursor=False,
			    exec_=True
			):
				return

		api_taskwork.submit_to_db(self, rows, status)


	def setTaskWorkStatus2(self, rows=None, day=None, value=''):
		reload(api_taskwork)
		rows = api_taskwork.convert_stupid_schema(rows, day)
		api_taskwork.submit_to_db(self, rows, value)