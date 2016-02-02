from qshot.loggers import register_logger, get_logname
import qshot.qgrid.data as qgrid_data
import qshot.qgrid.delegates as qgrid_delegates
from qshot.gui.datatypes.thumbnail import FilmStripColumn
import qshot.entities.filestructure.page.filestructure_cell as fstruct_cell
import qshot.entities.filestructure.page.filestructure_columns as fstruct_columns
import qshot.entities.publishfile.page.publishfile_scratch as publishfile_scratch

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

class PublishFileSummaryCell(qgrid_data.Cell):
	def setCellData(self):
		#reload(publishfile_scratch)
		return publishfile_scratch.summaryCell_setCelldata(self)


class ColumnConfig(fstruct_columns.ColumnConfig):

	def getConfig(self, **x):
		columnConfig = [
			('hack',           '.',      'str',   False,  {'width':15, 'hidden':True, 'private':True}),
		    FilmStripColumn(width=128),
			('summary',        '',       'str',   False,  {'width':350,
		                                                   'html': True,
		                                                   'wordwrap': False,
		                                                   'cellClass': PublishFileSummaryCell}),
			('code',           '',       'str',   False,  {'width':350,
		                                                   'html': True,
		                                                   'wordwrap': True}),

			('id',             '',       'id',    False,  {'width':15, 'hidden':True, 'private':True}), # stupid qgrid needs it
			('published',      '',       'bool',  False,  {}),
			('name',           '',       'str',   False,  {}),
##			('code',           'Path',   'str',   False,  {'width':250,
##		                                                   'cellClass': fstruct_cell.ProjectFilesIconCell,
##		                                                   'cellDelegateClass': PublishFileDelegate}),
			('version',        '',       'int',   False,  {}),
			('file_name',      '',       'str',   False,  {}),
			('category',       '',       'str',   False,  {}),
			('link_type',      '',       'str',   False,  {'hidden':True}),
			('link_code',      'Link',   'str',   False,  {'hidden':True}),
			('version',        '',       'int',   False,  {'hidden':True}),
			('step',           '',       'str',   False,  {'hidden':False}),
		    ('tagstr',         '',       'str',   False,  {'hidden':True}),
			('file_ext',       '',       'str',   False,  {'hidden': True}),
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