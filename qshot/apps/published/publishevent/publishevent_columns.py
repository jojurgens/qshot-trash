import time
import qshot
from qshot.qt import QtGui,QtCore,Qt
from qshot.loggers import register_logger, get_logname
import qshot.icons2 as qicons
import qshot.entities.qgrid_entities as qgrid_entities
import qshot.entities.filestructure.page.filestructure_cell as fcell
import qshot.entities.filestructure.page.filestructure_columns as fcolumns
import qshot.gui.datatypes.thumbnail
if qshot.QGRID1:
	import qshot.qgrid.data as qgrid_data


class IconCell(qgrid_data.Cell):

	def __init__(self, *args, **kwargs):
		self.PIXMAP = {}
		super(IconCell, self).__init__(*args, **kwargs)

	def setCellData(self):
		tm = time.time()

		code = self._columnConfig.code
		data = self._rowSourceData
		savetype = ''
		img = None
		if data['publish']:
			img = qicons.qshot.qpublish16
		else:
			img = qicons.actions.save_grey

		if img:
			if img not in self.PIXMAP:
				self.PIXMAP[img] = QtGui.QPixmap(img)
			self.pixmap = self.PIXMAP[img] # do it like other delegates, should be a method

		self.value =  data['code'] #dict((k,data[k]) for k in ('public', 'publish', 'release'))
		if 'svn' in data['message']:
			splat = data['message'].split(': ')
			num = '%04d' % int(splat[0].strip().split(' ')[1])
			data['message'] = splat[-1]
		else:
			num = '%04d' % data['code']

		if data['publish']:
			if data['public']:
				self.value_display = '%s - Public' % num
			else:
				self.value_display = '%s - Release' % num
		else:
			self.value_display = '%s - Snapshot' % num

		self._time = time.time()-tm
		return self.value_display
class ColumnConfig(fcolumns.ColumnConfig):
	__debug = register_logger(get_logname(__file__) + '.ColumnConfig').debug

	def getConfig(self, **x):
		columnConfig = [
			('hack',          '.',        'str',   False,  {'width':15, 'hidden':True, 'private':True}),
			('id',            '',         'id',    False,  {'width':15, 'hidden':True}), # stupid qgrid needs it}),
		    qshot.gui.datatypes.thumbnail.FilmStripColumn(width=40),
		    # `code` column shows  publish/snapshot state - not actual code column.
		    # Just a cheap hack in 0order to get default sort working
		    ('code',          'Type',     'str',   False,  {'hidden': False,
		                                                    'width':30,
		                                                    'cellClass': IconCell,
		                                                    'cellDelegateClass': qgrid_entities.IconTextDelegate}),
		    ('created_at',    'Date',     'str',   False,  {'hidden':False}),
		    ('created_by_str','Artist',   'str',   False,  {'hidden':False}),
##			('code',          '',         'str',   False,  {'hidden': True,
##		                                                    'width':250,
##		                                                    'cellClass': fcell.ProjectFilesIconCell,
##		                                                    'cellDelegateClass': fcell.ProjectFileIconDelegate}),
			('name',          'Revision',  'str',  False,  {'width':150,
		                                                    'hidden': True,
		                                                    'cellClass': fcell.ProjectFilesIconCell,
		                                                    'cellDelegateClass': fcell.ProjectFileIconDelegate}),
			('publish',       '',         'bool',  False,  {'hidden':True, 'width':30}),
			('snapshot',      '',         'bool',  False,  {'hidden':True, 'width':30}),
			('snapshot_file', '',         'str',  False,   {'hidden':True, 'width':100}),
			('message',       '',         'str',   False,  {'html': True, 'wordwrap': True, 'width':250}),
			('link_type',     '',         'str',   False,  {'hidden':True}),
			('link_code',     'Link',     'str',   False,  {'hidden':True}),
			('step',          '',         'str',   False,  {'hidden':True, 'private':True}),
		    ('tagstr',        '',         'str',   False,  {'hidden':True})
		]
		return columnConfig

	def getColumnWidths(self):
		return {' ': 30}
