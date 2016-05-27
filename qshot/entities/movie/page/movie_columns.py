import time
import qshot
import qshot.entities.qgrid_entities as qgrid_entities
import qshot.lib.timedate as timedate
from qshot.gui.datatypes.thumbnail import FilmStripColumn
if qshot.QGRID1:
	import qshot.qgrid.columns as qgrid_columns
	import qshot.qgrid.data as qgrid_data
else:
	import qshot.qgrid2.columns as qgrid_columns
	import qshot.qgrid2.data as qgrid_data

class FileSizeCell(qgrid_data.Cell):

	def setCellData(self):
		tm = time.time()
		data = self._rowSourceData
		self.value_sort = data['size_bytes']
		if self.value:
			self.value_display = self.value+' '
		else:
			self.value_display = ''

		self._cellTime = time.time()-tm


class DateCell(qgrid_data.Cell): # based on TaskDateCell

	def setCellData(self):
		tm = time.time()
		self.value = self._rowSourceData['file_date']
		self.value_sort = str(self.value)
		if self.value:
			self.value_display = self.value.strftime('%Y-%m-%d %H.%M.%S')
			self.value_grouping = self.value_display.split(' ')[0]
		else:
			self.value_display = ''
			self.value_grouping = 'No date'

		self._cellTime = time.time()-tm


class DateFriendlyCell(qgrid_data.Cell): # based on TaskDateCell

	def setCellData(self):
		tm = time.time()
		self.value = self._rowSourceData['file_date']
		if self.value:
			self.value_sort = str(self.value)
		else:
			self.value_sort = 'zzzzzz'

		if self.value:
			pretty_day = timedate.pretty_day(self.value)
			datestr = self.value.strftime('%Y-%m-%d %H.%M.%S')
			self.value_display = pretty_day + '\n' + datestr

			self.value_grouping = '%s (%s)' % (self.value.strftime('%B %m, %Y'),
				                               pretty_day)
		else:
			self.value_display = ''
			self.value_grouping = 'No date'

		self._cellTime = time.time()-tm


#('%B %m, %Y - %H.%M.%S')

class ColumnConfig(qgrid_columns.ColumnConfig):

	def __init__(self, projectname='', gridConfig=None, **swallow):
		self.projectname = projectname

		self._columns_config = [
			('hack',          '.',         'str',      False,   {'width':15, 'hidden':True, 'private':True}),
			FilmStripColumn(gridConfig=gridConfig, draggable=True, width=128),
			('id',            'id',        'id',       False,   {'hidden': True}),
		    qgrid_entities.StatusColumn(gridConfig=gridConfig,
		                                progressBar=False),
		    ('step',           '',          'str',     False,   {}),

			('code',          'Name',      'str',      False,   {'wordwrap': True,
		                                                         'draggable': False}),

			('projectname',    'Project',   'str',     False,   {'hidden': True}),
		    ('seqname',        'Sequence',  'str',     False,   {}),
		    ('shotname',       'Shot',      'str',     False,   {}),
		    ('link_type',      '',          'str',     False,   {}),
		    ('width',          '',           'int',    False,   {'hidden': True}),
		    ('height',         '',           'int',    False,   {'hidden': True}),
		    ('ratio',          'Aspect Ratio','str',    False,   {'hidden': True}),
		    ('khz',            'Audio Sampling','str',    False,   {'hidden': True, 'align': 'right'}),
		    ('size_pretty',    'Size',      'str',     False,   {'cellClass': FileSizeCell,'align':'right'}),
		    ('size_bytes',     'Size Bytes','int',     False,   {'hidden': True}),
		    ('date_friendly',  'File Date',      'str',     False,   {'cellClass': DateFriendlyCell}),
		    ('date_exact',     'Exact File Date','str',     False,   {'hidden': True, 'cellClass': DateCell}),
		    ('age',            '',           '',       False,   {'hidden': True, 'private': 'qshot-dev' not in __file__}),

		    ('created_by_str', 'Registered by',   'str',      False, {'hidden': True,  'auditing':True}),
			('created_at',     'Registered Date', 'date',     False, {'hidden': False, 'auditing':True, 'cellClass': DateFriendlyCell}),
			('updated_by_str', 'Data Updated by', 'str',      False, {'hidden': True,  'auditing':True}),
			('updated_at',     'Data Updated on', 'date',     False, {'hidden': False, 'auditing':True, 'cellClass': DateFriendlyCell}),

			#('file_exists',        '',          'bool',     False,   {'hidden': False}),
		    ('path_root',      'Root Folder',   'str',      False, {'hidden': True}),
		    ('path_base',      'Path',          'str',      False, {})
		]


		self.args = {
		    'gridConfig': gridConfig or {},
		    'no_grouping': [],
		    'defaultColumnWidths': {'code': 185,
		                            'created_at': 115,
		                            'created_by_str': 50,
		                            'date_exact': 113,
		                            'date_friendly': 104,
		                            'hack': 0,
		                            'id': 35,
		                            'link_type': 50,
		                            'path_base': 43,
		                            'path_root': 69,
		                            'projectname': 0,
		                            'seqname': 50,
		                            'shotname': 85,
		                            'size_bytes': 62,
		                            'size_pretty': 63,
		                            'step': 50,
		                            'updated_at': 113,
		                            'updated_by_str': 50},
		    'columns_hide': {},
		    'tooltips': {}
		}
		self.do_that_thing()