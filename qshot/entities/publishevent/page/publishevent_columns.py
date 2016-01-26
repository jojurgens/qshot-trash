from qshot.loggers import register_logger, get_logname
import qshot.entities.projectfiles.page.projectfiles_columns as projectfiles_columns
import qshot.entities.projectfiles.page.projectfiles_cell as projectfiles_cell


class ColumnConfig(projectfiles_columns.ColumnConfig):
	__debug = register_logger(get_logname(__file__) + '.ColumnConfig').debug

	def getConfig(self, **x):
		columnConfig = [
			('hack',          '.',        'str',   False,  {'width':15, 'hidden':True, 'private':True}),
			('id',            '',         'id',    False,  {'width':15, 'hidden':True, 'private':True}), # stupid qgrid needs it
			('name',          '',         'str',   False,  {}),
			('path_base',     'Path',     'str',   False,  {'width':250,
		                                                    'cellClass': projectfiles_cell.ProjectFilesIconCell,
		                                                    'cellDelegateClass': projectfiles_cell.ProjectFileIconDelegate}),
			('link_type',     '',         'str',   False,  {'hidden':True}),
			('link_code',     'Link',     'str',   False,  {'hidden':True}),
			('step',          '',         'str',   False,  {'hidden':True, 'private':True}),
		    ('tagstr',        '',         'str',   False,  {'hidden':True})
		]
		return columnConfig
	
	def getColumnWidths(self):
		return {' ': 30}
