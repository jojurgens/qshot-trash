import time
import qshot
from qshot.qt import QtGui
import qshot.entities.filestructure.page.filestructure_cell as fstruct_cell
if qshot.QGRID1:
	import qshot.qgrid.delegates as qgrid_delegates
	import qshot.qgrid.columns as qgrid_columns
else:
	import qshot.qgrid2.delegates as qgrid_delegates
	import qshot.qgrid2.columns as qgrid_columns
from qshot.loggers import register_logger, get_logname
_LOGNAME = get_logname(__file__)


IS_DEV = False
class ColumnConfig(qgrid_columns.ColumnConfig):
	__debug = register_logger(_LOGNAME + '.ColumnConfig').debug

	def __init__(self, gridConfig=None, **swallow):
		self.__debug('')
		self.gridConfig = gridConfig
		self._columnConfigSource = self.getConfig()
		colWidths = self.getColumnWidths()
		self.args = self.getArgs(colWidths)
		self.setupColumns(self._columnConfigSource)


	def getConfig(self, *x, **xx):
		columnConfig = [
			('hack',          '.',        'str',   False,  {'width':15, 'hidden':True,
		                                                    'private':True}),
			('code',          'Path',     'str',   False,  {'cellClass':         fstruct_cell.ProjectFilesIconCell,
		                                                    'cellDelegateClass': fstruct_cell.ProjectFileIconDelegate}),
			('id',            '',         'id',    False,  {'width':15, 'hidden':True, 'private':True}), # stupid qgrid needs it
			('step',          '',         'str',   False,  {'cellClass':         fstruct_cell.ProjectFilesIconCell,
		                                                    'cellDelegateClass': fstruct_cell.ProjectFileIconDelegate}),
			('is_master',     'Master',   'str',   False,  {'hidden':True, 'private':True}),
			('is_public',     'Public',   'str',   False,  {'hidden':True, 'private':True}),
			('is_file',       'File',     'str',   False,  {'hidden':True, 'private':True}),
			('is_dir',        'Folder',   'str',   False,  {'hidden':True, 'private':True}),
		    ('type',          '',         'str',   False,  {'hidden':True}),
		    ('category',      '',         'str',   False,  {'hidden':True}),
##		                                                    'cellClass': fstruct_cell.ProjectFilesIconCell,
##		                                                    'cellDelegateClass': fstruct_cell.ProjectFileIconDelegate}),
			('exists',        '',         'bool',  False,  {'hidden':True}),
			('date',          '',         'str',   False,  {}),
			('file_type',     '',         'str',   False,  {'hidden':True})
		]
		return columnConfig

	def getColumnWidths(self):
		_colWidths = {' ': 30,
		             'category': 58,
		             'code': 410,
		             'date': 111,
		             'exists': 39,
		             'file_type': 54,
		             'hack': 0,
		             'id': 10,
		             'is_dir': 10,
		             'is_file': 10,
		             'is_master': 10,
		             'is_public': 10,
		             'step': 62,
		             'type': 50}
		return _colWidths

	def getArgs(self, colWidths):
		args = {'defaultColumnWidths': colWidths,
		        'gridConfig': {},
		        'no_grouping': ['code']}
		return args

	def setupColumns(self, columnConfig):
		self.columns = []
		columnconfig = []
		columnWidths = self.args.get('defaultColumnWidths',{})
		for entry in columnConfig:
			if isinstance(entry, (list,tuple)):
				code, name, datatype, editable, config = entry
				config = config or {}

				col = {
					'code':     code,
					'name':     code,
				    'cellDelegateClass': config.get('cellDelegateClass',
				                                    fstruct_cell.ProjectFileDelegate),
				    #'cellClass': fstruct_cell.ProjectFilesIconCell,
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
				if not isinstance(entry, qgrid_columns.Column):
					raise TypeError(str(entry))
				if entry.code in columnWidths:
					entry.width = columnWidths[entry.code]
				self.columns.append(entry)

		self._columns_config = columnConfig
		self.do_that_thing()
		#self.columns_by_name = dict([(c['name'], c) for c in self.columns])


	def get_nicename(self, name): # not touched
		return ' '.join([x.capitalize() for x in name.split('_')])