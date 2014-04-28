# -*- coding: utf-8-*-
import time
import pprint
import datetime as dt

from qshot.qt import QtCore, QtGui, Qt
import qshot.qt.icons as qicons
import qshot.lib.timedate as timedate
import qshot.lib.helpers as h
import qshot.qgrid.columns
#import qshot.qgrid.data
import qshot.gui.datatypes.status
import qshot.gui.datatypes.thumbnail
import qshot.entities.qgrid
import qshot.entities.task.page.task_menu as task_menu
import qshot.config as QCONFIG
import qshot.config2 as QCONFIG2
import qshot.config_tasks as config_tasks
import qshot.qgrid.config as QGRID_CONFIG2
COLORS = QGRID_CONFIG2.colors

import qshot.loggers
_LOGNAME = qshot.loggers.get_logname(__file__)


class TaskSummaryCell(qshot.gui.datatypes.status.StatusCell):
	'''Data class for the task summary cells that are shown in grids for Shot, Asset, etc.
	This provides a summary of the task, with status, user name, duration and deadline.

	Summary cells are rendered by ``TaskSummaryDelegate``.

	By default summary cells will only show deadlines if the start and/or due date
	is in the current week or the next, *or* the task is overdue.
	'''
	_lazy = False
	pixmaps = {}

	if qshot.loggers.annoying_logging['Model.sort']:
		__debug = qshot.loggers.register_logger(_LOGNAME+'.TaskSummaryCell')
	else:
		__debug = unicode

	def __init__(self, *args, **kwargs):
		super(TaskSummaryCell, self).__init__(*args, **kwargs)
		tasks = self._rowSourceData.get('tasks')

		"""Tasks are usually loaded separately, after the main entities.
		If entity.tasks is set to 'deferred_load', that means we're still waiting
		for the task data to arrive."""
		if tasks != 'deferred_load':
			step = self._columnConfig.step
			tasks_by_step = dict((t['step'], t) for t in tasks)
			task = tasks_by_step.get(step)
			self.value = task
			self.set_data(task)

			#self.value_ = task


	def set_data(self, task=None):
		if not task:
			if not self._rowSourceData['tasks']:
				self.value = None
				return
		self.value = task
		if not task:
			return
		if task['status']:
			status_icon = self.get_icon(task['status'])
			self.PIXMAP(status_icon)
		else:
			self.pixmap = None

		self.set_tooltip(task)

		#self.tooltip = str(task)

##		from random import randint
##		notes = [False, True][randint(0,1)]
##		if notes and 'jj' in __file__:
##			task['note_count'] = randint(1,10)
##		else:
##			task['note_count'] = 0
##		raise Exception('dadadadad')
##		tasks = self._rowSourceData.get('tasks')
##		if tasks=='deferred_load':
##			# task data not loaded yet
##			return ''
##
##		if not tasks:
##			self.value, self.value_display, self.value_sort = None,'',''
##			return
##
##		(info, text, status, status_nicename, artist, comment, comment_status,
##		 status_icon_or_text, img) =  [], u'',u'',u'',u'',u'',1, '', ''
##
##		step = self._columnConfig.step
##		tasks_by_step = dict((t['step'], t) for t in tasks)
##		task = tasks_by_step.get(step)
##
##		if not task:
##			self.value = ''
##			self.value_edit = ''
##			self.value_display = ''
##			return
##
##		meta = task.get('meta') or {}
##		tooltip = ''
##
##		# task status icon
##		if task['status']:
##			try:
##				status_icon_or_text, status_nicename = self.get_icon(task['status'])
##			except:
##				self.get_icon(task['status'])
##
##		# artist name
##		if task.get('usernames'):
##			artist = '<b>%s</b>' % task['usernames']
##
##		if status_icon_or_text and artist:
##			text = '%s %s' % (status_icon_or_text, artist)
##			tooltip += '<b>%s</b> - %s' % (status_nicename, artist)
##		elif status_icon_or_text:
##			text = status_icon_or_text
##			tooltip += '<b>%s</b>' % status_nicename
##		elif artist:
##			text = artist
##			tooltip + artist
##
##		comment = task['comment']# and unicode(task['comment'], 'latin1') or ''
##
##		for k in ('status', 'artist', 'comment'):
##			if meta.get(k):
##				info.append(gaggaga(k))
##
##		if info:
##			tooltip += '<br><br><font color=brown>' + '<br>'.join(info) + '</font>'
##
##		self.value = task
##		self.value_edit = comment
##
##		self.tooltip = tooltip
##		self.value_display = text


	def set_tooltip(self, task):
##		self.tooltip = delegates_scratch.task_tooltip(task)
		if not task:
			return ''
		data = task.copy()
		if data['start_date']:
			datestr, icon = pretty_date(data['start_date'], '%b %d')
			datestr = datestr.replace('\n', '<br>')
			data['start_date_pretty'] = datestr
		else:
			data['start_date_pretty'] = ''

		if data['due_date']:
			datestr, icon = pretty_date(data['due_date'], '%b %d')
			datestr = datestr.replace('\n', '<br>')
			#icon = '<img src="file:///%s" alt="">' % icon
			data['due_date_pretty'] = datestr

		else:
			data['due_date_pretty'] = ''

		data['duration_str'] = data['duration_str'] or ''

		import qshot.qgrid.delegates_scratch as delegates_scratch
		data.update(delegates_scratch.TAGS)
	#	            {tr}{tdr}{f}Project: </strong>{/f}{/td}{td} {projectname}{/td}{/tr}

		html = u'''
	        <table border="0">
	            <tr>
	              <!-- TITLE -->
	              <td valign ="top" colspan=2>
	                  <!-- <img src="[ icon_url_status " width="14" height="14" />
	                  {status}-->
	                  <strong><font size="+1">{code}</strong></font>
	              </td>
	            </tr>
	                {tr}{tdr}{f}Status: </strong>{/f}{/td}{td} {status}{/td}{/tr}
	                {tr}{tdr}{f}Artist: </strong>{/f}{/td}{td} {usernames}{/td}{/tr}
	                {tr}{tdr}{f}Start Date: </strong>{/f}{/td}{td} {start_date_pretty}{/td}{/tr}
	                {tr}{tdr}{f}Due Date: </strong>{/f}{/td}{td} {due_date_pretty}{/td}{/tr}
	                {tr}{tdr}{f}Duration: </strong>{/f}{/td}{td} {duration_str}{/td}{/tr}
	        </table>
	    '''
		if 'jj' in __file__:
			html = html.split('</table>')
			html = html[0] + '{tr}{tdr}{f}Id: </strong>{/f}{/td}{td} {id}{/td}{/tr}</table>'

		self.tooltip = html.format(**data)
		return html


	def get_sort_value(self, what, default=''):
		if not self.value:
			return default
		if what=='assignees':
			what = 'usernames'
			print self._rowSourceData['code'], self.value['usernames'], '#03kd'
			if self.value['usernames']:
				return self.value['usernames']#[0]['name']
			return default

		elif what=='status':
			if self.value['status']:
				return '%02d' % config_tasks.STATUSES[self.value['status']].weight
			else:
				return '666' # show last
		else:
			raise KeyError(what)

	"""
	def __task_comment_decrepated(self):

		if task.get('comment'):
			comment_text = '<br>%s'
			# comment color
##			if task['comment_status']=='closed':
##				comment_text = '<br><font color=grey>%s</font>'

			try:
				text += comment_text % comment
			except Exception as err:
				text += unicode(err)

			# comment tooltip
			if tooltip:
				tooltip += '<br>' + comment_text % comment
			else:
				tooltip = comment_text % comment

			# comment meta
			if meta.get('comment'):
				author_color = 'darkgrey'
				if task['comment_status']=='closed':
					author_color = 'grey'

				edit_date = meta['comment']['date'].strftime("%a, %b %d")
				edit_date = h.time_ago(meta['comment']['date'])
				#edit_date = meta['comment']['date'].strftime("%a, %b %d")

				signature = '<br><font color=%s><b>%s</b>, %s</font>'\
					        % (author_color,
					           meta['comment']['author'],
					           edit_date)
				text += signature
				tooltip += signature
			#text += '<font size=-6><br></font>' + signature
			#tooltip += 'font size=-5><br></font>' + signature
		else:
			tooltip += '         '

		def gaggaga(what):
			return  '<b>%s</b> edited by <b>%s</b>, %s'\
				    % (what.capitalize(),
				       meta[what]['author'],
				       #meta[what]['date'].strftime("%a, %b %d"),
				       h.time_ago(meta[what]['date']))

		if meta.get('comment_status') not in (None, ''):
			comment_status = gaggaga('comment_status')\
			    .replace('<b>Comment_status</b>', 'Comment')
			if task['comment_status']=='closed':
				comment_status = comment_status.replace('edited by', 'closed by')
			else:
				comment_status.replace('edited by', 'reopened by')
			info.append(comment_status)
	"""

SHOW_ALL_TASKS = True
SHOW_ASSIGNED_WAITING = False
SHOW_UNASSIGNED_WAITING = False
SHOW_ASSIGNED_OMIT = False
SHOW_UNASSIGNED_OMIT = False
SHOW_TIME_RANGE = True


class TaskSummaryDelegate(qshot.qgrid.delegates.BaseDelegate):
	__debug = qshot.loggers.register_logger(_LOGNAME+'.TaskSummaryDelegate').debug

	def createEditor(self, parent, option, index):
		self.__debug('')
		if not self.editable:
			# where is this set? Shouldnt be False
			pass

		item = index.internalPointer()
		if item.isGroupingRow:
			return
		self._editor = QtGui.QPlainTextEdit(parent)
		self._editor.setVerticalScrollBarPolicy(QtCore.Qt.ScrollBarAsNeeded)
		self._editor.setHorizontalScrollBarPolicy(QtCore.Qt.ScrollBarAlwaysOff)
		self._editor.setCenterOnScroll(True)
		self._editorType = 'QPlainTextEdit'
		return self._editor

	def setEditorData(self, editor, index):
		print 'no task edit'
		return
		self.__debug('')
		if not self.editable:
			return
		raise Exception('cleanup here')
		itemData = index.internalPointer().itemData[0]
		rowdata = item.itemData[0]._rowdata
		columnconfig = item.itemData[index.column()]._columnConfig
		step = itemData._columnconfig['step']
		task = itemData._rowdata['tasks'][step]
		if task['comment']:
			self._editor.setPlainText(task['comment'])
##			cursor = self._editor.textCursor() / cursor.setPosition(len(task['comment'])) self._editor.setTextCursor(cursor)

##	def paint(self, painter, option, index):
##		model = index.model()
##		item = index.internalPointer()
##		data = item.itemData[index.column()]
##
##		self.paintBackground(painter, option, index)
##
##		rect = option.rect
##		rect = QtCore.QRect(rect.left(), rect.top(), 111, 88)
##
##		if not data.value_display:
##			return # temp hack, tasks not loaded yet
##
##		doc = QtGui.QTextDocument(self)
##
##		doc.setHtml(data['value_display'])
##		doc.setTextWidth(option.rect.width())
##
##		if data.get('pixmap'):
##			doc.addResource(QtGui.QTextDocument.ImageResource,
##			                QtCore.QUrl(data['url']), data['pixmap'])
##
##		ctx = QtGui.QAbstractTextDocumentLayout.PaintContext()
##
##		painter.save()
##		painter.translate(option.rect.topLeft());
##		painter.setClipRect(option.rect.translated(-option.rect.topLeft()))
##		dl = doc.documentLayout()
##		dl.draw(painter, ctx)
##		painter.restore()

	def paint(self, painter, option, index):
		'''Paints an icon on the left of the text'''
		import qshot.entities.task.page.scratch as scratch
		if QCONFIG.debug['reload_paint_task']:
			reload(scratch)

		task_display_options_HACK_HACK_HACK = {
		    'show_all_tasks': SHOW_ALL_TASKS,
		    'show_assigned_waiting': SHOW_ASSIGNED_WAITING,
		    'show_unassigned_waiting': SHOW_UNASSIGNED_WAITING,
	        'show_assigned_omit': SHOW_ASSIGNED_OMIT,
		    'show_unassigned_omit': SHOW_UNASSIGNED_OMIT,
	        'show_time_range': SHOW_TIME_RANGE}
		scratch.paint(self, painter, option, index, task_display_options_HACK_HACK_HACK)

	def helpEvent(self, event):
		event
#import os; print '\n'.join([k+' '+v for k, v in os.environ.data.items()])

##import os
##from socket import gethostname
##if not os.path.exists('s:/pipeline/logs'):
##    os.mkdir('s:/pipeline/logs')
##FILE = open('s:/pipeline/logs/envvars_'+gethostname()+'.txt', 'w')
##text = ''
##for k, v in os.environ.data.items():
##    text += (k + '\t' + v + '\n')
##FILE.write(text)
##FILE.close()

##import os, socket
##from qshot import Path
##file = Path('s:/pipeline/logs/envvars_' + socket.gethostname() + '.txt')
##file.write('\n'.join([k.ljust(20, '.')+v for k, v in os.environ.data.items()]))


##import os, socket
##from qshot import Path
##Path('s:/pipeline/logs/envvars_' + socket.gethostname() + '.txt')\
##    .write('\n'.join([k.ljust(25, '.')+v for k, v in os.environ.data.items()]))

##		painter.save()
##
##		data = index.internalPointer().itemData[index.column()]
##
##		if data['isGroupingRow']:
##			return self.paintGroupRow(painter, option, index, data)
##
##		self.paintBackground(painter, option, index)
##
##		if data.get('pixmap'):
##			painter.drawPixmap((option.rect.left() + 2),
##			                   option.rect.y()+2, data['pixmap'])
##
##		fontColor = QtGui.QColor(*COLORS['text'][1])
##		painter.setPen(fontColor.toRgb())
##
##		r = option.rect
##		if r.width() > 27:
##			painter.drawText(r.x() + 22,
##				             r.y() + 2,
##				             r.width() - 6,
##				             r.height() - 2,
##				             Qt.AlignLeft | Qt.AlignTop,
##				             data['value']['usernames'])
####		elif r.height() > 30 and r.width() > 30:
####			painter.drawText(r.x() + 2,
####				             r.y() + 20,
####				             r.width() - 6,
####				             r.height() - 2,
####				             Qt.AlignLeft | Qt.AlignTop,
####				             data['value_display'])
##		# this is custom. The above is ame as IconTextDelegate
##		painter.restore()
##		self.drawGrid(painter, option, index)



class StatusCell(qshot.qgrid.data.Cell):
	_listOfShit = dict((st.code, st) \
	                 for st in qshot.config_tasks.get_statuses('', '',  ''))
	_pixmaps = {}

	def set_data(self):
		data = self._rowSourceData.get(self._columnConfig.code)
		self.value = data and data or ''
		if self.value in self._listOfShit:
			self.value_display = self._listOfShit[self.value].name
			self.value_sort = self._listOfShit[self.value].weight
		else:
			self.value_display = self.value

		img = self._listOfShit.get(self.value)
		entity = self._listOfShit.get(self.value)
		if entity:
			self.pixmap = self.PIXMAP(entity['icon'])
		else:
			self.pixmap = ''

	def PIXMAP(self, icon):
		if str(icon) not in self._pixmaps:
			self._pixmaps[str(icon)] = icon.getQPixmap()
		return self._pixmaps[str(icon)]



class StepCell(StatusCell):
	_listOfShit = dict((st.code, st) \
	                 for st in qshot.config_tasks.get_steps('', '',  ''))
	_pixmaps = {}



class TaskCodeCell(StatusCell):
	_pixmaps = {}
	_icons = {
        'Asset': qicons.shotgun.Asset,
        'Shot': qicons.shotgun.Shot,
        'Sequence': qicons.shotgun.Sequence
    }

	def set_data(self):
		data = self._rowSourceData.get(self._columnConfig.code)
		self.value = data and data or ''
		self.value_sort = self.value
		self.value_display = self.value

		img = self._icons.get(self._rowSourceData['link_type'])
		if img:
			self.pixmap = self.PIXMAP(img)
		else:
			self.pixmap = ''


class TaskDateCell(qshot.qgrid.data.Cell):
	lazy = True
##	def set_data(self):
##		import qshot.entities.task.page.scratch as scratch
##		reloax(scratch)
##		return scratch.set_date(self)
##import datetime as dt
##import qshot.lib.timedate as timedate
##import qshot.qt.icons as qicons

	def set_data(self):
		#re load(timedate)
		self.value = self._rowSourceData.get(self._columnConfig.code)
		self.value_sort = str(self.value)
		#self.value = sourcedata
		self.value_display, icon = pretty_date(self.value)
		if icon:
			self.pixmap = icon.getQPixmap()
##		self.value_sort = self.value
##		if self.value:
##			self.value_display = '%s\n%s' %\
##				(self.value.strftime('%B %d'), timedate.pretty_day(self.value))
##			if self.value == dt.date.today():
##				self.pixmap = qicons.icons.calendar12.getQPixmap()
##			elif self.value < dt.date.today():
##				self.pixmap = qicons.arrow.thin_left_8.getQPixmap()
##			else:
##				self.pixmap = qicons.arrow.thin_right_8.getQPixmap()
##
##		else:
##			self.value_display = ''

		return self.value_display

def pretty_date(date, date_format='%B %d'):
	if not date:
		return '', None
	# TASK DATETIME SCHEMA
	try:
		date_display = '%s\n%s' %\
			    (date.strftime(date_format), timedate.pretty_day(date))
		if date == dt.date.today():
			icon = qicons.icons.calendar12
		elif date < dt.date.today():
			icon = qicons.arrow.thin_left_8
		elif date:
			icon = qicons.arrow.thin_right_8
	except:
		date_display = '%s\n%s' %\
			    (date.strftime(date_format), timedate.pretty_day(date))
		if date == dt.datetime.today():
			icon = qicons.icons.calendar12
		elif date < dt.datetime.today():
			icon = qicons.arrow.thin_left_8
		elif date:
			icon = qicons.arrow.thin_right_8

	return date_display, icon


### merge w project.ProjectDelegate
##class IconTextDelegate(qshot.qgrid.delegates.BaseDelegate):
##	def paint(self, painter, option, index):
##
##		'''Paints an icon on the left of the text'''
####		if data._rowSourceData.get('entity_type')=='Task'\
####		   and data._rowSourceData.get('link_type')=='Shot':
####			font = painter.font()
####			font.setUnderline(True)
####			painter.setFont(font)
##
##
##		painter.save()
##
##		data = index.internalPointer().itemData[index.column()]
##
##		if data['isGroupingRow']:
##			return self.paintGroupRow(painter, option, index, data)
##
##		self.paintBackground(painter, option, index)
##
##		if data.get('pixmap'):
##			painter.drawPixmap((option.rect.left() + 2),
##			                   option.rect.y()+2, data['pixmap'])
##
##		if data._rowSourceData.get('entity_type')=='Note'\
##		   and data._rowSourceData.get('closed'):
##			# closed notes textColor hack
##			fontColor = QtGui.QColor(155,155,155)
##		else:
##			fontColor = QtGui.QColor(*COLORS['text'][1])
##
##		painter.setPen(fontColor.toRgb())
##
##		r = option.rect
##		value = data['value_display']
##		if r.height()<30 and data['_columnConfig']['code'] in ('start_date','due_date'):
##			# cheap hack - dont draw both lines pof text when row height is < 30
##			value = value.split('\n')[0]
##		if r.width() > 50:
##			painter.drawText(r.x() + 22,
##				             r.y() + 2,
##				             r.width() - 6,
##				             r.height() - 2,
##				             Qt.AlignLeft | Qt.AlignTop,
##				             value)
##		elif r.height() > 30 and r.width() > 30:
##			painter.drawText(r.x() + 2,
##				             r.y() + 20,
##				             r.width() - 6,
##				             r.height() - 2,
##				             Qt.AlignLeft | Qt.AlignTop,
##				             value)
##		painter.restore()
##		self.drawGrid(painter, option, index)

class TaskCodeDelegate(qshot.entities.qgrid.IconTextDelegate):
	def paint(self, painter, option, index):
		super(TaskCodeDelegate, self).paint(painter, option, index)
		data = index.internalPointer().itemData[index.column()]
		note_count = data._rowSourceData['note_count']
		if note_count:
			if note_count['open']:
				if note_count['open_todo']:
					note_icon = qicons.qshot.note_yellow_10.getQPixmap()
				else:
					note_icon = qicons.qshot.note_10.getQPixmap()

				painter.drawPixmap((option.rect.x() + option.rect.width() - 15 ),
				                   option.rect.y()+3,  note_icon)

##import os
##os.getenv('USER', os.getenv('USERNAME'))
##class TaskCodeColumn(qshot.qgrid.columns.Column):
##	_defaults = {
##	    'datatype': 'str',
##	    'name': 'code',
##	    'editable': QCONFIG2.permissions.edit['Task.code'],
##	    'nicename': 'Name',
##	    'cellClass': TaskCodeCell,
##	    'cellDelegateClass': TaskCodeDelegate,
##	    'cellContextMenu': None
##	}


class TaskSummaryColumn(qshot.qgrid.columns.Column):
	_defaults = {
	    'datatype': 'task',
	    'name': 'task',
	    'editable': False,
	    'nicename': 'task',
	    'cellClass': TaskSummaryCell,
	    'cellDelegateClass': TaskSummaryDelegate,
	    'cellContextMenu': task_menu.TaskSummaryMenu,
	    'showMenuOnDoubleClick': True
	}

##class TaskThumbnailColumn(qshot.qgrid.columns.Column):
##	_defaults = {
##	    'datatype': 'filmstrip',
##	    'name': 'thumbnail',
##	    'code': 'thumbnail',
##	    'editable': False,
##	    'nicename': 'Thumbnail',
##	    'cellClass': qshot.gui.datatypes.thumbnail.FilmStripCell,
##	    'cellContextMenu': None,
##	    'showMenuOnDoubleClick': False
##	}


### merge this w ProjectStatus and shit
##class TaskStepColumn(qshot.qgrid.columns.Column):
##	_statuses = qshot.config_tasks.get_statuses('', '',  '')
##	_defaults = {
##	    'datatype': 'str',
##	    'code': 'step',
##	    'width': 74,
##	    'name': 'step',
##	    'nicename': 'Step', # clean up this mess, Name is Name, not NiceName BABABABAHWSHSD
##	    #'listValues': [st.name for st in _statuses],
##	    'cellClass': StepCell,
##	    'cellDelegateClass': IconTextDelegate,
##	    'cellContextMenu': None,
##	    'tooltip': 'Pipeline Step'
##	}
##	def __init__(self, *args, **kwargs):
##		super(TaskStepColumn, self).__init__(*args, **kwargs)


### merge this w ProjectStatus and shit
##class TaskStatusColumn(qshot.qgrid.columns.Column):
##	_statuses = qshot.config_tasks.get_statuses('', '',  '')
##	_defaults = {
##	    'datatype': 'str',
##	    'code': 'status',
##	    'width': 69,
##	    'name': 'status',
##	    'nicename': 'Status',
##	    'listValues': [st.name for st in _statuses],
##	    'cellClass': StatusCell,
##	    'cellDelegateClass': IconTextDelegate,
##	    'cellContextMenu': task_menu.TaskStatusMenu,
##	    'showMenuOnDoubleClick': True
##	    #'cellContextMenu': TaskStatusMenu
##	}
####	def __init__(self, *args, **kwargs):
####		super(TaskStatusColumn,  self).__init__(*args, **kwargs)
####		#if self.editable is False:
####		self.cellContextMenu =  None


### merge this w ProjectStatus and shit
##class TaskUserColumn(qshot.qgrid.columns.Column):
##	_defaults = {
##	    'datatype': 'str',
##	    'code': 'usernames',
##	    'width': 69,
##	    'name': 'usernames',
##	    'nicename': 'Artist',
##	    #'listValues': [st.name for st in _statuses],
##	    #'cellClass': StatusCell,
##	    #'cellDelegateClass': IconTextDelegate,
##	    'cellContextMenu': task_menu.TaskUserMenu,
##	    'showMenuOnDoubleClick': True
##	    #'cellContextMenu': TaskStatusMenu
##	}