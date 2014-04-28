import sys
edit = True#'jj' in __file__
_MAYA = False#'maya' in sys.executable
from qshot.qt import QtCore, QtGui, Qt
import qshot.config_tasks as config_tasks
from qshot.qgrid.columns import Column
from qshot.entities.task.page.task_cell import TaskSummaryColumn
from qshot.gui.datatypes.thumbnail import ThumbnailColumn, FilmStripColumn
from qshot.entities.version.column import VersionColumn, VersionErrorsColumn, VersionCountColumn
import qshot.qgrid.delegates
from qshot.qt.color import Color2
from qshot.qgrid.config import colors as COLORS



class PriorityColorDelegate(qshot.qgrid.delegates.BaseDelegate):
	def getColors(self, painter, option, index, data=None, alternatingRowColors=-1, hover=-1):
		import qshot.entities.shot.page.shot_details_scratch as scratch
		#reload(scratch)
		return scratch.getColors(self, painter, option, index, data, alternatingRowColors, hover)

import qshot.qt.icons as qicons
class ColumnConfig(object):#import qshot.qgrid.grid_delegate as delegate

	def __init__(self, projectname='', **swallow):
		SOLAN = 'solan2' in projectname
		SOLAN12 = projectname in ('solan','solan2')
		SOLAN_PROJ = projectname == 'solan2'
		_columns_config = [
			('hack',          '.',         'str',      False,   {'width':15, 'hidden':True, 'private':True}),
			FilmStripColumn(width=128),
			#ThumbnailColumn(width=180),
			('id',            'id',        'id',       False,   {'hidden': True}),

			('code',          'Name',      'str',      False   , {'wordwrap': 1, 'delegate': 'shot'}),

			('title',          '',         'str',      True   , {'hidden': not SOLAN12, 'wordwrap': 1}),
			('location',       '',         'str',      True   , {'hidden': not SOLAN}),
			('int_ext',        'Int Ext',  'str',      True   , {'hidden': not SOLAN}),
			('time_of_day',    '',         'str',      True   , {'hidden': not SOLAN}),
	    	('description',    '',         'str',      edit   , {'hidden': not SOLAN, 'width':50, 'showTooltip': True}),
	    	('priority',       '',         'int',      edit   , {'hidden': projectname=='solan2_animatic2', 'private': not SOLAN,
		                                                              'width':50, 'showTooltip': True,
		                                                              'cellDelegateClass': PriorityColorDelegate}),
	    	#('dialogue',       '',              'str',      edit   , {'hidden': not SOLAN, 'width':50, 'showTooltip': True}),

			('cut_in',        'Cut In',    'int',      edit   , {'hidden': not _MAYA}),
			('cut_out',       'Cut Out',   'int',      edit   , {'hidden': not _MAYA}),

			('edit_in',       'Edit In',   'int',      edit   , {'hidden': not _MAYA}),
			('edit_out',      'Edit Out',  'int',      edit   , {'hidden': not _MAYA}),

			('cut_duration',  'Frames',    'int',      False,   {'align': 'right'}),
			('seconds',       'Seconds',   'str',      False,   {'align': 'right', 'hidden': False, 'wordwrap': True}),
			('movie_date',    '',          'str',      False,   {'align': 'right', 'hidden': not SOLAN, 'wordwrap': True}),
			('fps',           '',          'int',      False,   {'align': 'right', 'hidden': True, 'wordwrap': True}),

			('projectname',    'Project',   'str',     False,   {'hidden': True}),
			('seqname',        'Sequence',  'str',     False,   {'hidden': True}),
			('scenename',      'Scene',     'str',     False,   {'hidden': not _MAYA, 'wordwrap': True}),

	    	('screenplay',      '',         'str',     edit,  {'hidden':not SOLAN, 'width':250, 'showTooltip': True}),
##	    	('comments_cleanup',  'Comments Cleanup',  'str',     edit,  {'hidden':True, 'width':50, 'showTooltip': True}),
##	    	('comments',          'Comments Comp',     'str',   edit,  {'width':50, 'showTooltip': True}),
##	    	('comments_editorial','Comments Editorial','str',   edit,  {'width':50, 'showTooltip': True}),


		    ('audio',         'Audio',         'str',  True,   {'wordwrap': 1, 'hidden':True, 'showTooltip': True}),
		    ('audio_offset',  'Audio Offset',  'int',  True,   {'hidden':True}),
		    ('aspect_ratio',  'Aspect Ratio',  'str',  False,   {'wordwrap': 1, 'hidden': True}),
		    ('data',  '',  'str',  False,   {'wordwrap': 1, 'hidden': True}),

##		    ('published',      'Published',     'str',  False , {'wordwrap': False, 'hidden': True}),

		    #VersionInfoColumn('image_sequence_info', 'Version Info', hidden=True),
		    #VersionCountColumn('version_count', 'Count'),
		    VersionColumn('version_latest',  'Latest Version', hidden=SOLAN),
		    VersionErrorsColumn('version_errors',  'Render Errors', hidden=True),
		    #('MOVIE_DATE',  'Movie Date', 'str', False, {}),
		]
		steps = config_tasks.get_steps('Shot', projectname)
		i = [i for i,x in enumerate(_columns_config) \
			 if isinstance(x, (list, tuple)) and x[0]=='scenename'][0]

		for y, step in enumerate(steps):
			task_column = TaskSummaryColumn('task:'+step,
			                         step.capitalize(),
			                         editable = False,
			                         width = 66,
			                         step = step,
			                         #hidden = step in ('block','layout'),
			                         headerIcon = config_tasks.get_step_icon(step).getQPixmap())
			if projectname=='knutsen' and step not in ('layout','block','anim'):
				task_column.hidden = True
			_columns_config.insert(i+y, task_column)


		tooltips = {
		    'priority': 'Change severity:  0=same, 1=dialogue, 2=actions, 3=sets or larger',
		}
		grouping = ['projectname', 'seqname', 'scenename', 'shotname', 'seconds',
		            'cut_in', 'cut_out', 'edit_in', 'edit_out', 'cut_duration']

		columns_width = {'aspect_ratio': 43,
		                 'audio': 91,
		                 'audio_offset': 64,
		                 'code': 85,
		                 'cut_duration': 48,
		                 'cut_in': 40,
		                 'cut_out': 50,
		                 'description': 177,
		                 'edit_in': 41,
		                 'edit_out': 48,
		                 'fps': 27,
		                 'hack': 0,
		                 'id': 30,
		                 'int_ext ': 50,
		                 'location': 70,
		                 'movie_date': 70,
		                 'projectname': 53,
		                 'scenename': 76,
		                 'screenplay': 27,
		                 'seconds': 52,
		                 'seqname': 50,
		                 'task:animatic1': 66,
		                 'thumbnail': 73,
		                 'title': 70,
		                 'version_errors': 10,
		                 'version_latest': 230}
		columns_hide = {}

		self.columns = []
		columnconfig = []
		for entry in _columns_config:
			if isinstance(entry, (list,tuple)):
				code, name, datatype, editable, config = entry
				config = config or {}

				col = {
					'code':     code,
					'code':     code,
					'grouping': code in  grouping,
					'nicename': name or self.get_nicename(code),
					'datatype': datatype,
					'editable': editable,
					'hidden':   config.get('hidden', False),
					'tooltip':  config.get('tooltip', tooltips.get(code, ''))
				}
				if config:
					col.update(config)

				if code in columns_width:
					col['width'] = columns_width[code]

				self.columns.append(col)
			else:
				if not isinstance(entry, Column):
					raise TypeError(str(entry))
				self.columns.append(entry)

		self.columns_by_name = dict([(c['code'], c) for c in self.columns])
		self.set_colors()
		self.set_tool_tip()
		1

	def get_nicename(self, name): # not touched
		return ' '.join([x.capitalize() for x in name.split('_')])

	def set_colors(self):
		return
		# background colors
		named = self.columns_by_name
		for cn in 'cut_in cut_out audio audio_offset audio_in audio_out'.split(' '):
			if cn in named:
				named[cn]['backgroundColor'] =  (
						             [(228, 228, 240), (36,42,51)],
						             # dark row > windows theme / maya theme
						             [(222, 222, 240), (31,37,44)])

		if 'edit_in' in named:
			for cn in ('edit_in', 'edit_out'):
				named[cn]['backgroundColor'] = (
					                     [(242, 227, 225), (36,50,38)],
					                     [(237, 219, 216), (33,45,32)])

		for cn in ('cut_duration', 'seconds'):
			named[cn]['backgroundColor'] = (
					                 [(228,242,225), (50,36,48)],
					                 [(219,237,216), (44,32,45)])

		colors = {
		    'layout': (84, 123, 100),
		    'block':  (76, 106, 73),
		    'anim':   (62, 98, 59),
		    'light':  (110, 80, 107),
		    'cleanup':(110, 80, 107),
		    'clean':(110, 80, 107),
		    'render': (110, 80, 107),
		    'vfx':    (53, 67, 95),
		    'fx':     (53, 67, 95),
		    'comp':   (81, 75, 107)
		}

		for c in self.columns:
			if c.get('step') in colors:
				color = colors[c['step']]
				c['backgroundColor'] =  ([color,color],[color,color])


		# ------------------------------------------------------------------------------

	def set_tool_tip(self):
		_tip = '''\
	    The in/out point of the shot in the Maya timeline.

	    The Maya frame numbers will (normally) correspond with
	    the frame numbering when rendering.

	    source_in | <-------------------------------------------------------------------------------> | source_out
	      head_in |----> <-------cut_in  --------------------------------------  cut_out-----> | <----| tail_out
	              |      <-------edit_in --------------------------------------  edit_out----->|
	                           |--------------|------------------------------------------------|-------------|
	                           |--------------|------------------------------------------------|-------------|
	    '''

		if 'cut_in' in self.columns_by_name:
			_tip = '''\
The in/out point of the shot in the Maya timeline. These are usually
different than the frame numbers in the final edit (Premiere/FinalCut)
and Maya's Camera Sequencer. They are usually the same as the frame
numbers that are used when rendering.'''
			self.columns_by_name['cut_in']['tooltip'] = _tip
			self.columns_by_name['cut_out']['tooltip'] = _tip

		if 'edit_in' in self.columns_by_name:
			_tip = '''\
The shot's in/out in the sequence. These numbers
are used in the Maya Camera Sequencer.'''
			self.columns_by_name['edit_in']['tooltip'] = _tip
			self.columns_by_name['edit_out']['tooltip'] = _tip

		if 'scenename' in self.columns_by_name:
			self.columns_by_name['scenename']['tooltip'] = 'The Maya scene file that contains this shot'

