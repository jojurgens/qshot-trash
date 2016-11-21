import qshot
from qshot.loggers import register_logger, get_logname
import qshot.gui.datatypes.thumbnail
import qshot.entities.filestructure.page.filestructure_cell as fstruct_cell
import qshot.entities.filestructure.page.filestructure_columns as fstruct_columns
from qshot.apps.published.projectfile import projectfile_scratch

if qshot.QGRID1:
	import qshot.qgrid.data as qgrid_data
	import qshot.qgrid.delegates as qgrid_delegates
else:
	import qshot.qgrid2.data as qgrid_data
	import qshot.qgrid2.delegates as qgrid_delegates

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
		return projectfile_scratch.summaryCell_setCelldata(self)



##class PublishFileThumbnailCell(qshot.gui.datatypes.thumbnail.FilmStripCell):
##	def get_tooltip(self):
##		import kuksuger
##		reload(kuksuger)
##		return kuksuger.pisspunk(self)
##
##class ToolTippableCellHack(qgrid_data.Cell):
##	def get_tooltip(self):
##		import kuksuger
##		reload(kuksuger)
##		return kuksuger.pisspunk(self)


def tooltip_setter(model, cell):
	data = cell._rowSourceData
	entry = """

<b>{path}</b>
<br>Created: {created_str}
<br>Modfied: {modified_str}
<br>Size: {size_mb} mb
"""
	text = ''
	if cell.colName==' ':
		if data['dev']['exists']:
			text = entry.format(**data['dev'])
		elif data['pub']['exists']:
			text = entry.format(**data['pub'])
	else:
		if data['dev']['exists']:
			text = '<h4>Dev:</h4>' + entry.format(**data['dev'])
		if data['pub']['exists']:
			text += '<h4>Pub:</h4>' + entry.format(**data['pub'])
	return text


_SETTERS = {'tooltip': tooltip_setter}

class ColumnConfig(fstruct_columns.ColumnConfig):

	def getConfig(self, **x):
		columnConfig = [
			(' ',           '.',      'str',   False,  {'width':15, 'hidden':True, 'private':True,
		                                                 'setters': _SETTERS}),
			('id',             '',       'id',    False,  {'width':15, 'hidden': not 'qshot-2dev' in __file__}),
		    qshot.gui.datatypes.thumbnail.FilmStripColumn(setters=_SETTERS,
		                                                  width=128),
			('summary',        '',       'str',   False,  {'width':350,
		                                                   'html': True,
		                                                   'wordwrap': True,
		                                                   'cellClass': PublishFileSummaryCell}),
			('full_path',       'Path',   'str',   False,  {'width':350,
		                                                   'html': True,
		                                                   'hidden': True,
		                                                   'wordwrap': True}),
			('code',            '',       'str',   False,  {'hidden': True,
		                                                    'private': not 'qshot-dev' in __file__}),

			('published',      '',       'bool',  False,  {'hidden': True}),
			('name',           '',       'str',   False,  {'hidden': True}),
			('version',        '',       'int',   False,  {'hidden': True}),
			('file_name',      '',       'str',   False,  {'hidden': True}),
			('category',       '',       'str',   False,  {'hidden': True}),
			('link_type',      '',       'str',   False,  {'hidden': True}),
			('link_code',      'Link',   'str',   False,  {'hidden': True}),
			('step',           '',       'str',   False,  {'hidden': True}),
		    ('tagstr',         '',       'str',   False,  {'hidden': True}),

		    ('asset_id',   '',        'str',   False,  {'hidden': True, 'columnGroup':'Asset'}),
		    ('asset_name',  '',        'str',   False,  {'hidden': True, 'columnGroup':'Asset'}),
		    ('asset_type',    '',        'str',  False,  {'hidden': True, 'columnGroup':'Asset'}),
		    ('asset_path_root', '',        'str',   False,  {'hidden': True, 'columnGroup':'Asset'}),
		    ('asset_path_ref',   '', 'str',   False,  {'hidden': True, 'columnGroup':'Asset'}),

		    ('file_created',   '',        'str',   False,  {'hidden': True, 'columnGroup':'File Data'}),
		    ('file_modified',  '',        'str',   False,  {'hidden': True, 'columnGroup':'File Data'}),
		    ('file_exists',    '',        'bool',  False,  {'hidden': True, 'columnGroup':'File Data'}),
		    ('file_last_seen', '',        'str',   False,  {'hidden': True, 'columnGroup':'File Data'}),
		    ('file_size_mb',   'File Size Mb', 'str',   False,  {'hidden': True, 'columnGroup':'File Data'}),
		    ('file_ext',       '',        'str',   False,  {'hidden': True, 'columnGroup':'File Data'}),

		    ('dev_created',   '',        'str',   False,  {'hidden': True, 'columnGroup':'Dev File'}),
		    ('dev_modified',  '',        'str',   False,  {'hidden': True, 'columnGroup':'Dev File'}),
		    ('dev_exists',    '',        'bool',  False,  {'hidden': True, 'columnGroup':'Dev File'}),
		    ('dev_last_seen', '',        'str',   False,  {'hidden': True, 'columnGroup':'Dev File'}),
		    ('dev_size_mb',   'Dev Size Mb', 'str',   False,  {'hidden': True, 'columnGroup':'Dev File'}),
		    ('dev_ext',       '',        'str',   False,  {'hidden': True, 'columnGroup':'Dev File'}),

		    ('pub_created',   '',        'str',   False,  {'hidden': True, 'columnGroup':'Pub File'}),
		    ('pub_modified',  '',        'str',   False,  {'hidden': True, 'columnGroup':'Pub File'}),
		    ('pub_exists',    '',        'bool',  False,  {'hidden': True, 'columnGroup':'Pub File'}),
		    ('pub_last_seen', '',        'str',   False,  {'hidden': True, 'columnGroup':'Pub File'}),
		    ('pub_size_mb',   'Pub Size Mb', 'str',   False,  {'hidden': True, 'columnGroup':'Pub File'}),
		    ('pub_ext',       '',        'str',   False,  {'hidden': True, 'columnGroup':'Pub File'}),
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