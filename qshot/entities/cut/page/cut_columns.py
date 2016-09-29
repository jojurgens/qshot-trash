import time
import qshot
import qshot.lib.timedate as timedate
from qshot.gui.datatypes.thumbnail import FilmStripColumn
from qshot.qt.color import Color2
import qshot.entities.task.page.task_cell as task_cell
import qshot.entities.task.page.task_summary as task_summary
import qshot.entities.version.page.version_cell as version_cell
import qshot.entities.version.page.version_cell as version_cell2
import qshot.entities.prettydate as prdate
import qshot.entities.qgrid_entities as qgrid_entities
import qshot.qgrid.delegates
import qshot.config_tasks as config_tasks

if qshot.QGRID1:
	import qshot.qgrid.columns as qgrid_columns
	import qshot.qgrid.data as qgrid_data
	import qshot.qgrid.cell as qgrid_cell
	import qshot.qgrid.delegates as qgrid_delegates
else:
	import qshot.qgrid2.columns as qgrid_columns
	import qshot.qgrid2.data as qgrid_data
	import qshot.qgrid2.cell as qgrid_cell
	import qshot.qgrid2.delegates as qgrid_delegates

import socket
SOLAN = 'qshot-dev' in __file__ or socket.gethostbyname(socket.gethostname()).split('.')[1] == '2'

class FileSizeCell(qgrid_data.Cell):
	def setCellData(self):
		tm = time.time()
		data = self._rowSourceData
		#self.value = data and data or ''
		self.value_sort = data['size_bytes']
		self.value_display = self.value+' '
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
		green = Color2((76, 108, 83))
		blue  = Color2((54, 78, 112))
		lengthColor  = Color2((54, 228, 212))
		frameColor  = Color2((175, 255, 155))
		yellowText = Color2((255,255,149))
		lengthColor = yellowText
		greenText = Color2((255,255,149))
		shotnameText = Color2((173,216,230))
		stepText = Color2((51,204,102))
		versionText = Color2((204,255,102))
		red = Color2((255,198,100))

		nigger = Color2((44,44,44))
		niceness = Color2((255,221,178))
		clr = 'yet_another_color_config'

		SM = 'hakkebakke' in projectname

		self._columns_config = [
		    		FilmStripColumn(nicename='\nThumbnail', gridConfig=gridConfig, draggable=True, width=128),

		            ('id',            '\nid',               'int', False, {'hidden':True}),
		            ('code',          '\nClip',             'str',    False,     {
		                'hidden': SOLAN,
		                'html': True,
		                'cellClass':version_cell.VersionCodeCell,
		                'cellDelegateClass':qshot.qgrid.delegates.HtmlDelegate,
		                }),
		            ('seqname',         '\nSeq',                'str',  False,  {'hidden':True}),
		            ('shotname',        '\nShot',               'str',  False,  {'hidden':True, 'textColor': shotnameText}),
		            ('shot_title',      'Shot\nTitle',          'str',  False,  {'hidden':True}),
		            ('length_edit',     'Edit\nLength',         'int',  False,  {'columnGroup': 'Reel Cut Data', 'textColor': lengthColor}),
		            ('sched_date',      'Shoot\nDate',     'datetime',  False,  {'wordwrap':  not SOLAN,
		                                                                         'cellClass': prdate.TaskDateCell2,
		                                                                         'hidden':    True,
		                                                                         'private':   not SM,
		                                                                         'width':      80}),
		            ('shoot_week',      'Week\nShoot',          'int',  False,  {'hidden': True,
		                                                                        'private': not SM,
		                                                                        'cellClass': qgrid_cell.HideZeroCell}),
		            ('step',            '\nStep',               'str',  False,  {'hidden':True, 'textColor': stepText}),
		            ('version',         '\nVersion',            'str',  False,  {'hidden':True, 'textColor': versionText}),

		            #('status',          '\nStatus',           'str', False, {'hidden':True}),
		            version_cell.VersionColumn('version_latest',
		                                       '\nLatest Version',
		                                       hidden = False,
		                                       gridConfig = gridConfig),

		            ('errors',          'Footage\nErrors',      'str', False,   {'hidden':False, 'columnGroup':'Version',
		                                                                         'cellClass': version_cell2.VersionErrorCell}),

		            ('edit_in_tc',      'Edit In\nTimeCode',    'str', False,   {'hidden': False, 'columnGroup': 'Reel Cut Data'}),
		            ('edit_out_tc',     'Edit Out\nTimeCode',   'str', False,   {'hidden': True,  'columnGroup': 'Reel Cut Data'}),
		            ('edit_in',         'Edit\nIn',             'int', False,   {'hidden': False, 'columnGroup': 'Reel Cut Data', 'textColor': frameColor}),#, clr: blue}),
		            ('edit_out',        'Edit\nOut',            'int', False,   {'hidden': True,  'columnGroup': 'Reel Cut Data', 'textColor': frameColor}),#, clr: blue}),
		            ('edit_source_in',  'Source\nIn',           'int', False,   {'hidden': False, 'columnGroup': 'Reel Cut Data', 'textColor': frameColor}),
		            ('edit_source_out', 'Source\nOut',          'int', False,   {'hidden': False, 'columnGroup': 'Reel Cut Data', 'textColor': frameColor}),
##		            ('conform_source_in','Conform\nSource In',  'str', False,   {'hidden': SOLAN, 'columnGroup': 'Reel Cut Data', 'align': 'right'}),
##		            ('conform_source_out','Conform\nSource Out','str', False,   {'hidden': SOLAN, 'columnGroup': 'Reel Cut Data', 'align': 'right'}),
##		            ('conform_in',      'Conform\nIn',          'str', False,   {'hidden': SOLAN, 'columnGroup': 'Reel Cut Data', 'align': 'right', 'textColor':niceness}),
##		            ('conform_out',     'Conform\nOut',         'str', False,   {'hidden': SOLAN, 'columnGroup': 'Reel Cut Data', 'align': 'right', 'textColor':niceness}),
		            ('snip_head',       'Head\nLength',         'str', False,   {'hidden': not SM, 'columnGroup': 'Reel Cut Data', 'align': 'right', 'textColor':red}),
		            ('snip_tail',       'Tail\nLength',         'str', False,   {'hidden': not SM, 'columnGroup': 'Reel Cut Data', 'align': 'right', 'textColor':red}),

##		            ('qshot_in',        'Qshot\nIn',            'int', False, {                 'columnGroup': 'Qshot Cut Data', 'textColor': frameColor}),
##		            ('qshot_out',       'Qshot\nOut',           'int', False, {                 'columnGroup': 'Qshot Cut Data', 'textColor': frameColor}),
##		            ('qshot_length',    'Qshot\nLength',        'int', False, {                 'columnGroup': 'Qshot Cut Data', 'textColor': lengthColor}),
		            ('version_in',      'Version\nIn',          'int', False, {'hidden': SM, 'columnGroup': 'Version', 'textColor': frameColor}),
		            ('version_out',     'Version\nOut',         'int', False, {'hidden': SM, 'columnGroup': 'Version', 'textColor': frameColor}),
		            ('length_version',  'Version\nLength',      'int', False, {'hidden': True, 'columnGroup': 'Version', 'textColor': lengthColor}),

		            ('version_age',     'Version\nAge',         'str', False, {'hidden': False, 'columnGroup':'Version'}),
		            ('rendered',        'Version\nNewest Frame','datetime', False, {'hidden': False, 'columnGroup':'Version'}),
		            ('footage',         '\nFootage',            'str', False, {'hidden': False, 'columnGroup':'Version'}),
		            ('movie',           '\nMovie',              'str', False, {'hidden': True,  'columnGroup':'Version'})]


		self.args = {
		    'gridConfig': gridConfig or {},
		    'no_grouping': [],
		    'defaultColumnWidths': {'edit_in': 40, 'rendered': 111, 'snip_tail': 32, 'version_latest': 193, 'edit_out': 42, 'code': 145,
		                            'qshot_length': 45, 'edit_source_in': 30, 'id': 27, 'edit_source_out': 32, 'task:comp': 62, 'qshot_out': 40,
		                            'errors': 96, 'version_size': 50, 'media': 205, 'version': 32, 'thumbnail': 68, 'status': 50, 'version_in': 44,
		                            'edit_in_tc': 68, 'shot_title': 76, 'step': 50, 'seqname': 42, 'task:light': 20, 'length_version': 47,
		                            'qshot_in': 40, 'length_edit': 45, 'shotname': 81, 'version_out': 45, 'task:render': 30, 'edit_out_tc': 70,
		                            'movie': 173, 'snip_head': 37}
,
		    'columns_hide': {},
		    'tooltips': {}
		}
		for i, c in enumerate(self._columns_config): # temp hack - cant copy from int fields
			if isinstance(c, tuple):
				c = list(c)
				self._columns_config[i] = c
				if c[2] == 'int':
					c[2] = 'str'
					c[4]['align'] = 'right'
		self.insert_task_columns(insert_after='errors')
		self.do_that_thing(auditing=False)
		named = self.columns_by_name

		#named['version_latest'].niceName =

		for k in 'edit_in_tc edit_out_tc edit_in edit_out'.split(' '):
			named[k]['tooltip'] = 'Reel edit position (from Premiere)'

		for k in 'edit_source_in edit_source_out edit_in edit_out'.split(' '):
			named[k]['tooltip'] = 'Individual cut in/out (in Premiere), relative to each Quicktime\'s start frame'


##		for k in 'qshot_in qshot_out qshot_length'.split(' '):
##			named[k]['tooltip'] = 'Qshot frame numbers'

		for k in 'version_in version_out length_version'.split(' '):
			named[k]['tooltip'] = 'Rendered image sequence frame numbers'

		for k in 'snip_head snip_tail'.split(' '):
			named[k]['tooltip'] = 'Editorial changes (when rendeed footage is longer than cut. Double check these in Hiero'

		for i, c in enumerate(self._columns_config):
			if isinstance(c, list):
				c[4]['tooltip'] = c[0]
			else:
				c.tooltip = str(c)

	def insert_task_columns(self, insert_after): # move to super
		steps = config_tasks.get_steps('Cut', self.projectname)
		i = [i for i,x in enumerate(self._columns_config) \
		     if isinstance(x, (list, tuple)) and x[0]==insert_after][0]

		for y, step in enumerate(steps):
			i += 1
			width = 20

			task_column = task_summary.TaskSummaryColumn('task:'+step,
			                                             '', # '\n'+
			                                             editable = False,
			                                             width = width,
			                                             columnGroup = 'Tasks',
			                                             step = step,
			                                             headerIcon = config_tasks.get_step_icon(step).getQPixmap())
			task_column.nicename = ''
			self._columns_config.insert(i, task_column)