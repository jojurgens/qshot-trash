import qshot.qt.icons as qicons
from qshot.qgrid.columns import Column
from qshot.gui.datatypes.thumbnail import FilmStripColumn
from qshot.entities.version.column import VersionErrorsColumn, EntityCell, VersionMasterDelegate

import qshot.loggers
_LOGNAME = qshot.loggers.get_logname(__file__)
#LOGGING = qshot.loggers.annoying_logging['Version.column']

class ColumnConfig(object):#import qshot.qgrid.grid_delegate as delegate
	__debug = qshot.loggers.register_logger(_LOGNAME + '.ColumnConfig').debug
	def __init__(self, projectname='', **swallow):
		self.__debug('')
		_columns_config = [
		    # code            name           type        editable  hidden   html   config
			('hack',          '.',           'str',      False,   {'width':15, 'hidden':True, 'private':True}),

		    FilmStripColumn(width=320),
		    ('id',            'id',          'id',       False,   {'hidden': True}),


		    ('master',        '',            'bool',     False,    {
		        'cellDelegateClass':  VersionMasterDelegate,
		        'width': 22,
		        'valign': 'top',
		        'offsetLeft': 2,
		        'offsetTop': 5
		        }),
		    ('shotname',      'Shot',        'str',      False,    {'hidden': False, 'wordwrap': True, 'cellClass':EntityCell}),

			('step',          '',            'str',      1,    {'hidden': False, 'wordwrap': True}),
			('code',          'Code',        'str',      1,    {'hidden': True,  'wordwrap': True}),
			('name',          'Name',        'str',      1,    {'wordwrap': True}),
			('status',        'Status',      'str',      False,    {'hidden': True}),
		    #VersionMasterDelegate('master', 'Master')

			('summary_dates', 'Dates',       'str',      False,    {'html': True}),
			('summary_frames','Frames',      'str',      False,    {'html': True}),
			VersionErrorsColumn('errors',  'Render Errors', {'hidden': True}),

			('source_in',     'Source In',   'int',      False,    {'hidden': True}),
			('source_out',    'Source Out',  'int',      False,    {'hidden': True}),
			('length',        'Length',      'int',      False,    {'hidden': True}),

			('oldest',      'Oldest frame',   'str',     False,    {'hidden': True}),
			('newest',      'Newest frame',   'str',     False,    {'hidden': True}),
			('age_difference','Render Time Range', 'str',False,    {'hidden': True}),
			('days',        'render Days',    'int',     False,    {'hidden': True}),

			('size',          'Size',         'int',     False,    {'hidden': True}),
			('missing_frameranges', 'Missing','str',     False,    {'hidden': True}),
			('equal_length',  'Equal Length', 'str',     False,    {'hidden': True}),
			('overshoot',     'Overshoot',    'str',     False,    {'hidden': True}),

			('path_root',      '',            'str',     False,    {'wordwrap': True, 'hidden': True}),
			('path_base',      '',            'str',     False,    {'wordwrap': True, 'hidden': True}),
			('audio_offset',   '',            'int',     False,    {'wordwrap': True, 'hidden': True}),
			('audio',          '',            'str',     False,    {'wordwrap': True, 'hidden': True}),
			('comment',        '',            'str',     False,    {'wordwrap': True}),
		]
		columns_width = {'_thumbnail': 134,
		                 'age_difference': 54,
		                 'code': 83,
		                 'days': 50,
		                 'equal_length': 36,
		                 'errors': 230,
		                 'hack': 0,
		                 'id': 0,
		                 'length': 45,
		                 'master': 22,
		                 'missing_frameranges': 28,
		                 'name': 100,
		                 'newest': 83,
		                 'oldest': 78,
		                 'overshoot': 34,
		                 'shotname': 82,
		                 'size': 62,
		                 'source_in': 0,
		                 'source_out': 0,
		                 'status': 43,
		                 'step': 43,
		                 'audio': 143,
		                 'audio_offset': 43,
		                 'summary_dates': 114,
		                 'summary_frames': 113}

		self.columns = []
		columnconfig = []
		for entry in _columns_config:
			if isinstance(entry, (list,tuple)):
				code, name, datatype, editable, config = entry
				config = config or {}

				col = {
					'code':     code,
					'code':     code,
					#'grouping': code not in  no_grouping,
					'nicename': name or self.get_nicename(code),
					'datatype': datatype,
					'editable': editable,
				    'width':    columns_width.get(code, 50),
					'hidden':   config.get('hidden', False),
					#'tooltip':  config.get('tooltip', tooltips.get(code, ''))
				}
				if config:
					col.update(config)

				self.columns.append(col)
			else:
				if not isinstance(entry, Column):
					raise TypeError(str(entry))
				self.columns.append(entry)

		self.columns_by_name = dict([(c['code'], c) for c in self.columns])
	def get_nicename(self, name): # not touched
		return ' '.join([x.capitalize() for x in name.split('_')])