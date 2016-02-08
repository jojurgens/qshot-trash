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
			('code',           'Path',   'str',   False,  {'width':350,
		                                                   'html': True,
		                                                   'hidden': True,
		                                                   'wordwrap': True}),

			('id',             '',       'id',    False,  {'width':15, 'hidden':True, 'private':True}), # stupid qgrid needs it
			('published',      '',       'bool',  False,  {'hidden': True}),
			('name',           '',       'str',   False,  {'hidden': True}),
			('version',        '',       'int',   False,  {'hidden': True}),
			('file_name',      '',       'str',   False,  {'hidden': True}),
			('category',       '',       'str',   False,  {'hidden': True}),
			('link_type',      '',       'str',   False,  {'hidden': True}),
			('link_code',      'Link',   'str',   False,  {'hidden': True}),
			('step',           '',       'str',   False,  {'hidden': True}),
		    ('tagstr',         '',       'str',   False,  {'hidden': True}),
		    ('file_created',   '',       'str',   False,  {'hidden': True}),
		    ('file_modified',  '',       'str',   False,  {'hidden': True}),
		    ('file_exists',    '',       'str',   False,  {'hidden': True}),
		    ('file_last_seen', '',       'str',   False,  {'hidden': True}),
		    ('file_size_mb',   'Size Mb','str',   False,  {'hidden': True}),
		    ('file_ext',       '',       'str',   False,  {'hidden': True}),
		    ('comments',       '',       'str',   False,  {'hidden': True})
		]
		return columnConfig

	def getColumnWidths(self):
		return {' ': 10,
		        'category': 62,
		        'code': 260,
		        'comments': 72,
		        'created_at': 93,
		        'created_by_str': 50,
		        'file_created': 50,
		        'file_exists': 60,
		        'file_ext': 45,
		        'file_last_seen': 83,
		        'file_modified': 50,
		        'file_name': 101,
		        'file_size_mb': 50,
		        'hack': 10,
		        'id': 30,
		        'link_code': 50,
		        'link_type': 61,
		        'name': 74,
		        'published': 50,
		        'step': 50,
		        'summary': 282,
		        'tagstr': 50,
		        'thumbnail': 128,
		        'updated_at': 91,
		        'updated_by_str': 50,
		        'version': 50}