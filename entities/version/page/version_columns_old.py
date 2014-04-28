from qshot.qgrid.columns import Column
from qshot.gui.datatypes.thumbnail import ThumbnailColumn
from qshot.entities.version.column import VersionErrorsColumn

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
			ThumbnailColumn(),
			('id',            'id',          'id',       False,   {'hidden': True}),

			('shotname',      'Shot',        'str',      False,    {'hidden': True, 'wordwrap': True}),
			('name',          'Name',        'str',      False,    {'wordwrap': True}),
			('code',          'Code',        'str',      False,    {'hidden': True, 'wordwrap': True}),
			('status',        'Status',      'str',      False,    {'hidden': True}),

			('summary_dates', 'Dates',       'str',      False,    {'hidden': True, 'html': True}),
			('summary_frames','Frames',      'str',      False,    {'hidden': True, 'html': True}),
		    VersionErrorsColumn('errors',  'Render Errors', {'hidden': True}),

			('source_in',     'Source In',   'int',      False,    {'hidden': True}),
			('source_out',    'Source Out',  'int',      False,    {'hidden': True}),
			('length',        'Length',      'int',      False,    {'hidden': False}),

			('oldest',      'Oldest frame',   'str',     False,    {'hidden': True}),
			('newest',      'Newest frame',   'str',     False,    {'hidden': True}),
			('age_difference','Render Time Range', 'int',False,    {'hidden': True}),
			('days',        'render Days',    'int',     False,    {'hidden': True}),

			('size',          'Size',         'str',     False,    {'hidden': False}),
			('missing_frameranges', 'Missing','bool',     False,    {}),
			('equal_length',  'Equal Length', 'bool',     False,    {}),
			('overshoot',     'Overshoot',    'bool',     False,    {})
		]
		columns_width = {'summary_dates': 130, 'name': 90, 'thumbnail': 105,
		                 'summary_frames': 130, 'errors': 200,
		                 'status': 43, 'newest': 57,
		                 'days': 50, 'shotname': 82, 'overshoot': 34,
		                 'length': 45, 'equal_length': 36,  'oldest': 68,
		                 'missing_frameranges': 67, 'source_in': 0, 'age_difference': 54, 'hack': 0,
		                  'source_out': 0, 'id': 0, 'size': 62}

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

		self.columns_by_name = dict([(c['code'], c) for c in self.columns])