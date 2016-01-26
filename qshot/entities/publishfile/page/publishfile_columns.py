import time
from qshot.qt import QtGui
from qshot.qgrid.columns import Column
from qshot.loggers import register_logger, get_logname
import qshot.qgrid.columns as qgrid_columns
import qshot.config_tasks as conftasks
import qshot.icons2 as qicons
import qshot.entities.projectfiles.page.projectfiles_columns as projectfiles_columns
_LOGNAME = get_logname(__file__)


class ColumnConfig(qgrid_columns.ColumnConfig):
	__debug = register_logger(_LOGNAME + '.ColumnConfig').debug
	def __init__(self, projectname=None, **swallow):
		self.__debug('')
		SM = projectname in ('hakkebakke','solan3')
		_columns_config = [
			('hack',          '.',        'str',   False,  {'width':15, 'hidden':True, 'private':True}),
			('id',            '',         'id',    False,  {'width':15, 'hidden':True, 'private':True}), # stupid qgrid needs it
			('name',          '',         'str',   False,  {}),
			('path_base',     'Path',     'str',   False,  {'width':250,
		                                                    'cellClass': projectfiles_columns.ProjectFilesIconCell,
		                                                    'cellDelegateClass': projectfiles_columns.ProjectFileIconDelegate}),
			('link_type',     '',         'str',   False,  {'hidden':True}),
			('link_code',     'Link',     'str',   False,  {'hidden':True}),
			('step',          '',         'str',   False,  {'hidden':True, 'private':True}),
		    ('tagstr',        '',         'str',   False,  {'hidden':True}),
		    ('file_created',        '',         'str',   False,  {'hidden':True}),
		    ('file_modified',        '',         'str',   False,  {'hidden':True}),
		    ('file_exists',        '',         'str',   False,  {'hidden':True}),
		    ('file_last_seen',        '',         'str',   False,  {'hidden':True}),
		    ('file_size_mb',        '',         'str',   False,  {'hidden':True}),
		    ('file_ext',        '',         'str',   False,  {'hidden':True}),
		    ('comments',        '',         'str',   False,  {'hidden':True})
		]

		colWidths = {' ': 30}

		self.args = {'defaultColumnWidths': colWidths,
		             'gridConfig': {},
		             'no_grouping': ['code']}

		self.columns = []
		columnconfig = []
		for entry in _columns_config:
			if isinstance(entry, (list,tuple)):
				code, name, datatype, editable, config = entry
				config = config or {}

				col = {
					'code':     code,
					'name':     code,
				    #'cellDelegateClass': config.get('cellDelegateClass', ProjectFileDelegate),
				    #'cellClass': ProjectFilesIconCell,
##				    'tooltip': cuts.HELP.get(code,''),
##				    #'toolTip': cuts.HELP.get('code',''),
##					#'grouping': code not in  no_grouping,

					'nicename': name or self.get_nicename(code),
					'datatype': datatype,
					'editable': editable,
					'hidden':   config.get('hidden', False),
					#'tooltip':  config.get('tooltip', tooltips.get(code, ''))
				}
				if config:
					col.update(config)
				#col['headerName'] = code

				#if code in self.defaultColumnWidths:
				#	col['width'] = self.defaultColumnWidths[code]

				self.columns.append(col)
			else:
				if not isinstance(entry, Column):
					raise TypeError(str(entry))
				if entry.code in columns_width:
					entry.width = columns_width[entry.code]
				self.columns.append(entry)

		self._columns_config = _columns_config
		self.do_that_thing()
		#self.columns_by_name = dict([(c['name'], c) for c in self.columns])


	def get_nicename(self, name): # not touched
		return ' '.join([x.capitalize() for x in name.split('_')])