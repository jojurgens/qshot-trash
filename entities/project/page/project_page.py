import os
from qshot.qt import QtCore, QtGui
import qshot.gui.pages.entity_page
import qshot.sql.helpers as sqh
##import qshot.gui.pages.version.version_columnconfig as columnconfig
##import qshot.gui.pages.version.version_toolbar as version_toolbar
from qshot.gui.datatypes.thumbnail2 import ThumbnailColumn
from qshot.qgrid.columns import Column

from qshot.loggers import register_logger
_LOGNAME = 'qshot.entities.project.page.project_page'
_debug = register_logger(_LOGNAME).debug


def get_entities(filters=None):
	_debug('')
	import qshot.sql.model as m
	query = m.Project.query().order_by(m.Project.code)

	if filters:
		if filters['location']:
			l = filters['location'].lower()
			if l.startswith('n') or l.startswith('p') or l.startswith('q'):
				query = query.filter(m.Project.path_root.like(l+':%'))
			elif l:
				query = query.filter(m.Project.path_root.like('\\\\'+l+'%'))

#			if filters
##		if filters['status'] != 'All':
##			query = query.filter(m.Project.status==filters['status'])

		for k in ('status', 'technique', 'project_type', 'year'):
			if filters[k]:
				attr = getattr(m.Project, k)
				query = query.filter(attr==filters[k])

		if filters['search_text']:# and len(filters['search_text'])>2:
			clauses, text = [], filters['search_text'].replace('*', '%')
			for k in ('name', 'shortname', 'technique', 'project_type', 'agency',
				      'client', 'description', 'crew_director', 'crew_art_director',
				      'crew_production_manager'):
				clauses.append(getattr(m.Project, k).like('%{0}%'.format(text)))
			query = query.filter(m.or_(*clauses))

	#sqh.print_query(query)
	projects = query.all()

	pprojects = [p.extract() for p in projects]
	return pprojects

IS_DEV = 'jj' in __file__
IS_DEV = False
class Columns(object):#import qshot.qgrid.grid_delegate as delegate
	__debug = register_logger(_LOGNAME + '.Columns').debug
	def __init__(self):
		self.__debug('')
		_columns_config = [
		    # code            name           type        editable  hidden   html   config
			('hack',          '.',           'str',      False,   {'width':15, 'hidden':True, 'private':True}),
			ThumbnailColumn(),
			('id',            'Database id', 'id',       False,   {'hidden': not IS_DEV}),
			('sg',            'Shotgun id',  'int',      False,   {'hidden': not IS_DEV}),
			('project_id',    'Project id',  'int',      False,   {'hidden': not IS_DEV}),
			('timetracker_id','Harvest id',  'int',      False,   {'hidden': not IS_DEV}),

			('client',        'Client/Product', 'str',   False,    None),
			('name',          'Name',        'str',      False,    None),
			('code',          'Code',        'str',      False,    None),
			('agency',        '',            'str',      False,    None),
			('project_type',  '',            'str',      False,    None),
			('technique',     '',            'str',      False,    None),
			('status',        '',            'str',      False,    None),
			('year',          '',            'str',      False,    None),

			('archived',      '',            'bool',      False,  {'hidden': not IS_DEV, 'private':not IS_DEV}),
			('pitch',         '',            'bool',     False,   {'hidden': not IS_DEV, 'private':not IS_DEV}),

			('resolution',    '',            'str',      False,    {'hidden': not IS_DEV}),
			('fps',           '',            'str',      False,    {'hidden': not IS_DEV}),

			('path_root',     '',            'str',      False,    None),

			('crew_director',      '',            'str',      False,    None),
			('crew_production_manager','Prod Mngr','str',     False,    None),
			('crew_art_director',  '',            'str',      False,    None),
			('path_asset',    '',            'str',      False,    {'hidden': not IS_DEV}),
			('path_design',   '',            'str',      False,    {'hidden': not IS_DEV}),
			('path_footage',  '',            'str',      False,    {'hidden': not IS_DEV}),
			('path_movie',    '',            'str',      False,    {'hidden': not IS_DEV}),
			('path_online',   '',            'str',      False,    {'hidden': not IS_DEV}),

			('start_date',    '',          'str',  False,   {'hidden': not IS_DEV}),
			('due_date',      'Deadline',  'str',  False,   {'hidden': not IS_DEV})
		]
		columns_width = {'name': 180, 'code': 80, 'year': 56, 'production_manager': 74,
		                 'project_type': 76, 'pitch': 35, 'hack': 0, 'id': 20, 'archived': 39,
		                 'agency': 112, 'due': 82, 'start': 71, 'fps': 20, 'supe_vfx': 55,
		                 'project_id': 20, 'thumbnail': 27, 'status': 87, 'supe_anim': 66,
		                 'director': 65, 'rootdir': 334, 'supe_light': 65, 'art_director': 66,
		                 'client': 107, 'resolution': 40}

		self.columns = []
		columnconfig = []
		for entry in _columns_config:
			if isinstance(entry, (list,tuple)):
				code, name, datatype, editable, config = entry
				config = config or {}

				col = {
					'code':     code,
					'name':     code,
					#'grouping': code not in  no_grouping,
					'nicename': name or self.get_nicename(code),
					'datatype': datatype,
					'editable': editable,
					'hidden':   config.get('hidden', False),
					#'tooltip':  config.get('tooltip', tooltips.get(code, ''))
				}
				if config:
					col.update(config)

				if code in columns_width:
					col['width'] = columns_width[code]

				self.columns.append(col)
			else:
				if not isinstance(entry, Column):
					raise TypeError(str(entry))
				self.columns.append(entry)

		self.columns_by_name = dict([(c['name'], c) for c in self.columns])
		#self.set_colors()
		#self.set_tool_tip()
		1
	def get_nicename(self, name): # not touched
		return ' '.join([x.capitalize() for x in name.split('_')])

##		self.columns = []
##		columnconfig = []
##		#steps = config_tasks.get_steps('Shot', projectname)
##		i = [i for i,x in enumerate(_columns_config) \
##			 if isinstance(x, (list, tuple)) and x[0]=='scene'][0]
##		for y, step in enumerate(steps):
##			task_column = TaskColumn('task:'+step,
##			                         step.capitalize(),
##			                         editable = False,
##			                         width = 66,
##			                         step = step,
##			                         hidden = step in ('block','layout'),
##			                         headerIcon = config_tasks.get_step_icon(step).getQPixmap())
##			_columns_config.insert(i+y, task_column)
##
####		for code, name, datatype, editable, config in _columns_config:
####				col = {
####					'code':     code,
####					'name':     code,
####					'nicename': name or ' '.join([x.capitalize() for x in name.split('_')]),
####				    'width':    _columnWidths.get(code, 50),
####					'datatype': datatype,
####					'editable': editable
####				}
####				if config:
####					col.update(config)
####				self.columns.append(Column(**col))
##
##		self.columns_by_name = dict([(c['name'], c) for c in self.columns])


def widgetShowEvent(page, widget, event):
	#super(QtGui.QWidget, widget).showEvent(event)

	#def _after_show(self): # signal?
	#	super(Page, self)._after_show()
	page.load(caller='_after_show')
	#suppe = QtGui.QVBoxLayout(self)
	#suppe.addLayout
	page.gui = page.page_layout
	page.page_layout.gui.view_parent.setLayout(
        page.CONTROLLER.viewManager.mainLayout)

	page.page_layout.pagelayout_filters_changed.connect(
        lambda flt: page.load(caller='pagelayout_filters_changed',filters=flt))


class Page(qshot.gui.pages.entity_page.EntityPage):
	type = 'Project'
	_column_config = Columns()
	__debug = register_logger(_LOGNAME + '.Page').debug

	def build(self): # signal?
		super(Page, self).build()
		self.widget.showEvent = \
		    lambda event: widgetShowEvent(self, self.widget, event)

		self.page_layout.gui.button_play.clicked.connect(
		    lambda: self._cmd_do_thing('path_movie'))
		self.page_layout.gui.button_open.clicked.connect(
		    lambda: self._cmd_do_thing('path_root'))

##		import qshot.gui.misc as misc
##		restartButtn = misc.setup_restart_button(__file__)
##		self.gui.horizontalLayout_3.insertWidget(1, restartButtn)

	def _startfile(self, what):
		rows = self.view2().getSelected()
		if len(rows)>20:
			sdafad21sd = ('files','movies')[what=='movie']
			QtGui.QMessageBox.warning(self.page_layout.gui.tabWidget_2, u'Warning',
			    'Opening %i %s may not be such a great idea.' % (len(rows), sdafad21sd),
			    QtGui.QMessageBox.Ok)
			return

		for row in rows:
			path = row.sourcedata['path_root']
			if what=='path_movie':
				path = row.sourcedata['path_movie']
			if path:
				os.startfile(path)

		123
	def cmd_open_folder(self):
		self._cmd_do_thing('rootfolder')

	def cmd_play_movie(self):
		self._cmd_do_thing('movie')



	def initSlots(self):
		self.page_layout.pagelayout_filters_changed.connect(
		    lambda flt: self.load('pagelayout_filters_changed',filters=flt))

	def load(self, filters=None, caller='', **kwargs):
		self._before_load(maintain_selection=True)
		entity_list = get_entities(filters)
		self._on_data_loaded(entity_list) # todo: use signal for this?


	def _on_selection_changed(self, rows):
		if hasattr(self, 'sub_tabs'):
			self.sub_tabs.load([r.sourcedata for r in rows]) # same as super

		self.gui.details.set_values([r.sourcedata for r in rows])