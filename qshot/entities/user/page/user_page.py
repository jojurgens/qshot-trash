import time
from qshot.qt import QtCore
import qshot.gui.pages.entity_page
import qshot.sql.helpers as sqh
##import qshot.gui.pages.version.version_columnconfig as columnconfig
##import qshot.gui.pages.version.version_toolbar as version_toolbar
import qshot.loggers as loggers
from qshot.qgrid.columns import Column

from qshot.loggers import register_logger
_LOGNAME = 'qshot.entities.project.page.project_page'
_debug = register_logger(_LOGNAME).debug


##IS_DEV = 'jj' in __file__
##IS_DEV = False
##class Columns(object):#import qshot.qgrid.grid_delegate as delegate
##	__debug = register_logger(_LOGNAME + '.Columns').debug
##	def __init__(self):
##		self.__debug('')
##		_columns_config = [
##		    # code            name           type        editable  hidden   html   config
##			('hack',          '.',           'str',      False,   {'width':15, 'hidden':True, 'private':True}),
##			('thumbnail',     'Thumbnail',   'image',    False,   None),
##			('id',            'Database id', 'id',       False,   {'hidden': not IS_DEV}),
##			('sg',            'Shotgun id',  'int',      False,   {'hidden': not IS_DEV}),
##			('timetracker_id','Harvest id',  'int',      False,   {'hidden': not IS_DEV}),
##
##			('firstname',     'First Name', 'str',   False,    None),
##			('lastname',      'Last Name',   'str',      False,    None),
##			('code',          '',           'str',      False,    None),
##
##			('active',        '',             'str',      False,    None),
##			('long_gone',     '',             'str',      False,    None),
##			('email',         '',             'str',      False,    None),
##			('email_private', '',             'str',      False,    None),
##			('phone',         '',             'str',      False,    None),
##			('info',          '',             'str',      False,    None),
##			('projects',      '',             'str',      False,   {'hidden': True, 'private': True}),
##		]
##		_columnWidths = {'info': 145, 'email_private': 165, 'code': 107, 'firstname': 75, 'long_gone': 66,
##		                 'lastname': 85, 'phone': 98, 'thumbnail': 27, 'email': 132, 'hack': 0, 'active': 50,
##		                 'timetracker_id': 43, 'sg': 27, 'id': 30, 'projects': 75}
##
##
##
##		self.columns = []
##		columnconfig = []
##		for code, name, datatype, editable, config in _columns_config:
##				col = {
##					'code':     code,
##					'name':     code,
##					'nicename': name or ' '.join([x.capitalize() for x in name.split('_')]),
##				    'width':    _columnWidths.get(code, 50),
##					'datatype': datatype,
##					'editable': editable
##				}
##				if config:
##					col.update(config)
##				self.columns.append(Column(**col))
##
##		self.columns_by_name = dict([(c['name'], c) for c in self.columns])



class Page(qshot.gui.pages.entity_page.EntityPage):
	page_type = 'User'
	_config_overrides = {
	    'config': {
	        'auto_load': True,
	        'has_sidebar': True,
	        'has_subtabs': False,
	    }
	}
	def __init__(self, *args,**kwargs):
		super(Page, self).__init__(*args,**kwargs)
##	_USER_IN_PROJECT_PAGE_HACK___auto_load = True
##	_USER_IN_PROJECT_PAGE_HACK___basic_layout = False

##	def _build_pagelayout(self):
##		from qshot.entities.user.page.user_page_layout import PageLayout
##		self.page_layout = PageLayout(self.widget, self._widget_name,
##		        _USER_IN_PROJECT_PAGE_HACK___basic_layout=self._USER_IN_PROJECT_PAGE_HACK___basic_layout)
##		if self._USER_IN_PROJECT_PAGE_HACK___basic_layout:
##			if hasattr(self.page_layout.gui, 'tabWidget'):
##				self.page_layout.gui.tabWidget.hide()
##			self.page_layout.gui.tabWidget_2.hide()


	def _init_slots_after_build(self):
		# todo: mega clean where filters from ToolBar, Left and Right panels are set up
		# yeah man, only do here?
		super(Page, self)._init_slots_after_build()
		self.toolBar.flt_search_text.textEditedDelayed.connect(
		    lambda x: self.load(_caller='toolBar.flt_search_text'))
		self.toolBar.flt_search_text.textEditedUndelayed.connect(
		    lambda x: self.load(_caller='toolBar.flt_search_text'))

		self.toolBar.flt_active_only.clicked[bool].connect(
		    lambda x: self.load(_caller='toolBar.flt_active_only'))

		self.toolBar.flt_long_gone.clicked[bool].connect(
		    lambda x: self.load(_caller='toolBar.flt_long_gone'))



	def get_filters(self):
		return {
		    'search_text': self.toolBar.flt_search_text.text(),
		    'active': self.toolBar.flt_active_only.isChecked(),
		    'long_gone': self.toolBar.flt_long_gone.isChecked()}

	def _on_selection_changed(self, rows):
		if self.sub_tabs:
			self.sub_tabs.load([r.sourcedata for r in rows]) # same as super

		#self.gui.details.set_values([r.sourcedata for r in rows])