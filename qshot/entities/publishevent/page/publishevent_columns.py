from qshot.loggers import register_logger, get_logname
import qshot.entities.filestructure.page.filestructure_cell as fcell
import qshot.entities.filestructure.page.filestructure_columns as fcolumns


class ColumnConfig(fcolumns.ColumnConfig):
	__debug = register_logger(get_logname(__file__) + '.ColumnConfig').debug

	def getConfig(self, **x):
		columnConfig = [
			('hack',          '.',        'str',   False,  {'width':15, 'hidden':True, 'private':True}),
			('id',            '',         'id',    False,  {'width':15, 'hidden':True, 'private':True}), # stupid qgrid needs it
			('code',          'Name',     'str',   False,  {'width':250,
		                                                    'cellClass': fcell.ProjectFilesIconCell,
		                                                    'cellDelegateClass': fcell.ProjectFileIconDelegate}),
			('link_type',     '',         'str',   False,  {'hidden':False}),
			('link_code',     'Link',     'str',   False,  {'hidden':False}),
			('step',          '',         'str',   False,  {'hidden':False, 'private':True}),
		    ('tagstr',        '',         'str',   False,  {'hidden':False})
		]
		return columnConfig

	def getColumnWidths(self):
		return {' ': 30}
