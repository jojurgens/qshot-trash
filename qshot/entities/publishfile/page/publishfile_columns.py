from qshot.loggers import register_logger, get_logname
import qshot.qgrid.delegates as qgrid_delegates
import qshot.entities.filestructure.page.filestructure_cell as fstruct_cell
import qshot.entities.filestructure.page.filestructure_columns as fstruct_columns

class PublishFileDelegate(qgrid_delegates.BaseDelegate):
	def getColors(self, painter, option, index, cell):
		fontColor, backgroundColor = \
		    super(PublishFileDelegate, self).getColors(painter, option, index, cell)
##		rowData = cell._rowSourceData
##		if rowData['entity_type'] == 'ProjectFile':
##			if not rowData['exists']:
##				fontColor = QtGui.QColor(133,133,133)
##			elif rowData['category'] == 'Public':
##				fontColor = QtGui.QColor('#75e194') # green
##			elif rowData['category'] == 'Master':
##				fontColor = QtGui.QColor('#7ab6f4') # blue

		return fontColor, backgroundColor

class ColumnConfig(fstruct_columns.ColumnConfig):

	def getConfig(self, **x):
		columnConfig = [
			('hack',           '.',      'str',   False,  {'width':15, 'hidden':True, 'private':True}),
			('id',             '',       'id',    False,  {'width':15, 'hidden':True, 'private':True}), # stupid qgrid needs it
			('published',      '',       'bool',   False,  {}),
			('name',           '',       'str',   False,  {}),
			('code',      'Path',   'str',   False,       {'width':250,
		                                                   'cellClass': fstruct_cell.ProjectFilesIconCell,
		                                                   'cellDelegateClass': PublishFileDelegate}),
			('category',       '',       'str',   False,  {}),
			('link_type',      '',       'str',   False,  {'hidden':True}),
			('link_code',      'Link',   'str',   False,  {'hidden':True}),
			('step',           '',       'str',   False,  {'hidden':False}),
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