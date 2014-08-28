
from qshot.qgrid.columns import Column
from qshot.loggers import register_logger
from qshot.gui.datatypes.thumbnail import ThumbnailColumn

_LOGNAME = 'qshot.entities.user.page.user_columns'


IS_DEV = False
class ColumnConfig(object):#import qshot.qgrid.grid_delegate as delegate
	__debug = register_logger(_LOGNAME + '.ColumnConfig').debug
	def __init__(self, gridConfig=None, **swallow):
		self.__debug('')
		_columns_config = [
		    # code            name           type     editable  hidden   html   config
			('hack',          '.',           'str',   False,    {'width':15, 'hidden':True, 'private':True}),
			ThumbnailColumn(gridConfig=gridConfig),
			('id',            'Database id',  'id',   False,    {'hidden': not IS_DEV}),
			('sg',            'Shotgun id',   'int',  False,    {'hidden': not IS_DEV, 'private':not IS_DEV}),
			('timetracker_id','Harvest id',   'int',  False,    {'hidden': not IS_DEV, 'private':not IS_DEV}),

			('firstname',     'First Name',   'str',  True,     {'hidden': True}),
			('lastname',      'Last Name',    'str',  True,     {'hidden': True}),
			('name',          '',             'str',  True,     None),
		    ('code',          '',             'str',  True,     {'hidden': not IS_DEV}),
		    ('shortname',     'Short Name',   'str',  True,     {'hidden': not IS_DEV}),
			('login',         'Windows Login','str',  True,     None),
			('email',         '',            'str',   True,     None),
			('email_private', 'Email Private','str',  True,     None),
			('phone',         '',             'str',  True,     None),
			('shotgun_status','',             'str',  True,     {'hidden': not IS_DEV}),
			#('tag_str',       'Tags',         'str',  True,     {'wordwrap':True}),
			('active',        '',             'int',  True,    None),
		    ('long_gone',     '',             'int',  True,    {}),
		    ('location',      '',             'str',  True,    {}),
		    ('updated_at',    'Updated on',   'str',  True,    {'hidden':True}),

		    ('info',          '',             'str',  True,     {'wordwrap':True})
		]

		columns_width = {'active': 44,
		                 'code': 40,
		                 'email': 139,
		                 'email_private': 152,
		                 'firstname': 60,
		                 'hack': 0,
		                 'id': 20,
		                 'info': 101,
		                 'lastname': 40,
		                 'login': 50,
		                 'long_gone': 50,
		                 'name': 142,
		                 'phone': 70,
		                 'sg': 40,
		                 'shotgun_status': 40,
		                 'tag_str': 144,
		                 'thumbnail': 27,
		                 'timetracker_id': 40}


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
				if entry.code in columns_width:
					entry.width = columns_width[entry.code]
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
##			task_column = TaskSummaryColumn('task:'+step,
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