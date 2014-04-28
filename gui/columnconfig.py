##import sys
##edit = False#'jj' in __file__
##_MAYA = False#'maya' in sys.executable
##
##
##from qshot.gui.splashscreen import SPLASH
##
##SPLASH.showMessage('Loading columnconfig > qshot.qgrid.columns')
##from qshot.qgrid.columns import Column
##
##SPLASH.showMessage('Loading columnconfig > qshot.gui.datatypes.task')
##from qshot.gui.datatypes.task import TaskColumn
##
##SPLASH.showMessage('Loading columnconfig > qshot.entities.version.column')
##from qshot.entities.version.column import VersionColumn
##
##import qshot.qt.icons as qicons
##
##
##SPLASH.showMessage('init qsconfig.steps()')
##import qshot.config as qsconfig
##steps = qsconfig.steps()
##
##
##SPLASH.showMessage('init ShotColumns')
##class ShotColumns(object):#import qshot.qgrid.grid_delegate as delegate
##
##	def _column_names(self):
##		return [
##		    ('hack',          '.',         'str',    False,   {'width':15, 'hidden':True, 'private':True}),
##		    ('thumbnail',     'Thumbnail', 'image',    False,   None),
##		    ('id',            'id',        'id',       False,   {'hidden': True}),
##
##		    ('name',          'Name',      'str',      edit   , {'wordwrap': 1, 'delegate': 'shot'}),
##
##		    ('cut_in',        'Cut In',    'int',      edit   , {'hidden': not _MAYA}),
##		    ('cut_out',       'Cut Out',   'int',      edit   , {'hidden': not _MAYA}),
##
##		    ('edit_in',       'Edit In',   'int',      edit   , {'hidden': not _MAYA}),
##		    ('edit_out',      'Edit Out',  'int',      edit   , {'hidden': not _MAYA}),
##
##		    ('duration',      'Frames',    'int',      False,   {'align': 'right'}),
##		    ('seconds',       'Seconds',   'str',      False,   {'align': 'right', 'hidden': not _MAYA}),
##
##		    ('projectname',    'Project',   'str',     edit,   {'hidden': True}),
##		    ('seqname',        'Seq',       'str',     edit,   {'hidden': True}),
##		    ('shotname',       'Shot',      'str',     edit,   {'hidden': True, 'wordwrap': False, 'delegate': 'shot'}),
##		    ('scene',          'Scene',     'str',     edit,   {'hidden': not _MAYA, 'wordwrap': True}),
##
##		    TaskColumn('task:layout',    'Layout',    editable=False,  **{'width':66, 'step':'layout', 'headerIcon':qicons.tasks.layout_12.getQPixmap(), 'hidden':True}),
##		    TaskColumn('task:block',     'Block',     editable=False,  **{'width':66, 'step':'block',  'headerIcon':qicons.tasks.block_12.getQPixmap(),  'hidden':True}),
##		    TaskColumn('task:anim',      'Anim',      editable=False,  **{'width':66, 'step':'anim',   'headerIcon':qicons.tasks.anim_12.getQPixmap()}),
##		    TaskColumn('task:light',     'Light',     editable=False,  **{'width':75, 'step':'light',  'headerIcon':qicons.tasks.light_12.getQPixmap()}),
##		    TaskColumn('task:render',    'Render',    editable=False,  **{'width':50, 'step':'render', 'headerIcon':qicons.tasks.render_12.getQPixmap()}),
##		    TaskColumn('task:vfx',       'Vfx',       editable=False,  **{'width':66, 'step':'vfx',    'headerIcon':qicons.tasks.fx_12.getQPixmap()}),
##		    TaskColumn('task:comp',      'Comp',      editable=False,  **{'width':66, 'step':'comp',   'headerIcon':qicons.tasks.comp_12.getQPixmap()}),
##
##		    ('comments_editorial','Editorial','str',   True,  {'width':50}),
##
##
##		    ('audio',          'Audio',         'str',  edit,   {'wordwrap': 1, 'html':True, 'hidden':True}),
##		    ('audio_offset_frames','Audio Offset','str',edit,   {'hidden':True}),
##		    ('aspect_ratio',   'Aspect Ratio',  'str',  edit,   {'wordwrap': 1, 'html':True, 'hidden': True}),
##
##		    ('published',      'Published',     'str',  False , {'wordwrap': False, 'hidden': True}),
##
##		    #VersionInfoColumn('image_sequence_info', 'Version Info', hidden=True),
##		    VersionColumn('image_sequence',      'Current Version')
##		]
##
##	tooltips = {}
##	no_grouping = ['qube', 'thumbnail','id','shotname','audio_offset_frames','image_sequence']
##	columns_width = {'audio_offset_frames': 30, 'edit_in': 41, 'seqname': 30, 'name': 85,
##	                 'image_sequence': 378, 'seconds': 52, 'projectname': 30,
##	                 'published': 30, 'scene': 76, 'id': 30, 'edit_out': 48,
##	                 'rendered': 90, 'cut_in': 40, 'shotname': 30,
##	                 'aspect_ratio': 30, 'duration': 49, 'cut_out': 50, 'audio': 30, 'thumbnail': 108}
##	columns_hide = {}
##
##	def __init__(self):
##		self.columns = []
##		columnconfig = []
##		self.column_names = self._column_names()
##		for entry in self.column_names():
##			if isinstance(entry, (list,tuple)):
##				code, name, datatype, editable, config = entry
##				config = config or {}
##
##				col = {
##					'name':     code,
##					'grouping': code not in  self.no_grouping,
##					'nicename': name or self.get_nicename(code),
##					'datatype': datatype,
##					'editable': editable,
##					'hidden':   config.get('hidden', False),
##					'tooltip':  config.get('tooltip', self.tooltips.get(code, ''))
##				}
##				if config:
##					col.update(config)
##
##				if code in self.columns_width:
##					col['width'] = self.columns_width[code]
##
##				self.columns.append(col)
##			else:
##				if not isinstance(entry, Column):
##					raise TypeError(str(entry))
##				self.columns.append(entry)
##
##		self.columns_by_name = dict([(c['name'], c) for c in self.columns])
##		self.set_colors()
##		self.set_tool_tip()
##		1
##
##	def get_nicename(self, name): # not touched
##		return ' '.join([x.capitalize() for x in name.split('_')])
##
##	def set_colors(self):
##		return
##		# background colors
##		named = self.columns_by_name
##		for cn in 'cut_in cut_out audio audio_offset_frames audio_in audio_out'.split(' '):
##			if cn in named:
##				named[cn]['backgroundColor'] =  (
##						             [(228, 228, 240), (36,42,51)],
##						             # dark row > windows theme / maya theme
##						             [(222, 222, 240), (31,37,44)])
##
##		if 'edit_in' in named:
##			for cn in ('edit_in', 'edit_out'):
##				named[cn]['backgroundColor'] = (
##					                     [(242, 227, 225), (36,50,38)],
##					                     [(237, 219, 216), (33,45,32)])
##
##		for cn in ('duration', 'seconds'):
##			named[cn]['backgroundColor'] = (
##					                 [(228,242,225), (50,36,48)],
##					                 [(219,237,216), (44,32,45)])
##
##		colors = {
##		    'layout': (84, 123, 100),
##		    'block':  (76, 106, 73),
##		    'anim':   (62, 98, 59),
##		    'light':  (110, 80, 107),
##		    'cleanup':(110, 80, 107),
##		    'clean':(110, 80, 107),
##		    'render': (110, 80, 107),
##		    'vfx':    (53, 67, 95),
##		    'fx':     (53, 67, 95),
##		    'comp':   (81, 75, 107)
##		}
##
##		for c in self.columns:
##			if c.get('step') in colors:
##				color = colors[c['step']]
##				c['backgroundColor'] =  ([color,color],[color,color])
##
##
##		# ------------------------------------------------------------------------------
##
##	def set_tool_tip(self):
##		_tip = '''\
##	    The in/out point of the shot in the Maya timeline.
##
##	    The Maya frame numbers will (normally) correspond with
##	    the frame numbering when rendering.
##
##	    source_in | <-------------------------------------------------------------------------------> | source_out
##	      head_in |----> <-------cut_in  --------------------------------------  cut_out-----> | <----| tail_out
##	              |      <-------edit_in --------------------------------------  edit_out----->|
##	                           |--------------|------------------------------------------------|-------------|
##	                           |--------------|------------------------------------------------|-------------|
##	    '''
##
##		if 'cut_in' in self.columns_by_name:
##			_tip = '''\
##The in/out point of the shot in the Maya timeline. These are usually
##different than the frame numbers in the final edit (Premiere/FinalCut)
##and Maya's Camera Sequencer. They are usually the same as the frame
##numbers that are used when rendering.'''
##			self.columns_by_name['cut_in']['tooltip'] = _tip
##			self.columns_by_name['cut_out']['tooltip'] = _tip
##
##		if 'edit_in' in self.columns_by_name:
##			_tip = '''\
##The shot's in/out in the sequence. These numbers
##are used in the Maya Camera Sequencer.'''
##			self.columns_by_name['edit_in']['tooltip'] = _tip
##			self.columns_by_name['edit_out']['tooltip'] = _tip
##
##		if 'scene' in self.columns_by_name:
##			self.columns_by_name['scene']['tooltip'] = 'The Maya scene file that contains this shot'
##
##
##
####class ShotColumns_solan(ShotColumns):
####	column_names = [
####	    ('thumbnail',       'Thumbnail', 'image',    False, {}),
####	    ('id',              'id',        'id',       False, {'hidden': True}),
####
####	    ('seqname',         'Seq',       'str',      edit,  {'hidden': False}),
####	    ('name',            'Name',      'str',      edit,  {'wordwrap': 1, 'delegate': 'shot'}),
####
####	    ('cut_in',          'Cut In',    'int',      edit, {'hidden': True}),
####	    ('cut_out',         'Cut Out',   'int',      edit, {'hidden': True}),
####
####	    ('duration',        'Frames',    'int',      False,   {'hidden': True, 'align': 'right'}),
####	    ('seconds',         'Seconds',   'str',      False,   {'hidden': True, 'align': 'right'}),
####
####	    ('projectname',     'Project',   'str',    edit,   {'hidden': True}),
####	    ('shotname',        'Shot',      'str',    edit,   {'hidden': True, 'wordwrap': False, 'delegate': 'shot'}),
####
####	    ('take_notes',      'Take Notes',      'str',  edit, {'wordwrap': True, 'html':True}),
####	    ('comments',        'Comp Comments',   'str',  edit, {'wordwrap': True}),
####	    ('comments_cleanup','Cleanup Comments','str',  edit, {'wordwrap': True}),
####	    ('time_of_day',     'Time of Day',     'str',  edit, {'wordwrap': True}),
####
######	    ('task:'+steps.clean[0],   steps.clean[1],   'task', False,  {'html': True, 'step':steps.clean[0], 'headerIcon':qicons.tasks.cleanup_12.getQPixmap()}),
######	    ('task:'+steps.fx[0],      steps.fx[1],      'task', False,  {'html': True, 'step':steps.fx[0],      'headerIcon':qicons.tasks.fx_12.getQPixmap()}),
######	    ('task:'+steps.comp[0],    steps.comp[1],    'task', False,  {'html': True, 'step':steps.comp[0],    'headerIcon':qicons.tasks.comp_12.getQPixmap()}),
####	    TaskColumn('task:'+steps.clean[0], steps.clean[1],
####	               editable=False, width=66, step=steps.clean[0], headerIcon = qicons.tasks.cleanup_12.getQPixmap()),
####	    TaskColumn('task:'+steps.fx[0], steps.fx[1],
####	               editable=False, width=66, step=steps.fx[0], headerIcon = qicons.tasks.fx_12.getQPixmap()),
####	    TaskColumn('task:'+steps.comp[0], steps.comp[1],
####	               editable=False, width=66, step=steps.comp[0], headerIcon = qicons.tasks.comp_12.getQPixmap()),
####
####	    ('takes',           'Takes',       'str',    False,  {'wordwrap': 1, 'html':True}),
####	    ('elements',        'Elements',    'entitylist',    False,  {'wordwrap': 1}),
####	    ('rendered',        'Rendered',    'str',    False,  {'html':True}),
####	    ('image_sequence',  'Image Sequence','str',  edit,   {'wordwrap': 1, 'html':True}),
####	]
####
####	tooltips = {
####	    'comments':         'General comp comments\nSynced with Shotgun',
####	    'comments_cleanup': 'Comp comments for CleanUp (Argentina)\nSynced with Shotgun',
####	    'argentina':        'Shot will be sent to Argentina for cleanup.\nSynced with Shotgun',
####	    'comp_default':     'Shot doesnt need comping.\nSynced with Shotgun',
####	    'task:cleanup':     'Cleanup (cleanup) Task status/artist.',
####	    'task:fx':           'FX Task status/artist.',
####	    'Comp':             'FX Task status/artist.',
####
####	    'takes':            ('''
####List of takes for this shot.
####Data from local MySQL database, which is synced'
####with the database in Askim.
####
####<b>Color coding:</b>
####   <font color="grey">shooting</font>
####   <font color="#FF5E5E">missing</font>
####   <font color="#FFB164">no denoise</font>
####   <font color="yellow">incomplete</font> (incomplete - yellow)
####   <font color="white">ok</font> (ok - white)'''),
####	    'rendered':         ('Age of <i>first</i> frame in image sequence')
####	}
####
####
####	columns_width = {
####	    'task:comp': 66,
####	    'task:fx': 66,
####	    'task:cleanup': 66,
####	    'argentina': 27,
####	    'comments': 200,
####	    'comments_cleanup': 200,
####	    'comp_default': 27,
####	    'cut_in': 39,
####	    'cut_out': 29,
####	    'duration': 27,
####	    'id': 36,
####	    'name': 88,
####	    'published': 100,
####	    'scene': 39,
####	    'seconds': 40,
####	    'seqname': 46,
####	    'takes': 87
####	}
####
####	no_grouping = [c[0] for c in column_names \
####	               if not isinstance(c, TaskColumn)\
####	               and c not in ('elements', 'seqname')]
####
####class SeqColumns_shotgun(object):#import qshot.qgrid.grid_delegate as delegate
####	columns = [
####	    {'name': 'Name',        'datatype': 'str', 'width': 66},
####	    {'name': 'Title',       'datatype': 'str', 'width': 200},
####	    {'name': 'Description', 'datatype': 'str', 'width': 300}
####	]
####
####
####
####class SeqColumns_google(object):#import qshot.qgrid.grid_delegate as delegate
####
####	intstr = 'str'
####	_columns = [
####	    {'name': 'id',          'datatype': 'int', 'editable': False},
####	    {'name': 'sg',          'datatype': 'int', 'editable': False},
####	    {'name': 'code',        'datatype': 'str', 'editable': True},
####	    {'name': 'title',       'datatype': 'str', 'editable': True},
####	    {'name': 'status',      'datatype': 'str', 'editable': True},
####	    {'name': 'time_of_day', 'datatype': 'str', 'editable': True},
####	    {'name': 'location',    'datatype': 'str', 'editable': True},
####
####	    #{'name': 'Edit',                                  'datatype':'str'},
######	    {'name': 'task:layout', 'nicename':'Layout',      'datatype':'task', 'step':'layout'},
######	    {'name': 'task:block',  'nicename':'Block',       'datatype':'task', 'step':'block'},
######	    {'name': 'task:anim',   'nicename':'Anim',        'datatype':'task', 'step':'anim'},
####
####
####	    TaskColumn('task:layout',    'Layout',    editable=False,  **{'width':66, 'step':'layout', 'headerIcon':qicons.tasks.layout_12.getQPixmap(), 'hidden':True}),
####	    TaskColumn('task:block',     'Block',     editable=False,  **{'width':66, 'step':'block',  'headerIcon':qicons.tasks.block_12.getQPixmap(),  'hidden':True}),
####	    TaskColumn('task:anim',      'Anim',      editable=False,  **{'width':66, 'step':'anim',   'headerIcon':qicons.tasks.anim_12.getQPixmap()}),
####
####
####	    #{'name': 'Deadline',                              'datatype': 'str', 'editable': True},
####	    #{'name': 'Days',                                  'datatype': intstr, 'editable': True},
####
####	    #{'name': 'Cam',                                   'datatype': 'str', 'editable': True},
####	    #{'name': 'Himmel',                                'datatype': 'str', 'editable': True},
####
######	    {'name': 'task:light',  'nicename':'Light',       'datatype':'task', 'step':'light'},
######	    {'name': 'task:render', 'nicename':'Render',      'datatype':'task', 'step':'render'},
######	    {'name': 'task:comp',   'nicename':'Comp',        'datatype':'task', 'step':'comp'},
####	    TaskColumn('task:light',     'Light',     editable=False,  **{'width':75, 'step':'light',  'headerIcon':qicons.tasks.light_12.getQPixmap()}),
####	    TaskColumn('task:render',    'Render',    editable=False,  **{'width':50, 'step':'render', 'headerIcon':qicons.tasks.render_12.getQPixmap()}),
####	    #TaskColumn('task:vfx',       'Vfx',       editable=False,  **{'width':66, 'step':'vfx',    'headerIcon':qicons.tasks.fx_12.getQPixmap()}),
####	    TaskColumn('task:comp',      'Comp',      editable=False,  **{'width':66, 'step':'comp',   'headerIcon':qicons.tasks.comp_12.getQPixmap()}),
####
####
####	    {'name': 'Shots',                                 'datatype': intstr, 'editable': True},
####	    {'name': 'Frames',                                'datatype': intstr, 'editable': True},
####	    {'name': 'Seconds',                               'datatype': intstr, 'editable': True, 'Duration (sec)': 'Seq'},
####	    {'name': 'Reel Master',                           'datatype': 'str', 'editable': True},
####	    {'name': 'comments',                              'datatype': 'str', 'editable': True}
####	]
####
####	_column_widths = {
####	    'status': 39, 'task:anim': 70, 'code': 45, 'Comment': 268,
####	    'Shots': 38, 'title': 189, 'Seconds': 52, 'Reel Master': 69, 'task:render':
####	    69, 'time_of_day': 77, 'task:block': 0, 'location': 69, 'task:layout': 0,
####	    'task:light': 70, 'Frames': 47, 'sg': 27, 'id': 29, 'task:comp': 70}
####
####
####	def __init__(self):
####		for col in self._columns:
####			if 'task:' in col['name']:
####				col['width'] = 70
####			else:
####				col['width'] = self._column_widths.get(col['name'])
####
####		self.columns_by_name = dict([(c['name'], c) for c in self._columns])
####		self.set_colors()
####
####	@property
####	def columns(self):
####		return self._columns
####
####
####	def set_colors(self):
####		return
####		# background colors
####		named = self.columns_by_name
####		for cn in ('Shots', 'Frames', 'Seconds', 'Reel Master'):
####			if cn in named:
####				named[cn]['backgroundColor'] =  (
####						             [(228, 228, 240), (36,42,51)],
####						             # dark row > windows theme / maya theme
####						             [(222, 222, 240), (31,37,44)])
####
####		for cn in ('task:layout', 'task:block', 'task:anim', 'Deadline', 'Days'):
####			if cn in named:
####				named[cn]['backgroundColor'] = (
####					                 [(242, 227, 225), (36,50,38)],
####					                 [(237, 219, 216), (33,45,32)])
####
####		for cn in 'Cam Himmel task:light task:render task:comp'.split(' '):
####			if cn in named:
####				named[cn]['backgroundColor'] = (
####					                 [(228,242,225), (50,36,48)],
####					                 [(219,237,216), (44,32,45)])
####
####
####from qshot.qt.color import Color2
####
####
####
####
####class ProjectColumns(object):
####	columns = [
####	    {'name': 'id',     'datatype': 'int', 'width': 66},
####	    {'name': 'client', 'datatype': 'str', 'width': 60},
####	    {'name': 'name',   'datatype': 'str', 'width': 200},
####	    {'name': 'status', 'datatype': 'str', 'width': 80},
####	    {'name': 'year',   'datatype': 'str', 'width': 100},
####	    {'name': 'techique',   'datatype': 'str', 'width': 100},
####	    {'name': 'description',   'datatype': 'str'}
####	]
####	_column_widths = {'client': 123, 'year': 33, 'techique': 63, 'id': 30,
####	                  'name': 181}
####	for c in columns:
####		c['width'] = _column_widths.get(c['name'], 80)
####		c['editable'] = False
####	del(_column_widths, c)
####
####
####class UserColumns(object):
####	columns = [
####	    {'name': 'id',            'datatype': 'int', 'width': 30},
####	    {'name': 'sg',            'datatype': 'int', 'width': 30},
####	    {'name': 'working',       'datatype': 'bool','width': 54, 'delegate':'CheckBoxDelegate'},
####	    {'name': 'name',          'datatype': 'str', 'width': 157},
####	    {'name': 'email',         'datatype': 'str', 'width': 149},
####	    {'name': 'email_private', 'datatype': 'str', 'width': 149},
####	    {'name': 'projects',      'datatype': 'str', 'width': 200},
####	]
####	for c in columns:
####		c['editable'] = False
####	del(c)
####
####
####class RenderColumns(object):
####	column_names = [
####	    # name            type        editbl   visbl  config
####	    ('id',            'id',       False,   True, {}),
####
####	    ('status',        'str',      False,   True, {}),
####	    ('name',          'str',      True,    True, {}),
####	    ('user',          'str',      False,   False, {}),
####	    ('priority',      'int',      False,   True, {}),
####	    ('timesubmit',    'str',      False,   True, {}),
####	    ('timestart',     'str',      False,   False, {}),
####	    ('timecomplete',  'str',      False,   True, {}),
####	    ('timetotal',     'str',      False,   True, {}),
####	    ('pending',       'int',      False,   True, {'width':50}),
####	    ('blocked',       'int',      False,   True, {'width':50}),
####	    ('running',       'int',      False,   True, {'width':50}),
####	    ('failed',        'int',      False,   True, {'width':50}),
####	    ('complete',      'int',      False,   True, {'width':50}),
####	    ('project',       'str',      False,   True, {}),
####	    ('type',          'str',      False,   True, {}),
####	    ('shot',          'str',      False,   True, {}),
####	    ('version',       'str',      False,   True, {}),
####
####	    ('notes',         'str',      True,    True, {}),
####	]
####
####	def __init__(self):
####		self.columns = []
####		for name, datatype, editable, visible, config in self.column_names:
####			col ={
####				'name': name,
####				'datatype': datatype,
####				'editable': editable,
####				'hidden': not visible,
####			}
####			self.columns.append(col)
####
####		self.columns_by_name = dict([(c['name'], c) for c in self.columns])
##
##SPLASH.showMessage('ShotColumns done')
##
##if __name__=='__main__':
##	shotcols = ShotColumns()
##	seqcols = SeqColumns()
##	1