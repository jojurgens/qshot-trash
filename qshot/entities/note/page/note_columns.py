import time, os, sys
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

IS_DEV = False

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
				datestr = '%s<br>%s' % (d.strftime('%b %d'), h.time_ago(d))
			except:
				pass
		#self.value = d.strftime('%b %d')

		if self._rowSourceData['closed']:
			self.value_display = '<font color=grey>A%s<br>%s</font>' % (author, datestr)
		else:
			self.value_display = '%s<br><font color=grey>B%s</font>' % (author, datestr)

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

from qshot.qt.color import Color2
class ContentCell(qshot.qgrid.data.Cell):
	grey = Color2('grey')
	_lazy = True
	def set_data(self):
##		super(ContentCell, self).set_data()
##		if self._rowSourceData['closed']:
##			self.textColor = self.grey
		tm = time.time()
		if self._rowSourceData['content']:
			if self._rowSourceData['closed']:
				self.value_display = '<font color=grey>%s</font>' \
				    % self._rowSourceData['content']
			else:
				self.value_display = self._rowSourceData['content']
		else:
			self.value_display = ''

		self._time = time.time()-tm
		return self.value_display
##	setGridDatax = set_data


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
			('id',            '',          'id',     False,   {'hidden':  True}),

		    FilmStripColumn(width=63, hidden=junior),

			('type',          '',          'str',    False,   {'cellClass': NoteIconCell,
		                                                       'cellDelegateClass': qshot.entities.qgrid.IconTextDelegate}),

		    ('project_entity','Project/Entity', 'str',False,      {'cellClass': ProjectEntityCell,
		                                                       'cellDelegateClass': ProjectEntityDelegate,
		                                                       'hidden': showHide('project_entity')}),
		    ('author_date',   'Auth/Date',    'str',False,   {'html': True,
		                                                      'cellClass': AuthorDateSummary,
		                                                      'hidden': showHide('author_date')}),

		    ('projectname',   'Project',   'str',    False,   {'hidden': True}),

			('link_code',     'Entity',    'str',    False,    {'hidden': True,
		                                                       'cellClass': EntityCell,
		                                                       'cellDelegateClass': qshot.entities.qgrid.IconTextDelegate}),
##			('assets',     '',    'str',    False,    {'hidden':True}),
##			('shots',      '',    'str',    False,    {'hidden':True}),
##			('tasks',      '',    'str',    False,    {'hidden':True}),

		    task_columns.TaskStepColumn(gridConfig=666, width=(20,20)[junior]),
		    ('author',        '',          'str',    False,    {'hidden': not junior}),

			('status',        '',          'str',    False,    {'hidden': True,
		                                                        'cellClass': NoteIconCell,
		                                                        'cellDelegateClass': qshot.entities.qgrid.IconTextDelegate}),

			('closed',        '',          'bool',    False,    {'hidden': True}),
		    ('reply_count',   'Replies',   'int',    False,    {'hidden': True,
		                                                        'cellClass': ReplyCell}),
			('created_at',    'Date',      'str',    False,    {'cellClass': DateCell,
		                                                        'hidden': not junior}),

			('subject',       '',          'str',    True,    {}),
			('content',       '',          'str',    True,    {'wordwrap': True,
		                                                       'html': True,
		                                                       'cellClass': ContentCell,
		                                                       #'goddamnColorHack__setColorBasedOnValue': True,
		                                                       'lineBreaks': True,
		                                                       'showToolTip': True,
		                                                       'hidden': showHide('content')}),

			#('status',        'S',         'str',   False,    {'cellClass': TaskSummaryCell, 'cellDelegateClass': qshot.entities.qgrid.IconTextDelegate, 'cellContextMenu': task_menu.TaskSummaryMenu}),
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


	def get_nicename(self, name): # not touched
		return ' '.join([x.capitalize() for x in name.split('_')])