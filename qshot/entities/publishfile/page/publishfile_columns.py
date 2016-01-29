from qshot.loggers import register_logger, get_logname
import qshot.entities.projectfiles.page.projectfiles_columns as projectfiles_columns
import qshot.entities.projectfiles.page.projectfiles_cell as projectfiles_cell
import qshot.entities.projectfiles.page.projectfiles_cell as prfile_cell
_LOGNAME = get_logname(__file__)


class ColumnConfig(projectfiles_columns.ColumnConfig):
	__debug = register_logger(get_logname(__file__) + '.ColumnConfig').debug

	def getConfig(self, **x):
		columnConfig = [
			('hack',           '.',      'str',   False,  {'width':15, 'hidden':True, 'private':True}),
			('id',             '',       'id',    False,  {'width':15, 'hidden':True, 'private':True}), # stupid qgrid needs it
			('name',           '',       'str',   False,  {}),
			('code',      'Path',   'str',   False,       {'width':250,
		                                                   'cellClass': prfile_cell.ProjectFilesIconCell,
		                                                   'cellDelegateClass': prfile_cell.ProjectFileIconDelegate}),
			('category',       '',       'str',   False,  {}),
			('link_type',      '',       'str',   False,  {'hidden':True}),
			('link_code',      'Link',   'str',   False,  {'hidden':True}),
			('step',           '',       'str',   False,  {'hidden':True, 'private':True}),
		    ('tagstr',         '',       'str',   False,  {'hidden':True}),
		    ('file_created',   '',       'str',   False,  {'hidden':False}),
		    ('file_modified',  '',       'str',   False,  {'hidden':False}),
		    ('file_exists',    '',       'str',   False,  {'hidden':True}),
		    ('file_last_seen', '',       'str',   False,  {'hidden':True}),
		    ('file_size_mb',   'Size Mb','str',   False,  {'hidden':False}),
		    ('file_ext',       '',       'str',   False,  {'hidden':True}),
		    ('comments',       '',       'str',   False,  {'hidden':True})
		]
		return columnConfig

	def getColumnWidths(self):
		return {' ': 30}