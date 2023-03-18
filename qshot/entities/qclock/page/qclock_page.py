from qshot import constants as c
from qshot import loggers
import qshot.gui.menus
import qshot.gui.pages.entity_page as entity_page
import qshot.entities.qclock.form.qclock_form as form
import qshot.entities.qclock.page.qclock_menu as menu



from qshot.qt import QtGui
class DebigWidget(QtGui.QPlainTextEdit):
	def __init__(self, parent, *args, **kwargs):
		super(DebigWidget, self).__init__(parent)
		font = QtGui.QFont('courier')
		font.setPointSize(9)
		self.setFont(font)
		#app = qshot.get_app(self)
		#app._app_connect(self)

	def _formBuilt(self, *args, **kwargs):
		pass

	def loadPanel(self, parentPageData):
		data = parentPageData[0].copy()
		sql_query = data.pop('_QUERY')
		[data.pop(k, None) for k in ('_db_row', 'entity_type', 'icon', 'hello', )]
		days = {}#data.pop('days')
		if qshot._QCLOCK_VERSION==3:
			for d, daydata in data.pop('qr_days').items():
				dayentry = {}
				for k in ('activity', 'tw_date', 'tw_id', 'tw_hours', 'tw_comment'):
					if daydata.get(k):
						dayentry[k] = daydata[k]
				days[d] = dayentry
			data['DAYS'] = days
			data['qr_task']['entity_type'] = 'Task'
			data['qr_task'] = qshot._entity_hash(data['tw_task'])
			data['TASKGROUP'] = data.pop('qr_taskgroup')
			data['TASKWORK']  = data.pop('qr_taskwork')
		else:
			for d, daydata in data.pop('days').items():
				#dayentry = {k: daydata[k] for k in  ('date', 'id', 'hours', 'comment')}
				#	if daydata.get(k):
				#		dayentry[k] = daydata[k]
				#	dayentry['activity'] = {k: dayentry['activity'][k]
				#							for k in ('label', 'name', 'number')}
				days[d] = {k: daydata[k] for k in  ('date', 'id', 'hours', 'comment')}
			data['DAYS'] = days
			data.pop('qore_crap')
			data['fm_employee'] = {k: data['fm_employee'][k] for k in ('nickname', 'id')}
			data['fm_project']  = {k: data['fm_project'][k]  for k in ('name', 'id', 'code')}


		import pprint
		text = '%s\n%s\n%s' % (
			pprint.pformat(data).replace("u'", "'"),
			'*' * 50,
			sql_query
		)
		self.setWordWrapMode(QtGui.QTextOption.NoWrap)
		self.setPlainText(text)

import qshot.constants as c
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
	        'side_tabs': [(
				'Form', {
					'class': form.Form,
					'trf_pageType': qshot.constants.QCLOCK_DATA,
					'trf_hello': 'f3fqf',
					'code': 'version',
					'name': 'Details',
					'icon': 'qicons.actions.edit_document'
					}
				),(
				'Debug', {
					'class': DebigWidget,
					'trf_pageType': 'piss',
					'trf_hello': 'f3fqf',
					'code': 'version',
					'name': 'Debug',
					'icon': 'qicons.actions.edit_document'
					}
				)
			]
	    },
	    c.PAGE_CLASSES: {
	        c.QGRID_MENU: menu.ViewContextMenu
	    },
	}
	def __init__(self, *x, **xx):
		super(Page, self).__init__(*x, **xx)

	def _on_hotkey_pressed(self, hotkey):
		if hotkey in ('Escape','Esc','esc') and qshot._RUNNING_QCLOCK:
			self.pageGrid.hidePopups()
		else:
			super(Page, self)._on_hotkey_pressed(hotkey)




if __name__=='__main__':
	import qshot
	import qshot.application
	qshot.application.EntityWindow.launch(
		Page,
	    auto_load=True,
	)

