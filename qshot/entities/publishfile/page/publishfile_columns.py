from qshot.loggers import register_logger, get_logname
import qshot.entities.filestructure.page.filestructure_cell as fstruct_cell
import qshot.entities.filestructure.page.filestructure_columns as fstruct_columns


class ColumnConfig(fstruct_columns.ColumnConfig):

	def getConfig(self, **x):
		columnConfig = [
			('hack',           '.',      'str',   False,  {'width':15, 'hidden':True, 'private':True}),
			('id',             '',       'id',    False,  {'width':15, 'hidden':True, 'private':True}), # stupid qgrid needs it
			('name',           '',       'str',   False,  {}),
			('code',      'Path',   'str',   False,       {'width':250,
		                                                   'cellClass': fstruct_cell.ProjectFilesIconCell,
		                                                   'cellDelegateClass': fstruct_cell.ProjectFileIconDelegate}),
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