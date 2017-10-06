
from qshot.qgrid.columns import Column
import qshot.qgrid.columns as qgrid_columns
from qshot.loggers import register_logger
from qshot.gui.datatypes.thumbnail import ThumbnailColumn
import qshot.gui.tagEditor2 as tagEditor2

_LOGNAME = 'qshot.entities.user.page.user_columns'


IS_DEV = False
class ColumnConfig(qgrid_columns.ColumnConfig):#import qshot.qgrid.grid_delegate as delegate
	__debug = register_logger(_LOGNAME + '.ColumnConfig').debug
	def __init__(self, gridConfig=None, **swallow):
		self.__debug('')

		_columns_config = [
		    # code            name           type     editable  hidden   html   config
			('hack',          '.',           'str',   False,    {'width':15, 'hidden':True, 'private':True}),
			ThumbnailColumn(gridConfig=gridConfig),
			('id',            'Database id',  'id',   False,    {'hidden': not IS_DEV}),

			('name',          '',             'str',  True,     None),
		    ('code',          '',             'str',  True,     {'hidden': not IS_DEV, 'multiEdit':False}),
			('email',         '',            'str',   True,     {'multiEdit':False}),
			('phone',         '',             'str',  True,     {'multiEdit':False}),

		    tagEditor2.Column(),

			('submitted',     '',             'str',  True,     {'multiEdit':True}),
			('from_when',     '',             'str',  True,     {'multiEdit':True}),
			('current_positions',     '',     'str',  True,     {'multiEdit':True}),
			('url_cv',     '',     'str',  True,     {'multiEdit':True}),
			('url_showreel',     '',     'str',  True,     {'multiEdit':True}),
			('showreel_password',     '',     'str',  True,     {'multiEdit':True}),
			('application_text',     '',     'str',  True,     {'multiEdit':True}),
			('nationality',     '',     'str',  True,     {'multiEdit':True}),
			('additional_info',     '',     'str',  True,     {'multiEdit':True}),
			('strengths',     '',     'str',  True,     {'multiEdit':True}),
			('city',     '',     'str',  True,     {'multiEdit':True}),
		    ('how_find',     '',     'str',  True,     {'multiEdit':True}),
			('path_folder',     '',     'str',  True,     {'multiEdit':True}),
			('path_cv',     '',     'str',  True,     {'multiEdit':True}),
			('path_showreel',     '',     'str',  True,     {'multiEdit':True}),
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
				#if not isinstance(entry, qgrid_columns.ColumnConfig):
				#	raise TypeError(str(entry))
				if entry.code in columns_width:
					entry.width = columns_width[entry.code]
				self.columns.append(entry)

		self.columns_by_name = dict([(c['name'], c) for c in self.columns])
		self._add_auditing_columns()


	def get_nicename(self, name): # not touched
		return ' '.join([x.capitalize() for x in name.split('_')])