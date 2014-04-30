import os, sys
edit = True#'jj' in __file__
_MAYA = False#'maya' in sys.executable
import qshot.config_tasks as config_tasks
from qshot.qgrid.columns import Column
import qshot.qgrid.data
import qshot.qgrid.columns
import qshot.entities.qgrid
import qshot.entities.task.page.task_columns as task_columns
from qshot.gui.datatypes.thumbnail import ThumbnailColumn
from qshot.entities.version.column import VersionColumn, VersionErrorsColumn, VersionCountColumn
import qshot.qgrid.delegates
import qshot.qt.icons as qicons

IS_DEV = False

_iconpath = os.path.dirname(os.path.dirname(__file__))+'/ui'
_ICONS = {
    'type': {
        'sticky':  qicons.Icon(_iconpath+'/sticky.png'),
        'comment': qicons.Icon(_iconpath+'/info.png'),
        'todo':    qicons.Icon(_iconpath+'/todo.png')
    },
    'status': {
        'unread': qicons.shotgun.rdy,
        'read': qicons.shotgun.fin,
        'ip': qicons.shotgun.ip,
        'rev': qicons.shotgun.rev,
        'apr': qicons.shotgun.apr,
        'closed': qicons.shotgun.omt
    }
}
_ICONS2 = {
    'type': [
        ('sticky',  'Sticky', qicons.Icon(_iconpath+'/sticky.png')),
        ('comment', 'Info',   qicons.Icon(_iconpath+'/info.png')),
        ('todo',    'ToDo',   qicons.Icon(_iconpath+'/todo.png'))
    ],
    'status': [
        #('unread', 'Unread',      qicons.shotgun.rdy),
        ('ready',   'Ready',        qicons.shotgun.rdy),
        ('ip',     'In Progress', qicons.shotgun.ip),
        ('rev',    'To Approval', qicons.shotgun.rev),
        ('apr',    'Approved',    qicons.shotgun.apr),
        ('apr',    'Rejected',    qicons.shotgun.rej),
        ('closed', 'Closed',      qicons.shotgun.omt)
    ]
}

class NoteIconCell(qshot.qgrid.data.Cell): # from TaskCodeCell
	def set_data(self):
		code = self._columnConfig.code
		data = self._rowSourceData.get(code)
		self.value =  self.value_sort = self.value_display = data or ''
		img = None
		if code=='status' and self._rowSourceData['closed']:
			img = _ICONS['status']['closed']
		elif self.value:
			if code=='status' and self.value != 'todo':
				pass # no status on sticky and comment (for now)
			img = _ICONS[code].get(self.value)
		if img:
			self.pixmap = self.PIXMAP(img)


	def PIXMAP(self, icon):
		if str(icon) not in self._pixmaps:
			self._pixmaps[str(icon)] = icon.getQPixmap()
		return self._pixmaps[str(icon)]



#-------------------------------------------------------------------------------
class EntityCell(qshot.qgrid.data.Cell):
	_pixmaps = {}
	_icons = {
        'Asset':    qicons.shotgun.Asset,
        'Shot':     qicons.shotgun.Shot,
        'Sequence': qicons.shotgun.Sequence,
        'Version':  qicons.qshot.Version
    }

	def set_data(self):
		link_code, link_type =  self._rowSourceData['link_code'], self._rowSourceData['linked_entity_type']
		data = self._rowSourceData.get(self._columnConfig.code)
		self.value = '%s/%s' % (link_code, link_type)
		self.value_sort = link_code#'%s/%s' % (link_code, link_type)
		self.value_display = link_code

		img = self._icons.get(link_type)
		if img:
			self.pixmap = self.PIXMAP(img)
		else:
			self.pixmap = ''

	def PIXMAP(self, icon):
		if str(icon) not in self._pixmaps:
			self._pixmaps[str(icon)] = icon.getQPixmap()
		return self._pixmaps[str(icon)]
#-------------------------------------------------------------------------------


class EntityColumn(qshot.qgrid.columns.Column): # same'ish as TaskCodeColumn
	_defaults = {
	    #'datatype': 'str',
	    'name': 'link_code',
	    'editable': False,
	    'nicename': 'Entity',
	    'cellClass': EntityCell,
	    'cellDelegateClass': qshot.entities.qgrid.IconTextDelegate,
	    #'cellContextMenu': None
	}



class ColumnConfig(object):

	def _config(self, junior=False):

		if isinstance(junior, list):
			forceShow = junior
			junior = True
		else:
			forceShow = []

		def showHide(code):
			return junior and code not in forceShow

		return [
		    ('hack',          '.',         'str',    False,   {'width':15, 'hidden':True, 'private':True}),
			('id',            '',          'id',     False,   {'hidden': not IS_DEV}),

			('type',          '',          'str',    False,    {'cellClass': NoteIconCell,
		                                                        'cellDelegateClass': qshot.entities.qgrid.IconTextDelegate}),

		    ('projectname',   'Project',   'str',    False,   {'hidden':showHide('projectname')}),

			('link_code',     'Entity',    'str',    False,    {'hidden':showHide('link_code'),
		                                                       'cellClass': EntityCell,
		                                                       'cellDelegateClass': qshot.entities.qgrid.IconTextDelegate}),
			('assets',     '',    'str',    False,    {'hidden':True}),
			('shots',      '',    'str',    False,    {'hidden':True}),
			('tasks',      '',    'str',    False,    {'hidden':True}),

		    task_columns.TaskStepColumn(gridConfig=666, width=(60,20)[junior]),

			('status',        '',          'str',    False,    {'hidden': False,
		                                                        'cellClass': NoteIconCell,
		                                                        'cellDelegateClass': qshot.entities.qgrid.IconTextDelegate}),

			('closed',        '',          'bool',    False,    {'hidden': True}),

			('created_at',    'Date',      'str',    False,    {}),
			#('status',        'S',         'str',   False,    {'cellClass': TaskSummaryCell, 'cellDelegateClass': qshot.entities.qgrid.IconTextDelegate, 'cellContextMenu': task_menu.TaskSummaryMenu}),
			('author',        '',          'str',    False,    {}),
			#('to',            '',          'str',    False,    {}),
			('reply_count',   'Replies',   'int',    False,    {'hidden': showHide('replies')}),
			('subject',       '',          'str',    False,    {}),
			('content',       '',          'str',    False,    {'hidden':showHide('content')})]


	def __init__(self, projectname='', junior=False, **swallow):

		_columns_config = self._config(junior)


		_widths = {'author': 57,
	               'to': 57,
	               'content': 494,
	               'created_at': 64,
	               'hack': 0,
	               'id': 35,
	               'link_code': 105,
	               'projectname': 50,
	               'replies': 49,
	               'status': 20,
	               'step': 60,
	               'subject': 135,
	               'type': 30}
		if junior:
			_widths.update({
			    'created_at': 45,
			    'status': 20,
			    'step': 20,
			    'type':   20,
			    'author': 50,
			    'subject': 200,
			    'content': 220})

		no_grouping = ['code', 'thumbnail','id','hack', 'path_thumbnail','path_thumbnail_source',]
		columns_hide = {}

		self.columns = []
		columnconfig = []
		for entry in _columns_config:
			if isinstance(entry, (list,tuple)):
				code, name, datatype, editable, config = entry
				config = config or {}

				col = {
					'code':     code,
					'name':     code,
					'grouping': code not in  no_grouping,
					'nicename': name or self.get_nicename(code),
					'datatype': datatype,
					'editable': editable,
					'hidden':   config.get('hidden', False),
				    'width':    _widths.get(code, 50)
					#'tooltip':  config.get('tooltip', tooltips.get(code, ''))
				}
				if config:
					col.update(config)
				self.columns.append(col)
			else:
				if not isinstance(entry, Column):
					raise TypeError(str(entry))
				self.columns.append(entry)
				#entry.width = _widths.get(code, 50)

		self.columns_by_name = dict([(c['name'], c) for c in self.columns])
		self.set_colors()
		self.set_tool_tip()


	def get_nicename(self, name): # not touched
		return ' '.join([x.capitalize() for x in name.split('_')])


	def set_colors(self):
		return
		# background colors
		named = self.columns_by_name
		for cn in 'cut_in cut_out audio audio_offset_frames audio_in audio_out'.split(' '):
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

		if 'scene' in self.columns_by_name:
			self.columns_by_name['scene']['tooltip'] = 'The Maya scene file that contains this shot'

