import time, os, sys
from qshot.qt import Qc, Qg, Qt
import qshot._config as CONFIG
import qshot.config_tasks as config_tasks
from qshot.qgrid.columns import Column
import qshot.qgrid.data
import qshot.qgrid.columns
import qshot.entities.qgrid
import qshot.entities.task.page.task_columns as task_columns
from qshot.gui.datatypes.thumbnail import ThumbnailColumn
from qshot.entities.version.column import VersionColumn, VersionErrorsColumn, VersionCountColumn
import qshot.qgrid.delegates
from qshot.gui.datatypes.thumbnail import FilmStripColumn
import qshot.icons2 as qicons2


_iconpath = os.path.dirname(os.path.dirname(__file__))+'/ui'
_ICONS = {
    'type': {
        'sticky':  qicons2.Icon(_iconpath+'/sticky.png'),
        'comment': qicons2.Icon(_iconpath+'/info.png'),
        'todo':    qicons2.Icon(_iconpath+'/todo.png')
    },
    'status': {
        'unread': qicons2.shotgun.rdy,
        'read': qicons2.shotgun.fin,
        'ip': qicons2.shotgun.ip,
        'rev': qicons2.shotgun.rev,
        'apr': qicons2.shotgun.apr,
        'closed': qicons2.shotgun.omt
    }
}
_ICONS2 = {
    'type': [
        ('sticky',  'Sticky', qicons2.Icon(_iconpath+'/sticky.png')),
        ('comment', 'Info',   qicons2.Icon(_iconpath+'/info.png')),
        ('todo',    'ToDo',   qicons2.Icon(_iconpath+'/todo.png'))
    ],
    'status': [
        #('unread', 'Unread',      qicons2.shotgun.rdy),
        ('ready',   'Ready',        qicons2.shotgun.rdy),
        ('ip',     'In Progress', qicons2.shotgun.ip),
        ('rev',    'To Approval', qicons2.shotgun.rev),
        ('apr',    'Approved',    qicons2.shotgun.apr),
        ('apr',    'Rejected',    qicons2.shotgun.rej),
        ('closed', 'Closed',      qicons2.shotgun.omt)
    ]
}

import qshot.lib.helpers as h
class DateCell(qshot.qgrid.data.Cell): # from TaskCodeCell
	_lazy = True
	def set_data(self):
		tm = time.time()
		self.value_display = ''
		if self.value:
			d = self.value
			self.value_display = '%s\n%s' % (d.strftime('%b %d'), h.time_ago(d))

		self._time = time.time()-tm
		return self.value_display
	setGridDatax = set_data

class AuthorDateSummary(qshot.qgrid.data.Cell):
	_lazy = True
	def set_data(self):
		tm = time.time()

		author = self._rowSourceData['author'] or ''
		datestr = ''
		d = self._rowSourceData['created_at']
		if d:
			try:
				datestr = '<font color=grey>%s\n%s</font>'\
				    % (d.strftime('%b %d'), h.time_ago(d))
			except:
				pass
		#self.value = d.strftime('%b %d')
		self.value_display = '%s<br>%s' % (author, datestr.replace('\n','<br>'))
		self.value_sort = datestr

		self._time = time.time()-tm
		return self.value_display
	setGridDatax = set_data


class ReplyCell(qshot.qgrid.data.Cell): # from TaskCodeCell
	_lazy = True
	def set_data(self):
		tm = time.time()
		self.value_display = ['',str(self.value)+' '][self.value not in (None,0)]

		self._time = time.time()-tm
		return self.value_display
	setGridDatax = set_data


class NoteIconCell(qshot.qgrid.data.Cell): # from TaskCodeCell
	def set_data(self):
		tm = time.time()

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

		self._time = time.time()-tm
		return self.value_display
	setGridDatax = set_data


	def PIXMAP(self, icon):
		if str(icon) not in self._pixmaps:
			self._pixmaps[str(icon)] = icon.getQPixmap()
		return self._pixmaps[str(icon)]



#-------------------------------------------------------------------------------
class EntityCell(qshot.qgrid.data.Cell):
	_pixmaps = {}
	_icons = {
        'Asset':    qicons2.shotgun.Asset,
        'Shot':     qicons2.shotgun.Shot,
        'Sequence': qicons2.shotgun.Sequence,
        'Version':  qicons2.qshot.Version
    }

	def set_data(self):
		tm = time.time()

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

		self._time = time.time()-tm
		return self.value_display
	setGridDatax = set_data

	def PIXMAP(self, icon):
		if str(icon) not in self._pixmaps:
			self._pixmaps[str(icon)] = icon.getQPixmap()
		return self._pixmaps[str(icon)]



class ProjectEntityCell(EntityCell):
	_lazy = True
	def set_data(self):
		super(ProjectEntityCell, self).set_data()
		d = self._rowSourceData
		#link_cod = d['link_code'] or ''
		self.value_display = '{link_code}\n({projectname})'.format(**d)
		self.value_sort = '{projectname} {link_code})'.format(**d)
		return self.value_display

class ProjectEntityDelegate(qshot.entities.qgrid.IconTextDelegate):
	pass



class ProjectEntityCell(EntityCell):
	_lazy = True
	def set_data(self):
		super(ProjectEntityCell, self).set_data()
		d = self._rowSourceData
		#link_cod = d['link_code'] or ''
		self.value_display = '{link_code}\n({projectname})'.format(**d)
		self.value_sort = '{projectname} {link_code})'.format(**d)
		return self.value_display

class ProjectEntityDelegate(qshot.entities.qgrid.IconTextDelegate):
	pass


class AllShitCell(NoteIconCell):
	pass


class AllShitDelegate(qshot.entities.qgrid.IconTextDelegate):
	gridColor = 50
	def __init__(self, *args, **kwargs):
		super(AllShitDelegate, self).__init__(*args, **kwargs)
		self.delegateConfig['showColumnBorders'] = True
		self._steps = {}
		for etype in ('Shot','Sequence','Asset'):
			self._steps[etype] = dict((x.code,x.icon.getQPixmap())
			                          for x in config_tasks.get_steps3(etype, ''))
		self.parent().setStyleSheet('border: 1px solid rgb({0},{0},{0});'.format(self.gridColor))

	def paint(self, painter, option, index):
		'''Derived from ``camelot.view.controls.delegates.imagedelegate``'''
		import qshot.scratch
		qshot.scratch.AllShitDelegate_paint(self, painter, option, index)

	def sizeHint(self, option, index):
		#requiredHeight = 35 * self.parent().model().rowCount() - 2
		#if self.parent().height() < requiredHeight:
		#	return Qc.QSize(1, 18)
		return Qc.QSize(1, 38)

	def drawGrid(self, painter, option, index, drawTopGridLine=False):
		painter.save()
		data = index.model().data(index, Qt.UserRole)
		painter.setBrush(Qt.NoBrush)
		painter.setPen(Qg.QColor(self.gridColor,self.gridColor,self.gridColor))

		# draw the lines
		lines = []
		rect = option.rect
		x,y,r,b = rect.x(),rect.y(),rect.right(),rect.bottom()
		#lines.append(Qc.QLine(x, y, x, b))
		lines.append(Qc.QLine(x, b, r, b))
		#lines.append(Qc.QLine(x, y, r, y))
		#lines.append(Qc.QLine(r, y, r, b))

		painter.drawLines(lines)
		painter.restore()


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
			if CONFIG.NOTE_REDESIGN:
				return junior
			return junior and code not in forceShow

		return [
		    ('hack',          '.',         'str',    False,   {'width':15, 'hidden':True, 'private':True}),
			('id',            '',          'id',     False,   {'hidden':  True}),

		    FilmStripColumn(width=63, hidden=junior),

			('type',          '',          'str',    False,   {'cellClass': NoteIconCell,
		                                                       'cellDelegateClass': qshot.entities.qgrid.IconTextDelegate,
		                                                       'hidden': showHide('type')},
		     ),

		    ('all_the_shit','All the Shit', 'str', False,     {'cellClass': AllShitCell,
		                                                       'cellDelegateClass': AllShitDelegate,
		                                                       'hidden': not junior}),

		    ('project_entity','Project/Entity', 'str',False,  {'cellClass': ProjectEntityCell,
		                                                       'cellDelegateClass': ProjectEntityDelegate,
		                                                       'hidden': showHide('project_entity')}),

		    ('author_date',   'Auth/Date',    'str',False,    {'html': True,
		                                                       'cellClass': AuthorDateSummary,
		                                                       'hidden': showHide('author_date')}),

		    ('projectname',   'Project',   'str',    False,   {'hidden': True}),

			('link_code',     'Entity',    'str',    False,   {'cellClass': EntityCell,
		                                                       'cellDelegateClass': qshot.entities.qgrid.IconTextDelegate,
		                                                       'hidden': True}),

		    task_columns.TaskStepColumn(gridConfig=666, width=20, hidden=showHide('status')),

		    ('author',        '',          'str',    False,   {'hidden': True}),

			('status',        '',          'str',    False,   {'hidden': True,
		                                                       'cellClass': NoteIconCell,
		                                                       'cellDelegateClass': qshot.entities.qgrid.IconTextDelegate}),

			('closed',        '',          'bool',   False,   {'hidden': True}),
		    ('reply_count',   'Replies',   'int',    False,   {'hidden': True,
		                                                       'cellClass': ReplyCell}),
			('created_at',    'Date',      'str',    False,   {'cellClass': DateCell,
		                                                       'hidden': True}),

			('subject',       '',          'str',    True,    {'hidden': showHide('subject')}),
			('content',       '',          'str',    True,    {'wordwrap': True,
		                                                       'lineBreaks': True,
		                                                       'showToolTip': True,
		                                                       'hidden': showHide('content')}),

			#('status',        'S',         'str',   False,   {'cellClass': TaskSummaryCell, 'cellDelegateClass': qshot.entities.qgrid.IconTextDelegate, 'cellContextMenu': task_menu.TaskSummaryMenu}),
			#('to',            '',          'str',    False,    {}),
			]


	def __init__(self, projectname='', junior=False, **swallow):

		_columns_config = self._config(junior)


		_widths = {' ': 0,
		           'author': 57,
		           'author_date': 62,
		           'closed': 45,
		           'content': 287,
		           'created_at': 81,
		           'hack': 0,
		           'id': 35,
		           'link_code': 105,
		           'project_entity': 121,
		           'projectname': 57,
		           'reply_count': 27,
		           'status': 20,
		           'step': 27,
		           'subject': 158,
		           'thumbnail': 84,
		           'type': 27}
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

