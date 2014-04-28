from qshot.qgrid.columns import Column

import qshot.loggers as loggers
_LOGNAME = loggers.get_logname(__file__)


class ColumnConfig(object):
	__debug = loggers.register_logger(_LOGNAME + '.MediaColumns').debug
	def __init__(self, projectname='', **swallow):
		self.__debug('')
		_columns_config = [
			('hack',          '.',     'str',    False,   {'width':15, 'hidden':True, 'private':True}),
			('id',            '',      'id',     False,   {'hidden': True}),
			('code',          'Name',  'str',    False,   None),
			('type',          '',      'str',    False,   {'hidden': True}),
			('length',        '',      'str',    False,   None),
			('oldest',        '',      'str',    False,   None),
			('newest',        '',      'str',    False,   None),
			('missing_frameranges','Missing', 'str',    False,   None),
			('path_full', 'Path',        'str',    False,   None),
		]

		self.columns = []
		columnconfig = []
		for code, name, datatype, editable, config in _columns_config:
				col = {
					'code':     code,
					'name':     code,
					#'grouping': code not in  no_grouping,
				    #'width':    _columnWidths.get(code, 50),
					'nicename': name,# or self.get_nicename(code),
					'datatype': datatype,
					'editable': editable,
					#'hidden':   config.get('hidden', False),
					#'tooltip':  config.get('tooltip', tooltips.get(code, ''))
				}
				if config:
					col.update(config)

				#if code in columns_width:
				#	col['width'] = columns_width[code]

				self.columns.append(Column(**col))

		self.columns_by_name = dict([(c['name'], c) for c in self.columns])
		#self.set_colors()
		#self.set_tool_tip()