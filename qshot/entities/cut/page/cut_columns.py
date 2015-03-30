import time
import qshot.qgrid.columns
import qshot.qgrid.data
import qshot.lib.timedate as timedate
from qshot.gui.datatypes.thumbnail import FilmStripColumn
import qshot.entities.qgrid as qgrid
from qshot.qt.color import Color2
import qshot.entities.version.column as version_cell
import qshot.qgrid.delegates


class FileSizeCell(qshot.qgrid.data.Cell):
	def set_data(self):
		data = self._rowSourceData
		#self.value = data and data or ''
		self.value_sort = data['size_bytes']
		self.value_display = self.value+' '
		return self.value_display
	setGridDatax = set_data

class DateCell(qshot.qgrid.data.Cell): # based on TaskDateCell
	_lazy = True

	def set_data(self):
		tm = time.time()
		self.value = self._rowSourceData['file_date']
		self.value_sort = str(self.value)
		if self.value:
			self.value_display = self.value.strftime('%Y-%m-%d %H.%M.%S')
			self.value_grouping = self.value_display.split(' ')[0]
		else:
			self.value_display = ''
			self.value_grouping = 'No date'


		self._time = time.time()-tm
		return self.value_display
	setGridDatax = set_data


class DateFriendlyCell(qshot.qgrid.data.Cell): # based on TaskDateCell
	_lazy = True

	def set_data(self):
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

		self._time = time.time()-tm
		return self.value_display
	setGridDatax = set_data

#('%B %m, %Y - %H.%M.%S')

class ColumnConfig(qshot.qgrid.columns.ColumnConfig):

	def __init__(self, projectname='', gridConfig=None, **swallow):
		self.projectname = projectname
		green = Color2((76, 108, 83))
		blue  = Color2((54, 78, 112))
		yellowText = Color2((255,255,149))
		greenText = Color2((255,255,149))
		shotnameText = Color2((173,216,230))
		stepText = Color2((51,204,102))
		versionText = Color2((204,255,102))
		clr = 'yet_another_color_config'
		self._columns_config = [
		    		FilmStripColumn(gridConfig=gridConfig, draggable=True, width=128),

		            ('id',              '\nid',               'int', False, {}),
		            ('code',          'Code',             'str',    True,     {
		                'html': True,
		                'cellClass':version_cell.VersionCodeCell,
		                'cellDelegateClass':qshot.qgrid.delegates.HtmlDelegate,
		                }),

		            #('clip_name',       '\nClip Name',        'str', True,  {'textColor': yellowText}),
		            #('uses',            'Clip\nUsed ',        'bool', False, {}),
		            ('seqname',         '\nSeq',              'str', False, {'hidden':True}),
		            ('shotname',        '\nShot',             'str', True,  {'hidden':True, 'textColor': shotnameText}),
		            ('step',            '\nStep',             'str', False, {'hidden':True, 'textColor': stepText}),
		            ('version',         '\nVersion',          'str', False, {'hidden':True, 'textColor': versionText}),
		            ('status',          '\nStatus',           'str', False, {}),

		            ('edit_in_tc',      'Reel In\nTimeCode',  'str', True,  {'html': True, 'columnGroup': 'Reel Cut Data'}),
		            ('edit_out_tc',     'Reel Out\nTimeCode', 'str', True,  {'html': True, 'columnGroup': 'Reel Cut Data'}),
		            ('edit_in',         'Reel\nIn',           'int', True,  {'columnGroup': 'Reel Cut Data', clr: green}),
		            ('edit_out',        'Reel\nOut',          'int', True,  {'columnGroup': 'Reel Cut Data', clr: green}),
		            ('edit_source_in',  'Cut\nIn',            'int', False, {'columnGroup': 'Reel Cut Data', clr: blue}),
		            ('edit_source_out', 'Cut\nOut',           'int', False, {'columnGroup': 'Reel Cut Data', clr: blue}),
		            ('length_edit',     'Edit\nLength',       'int', False, {'columnGroup': 'Reel Cut Data', clr: blue}),

		            ('footage_head',    'Qshot\nIn',          'int', False, {'columnGroup': 'Qshot Cut Data'}),
		            ('footage_tail',    'Qshot\nOut',         'int', False, {'columnGroup': 'Qshot Cut Data'}),
		            ('length_shot',     'Qshot\nLength',      'int', False, {'columnGroup': 'Qshot Cut Data'}),
		            ('version_in',      'Render\nIn',         'int', False, {'columnGroup': 'Qshot Cut Data'}),
		            ('version_out',     'Render\nOut',        'int', False, {'columnGroup': 'Qshot Cut Data'}),
		            ('length_version',  'Render\nLength',     'int', False, {'columnGroup': 'Qshot Cut Data'}),
		            ('snip_head',       'Snip\nHead',         'int', False, {'columnGroup': 'Qshot Cut Data'}),
		            ('snip_tail',       'Snip\nTail',         'int', False, {'columnGroup': 'Qshot Cut Data'}),
		            ('comments',  'Editorial\nComments',      'str', False, {'hidden':True}),
		            ('errors',    'Footage\nErrors',          'str', False, {}),
		            ('size',            '\nSize',             'str', False, {'align':'right'}),
		            ('rendered',        '\nRendered',         'str', False, {'align':'right'}),
		            ('media',           '\nMedia',            'str', True,  {})]


		self.args = {
		    'gridConfig': gridConfig or {},
		    'no_grouping': [],
		    'defaultColumnWidths': {'clip_name': 153,
		                            'uses': 33,
		                            'comments': 100,
		                            'edit_in': 47,
		                            'edit_out': 47,
		                            'edit_in_tc': 70,
		                            'edit_out_tc': 70,
		                            'edit_source_in': 30,
		                            'edit_source_out': 32,
		                            'footage_head': 40,
		                            'footage_tail': 40,
		                            'status': 50,
		                            'id': 30,
		                            'length_edit': 47,
		                            'length_shot': 45,
		                            'length_version': 47,
		                            'media': 524,
		                            'seqname': 50,
		                            'shotname': 81,
		                            'snip_head': 37,
		                            'snip_tail': 36,
		                            'version_in': 49,
		                            'task:comp': 50,
		                            'task:render': 30,
		                            'version_out': 45},
		    'columns_hide': {},
		    'tooltips': {}
		}
		self.do_that_thing()
		named = self.columns_by_name

		for k in 'edit_in_tc edit_out_tc edit_in edit_out'.split(' '):
			named[k]['tooltip'] = 'Reel edit position (from Premiere)'

		for k in 'edit_source_in edit_source_out edit_in edit_out'.split(' '):
			named[k]['tooltip'] = 'Individual cut in/out (in Premiere), relative to each Quicktime\'s start frame'


		for k in 'footage_head footage_tail length_shot'.split(' '):
			named[k]['tooltip'] = 'qShot frame numbers'

		for k in 'version_in version_out length_version'.split(' '):
			named[k]['tooltip'] = 'Rendered image sequence frame numbers'

		for k in 'snip_head snip_tail'.split(' '):
			named[k]['tooltip'] = 'Editorial changes (when rendeed footage is longer than cut. Double check these in Hiero'


		# edit_in_tc edit_out_tc
		for cn in 'edit_in edit_out edit_source_in edit_source_out length_edit'.split(' '):
			if cn in named:
				named[cn]['backgroundColor'] =  Color2((36,50,38))#((36,42,51))

		for cn in 'footage_head footage_tail length_shot'.split(' '):
			if cn in named:
				named[cn]['backgroundColor'] =  Color2((50,36,48))

		for cn in 'version_in version_out length_version'.split(' '):
			if cn in named:
				named[cn]['backgroundColor'] =  Color2((36,42,51))