# -*- coding: utf-8-*-

from qshot.qt import QtCore, QtGui
import qshot.lib.helpers as h
import qshot.qgrid.delegates
import qshot.qgrid.columns
import qshot.qgrid.menus
import qshot.gui.datatypes.status

import qshot.qt.icons as qicons
_status_icons = qicons.Shotgun().status

import qshot.config_tasks

class TaskColumn(qshot.qgrid.columns.Column):
	_defaults = {
	    'datatype': 'task',
	    'name': 'task',
	    'nicename': 'task',
	    'cellClass': 123, # defined below
	    'cellDelegateClass': 123, # defined below
	    'cellContextMenu': 123 # defined below
	}

	def contextmenu(self):
		return None

	def save(self):
		pass



class TaskCell(qshot.gui.datatypes.status.StatusCell):
	_lazy = False
##	def __init__(self, rowNum, data, rowData, columnConfig):
##		super(TaskCell, self).__init__(rowNum, data, rowData, columnConfig)

	def set_data(self):
		# first ake sure that this entity actually has any tasks. The tasks attribute
		# isnt't set by sqlalchemy if none exist, so trying to access it on such entities
		# will fire of sql queries for evrey single entity
		tasks = None

		if self._rowSourceData.get('_sql',{}).get('tasks'): # shot
			tasks = self._rowSourceData['_sql']['tasks']
		elif 'tasks' in self._rowSourceData: # cut
			tasks = self._rowSourceData['tasks']

		if not tasks:
			self.value, self.value_display, self.value_sort = None,'',''
			return

		(info, text, status, status_nicename, artist, comment, comment_status,
		 status_icon_or_text, img) =  [], u'',u'',u'',u'',u'',1, '', ''

		step = self._columnConfig.step

		tasks_by_step = dict((t.step, t) for t in tasks)

		task = tasks_by_step.get(step)

##		if step=='light':
##			print self._rowSourceData['tasks'][0].code

		if not task:
			self.value = ''
			self.value_edit = ''
			self.value_display = ''
			return

		tooltip = '%s: '%task['id']

		meta = task.get('meta') or {}

		# task status icon
		if task.status:
			status_icon_or_text, status_nicename = self.get_status_icon(task.status)

		# artist name
		if task.get('usernames'):
			artist = '<b>%s</b>' % task['usernames']

		if status_icon_or_text and artist:
			text = '%s %s' % (status_icon_or_text, artist)
			tooltip += '<b>%s</b> - %s' % (status_nicename, artist)
		elif status_icon_or_text:
			text = status_icon_or_text
			tooltip += '<b>%s</b>' % status_nicename
		elif artist:
			text = artist
			tooltip + artist

		##			task['comment'] = \
		##			    task['comment'] and unicode(task['comment'], 'latin1') or ''
		comment = task['comment'] and unicode(task['comment'], 'latin1') or ''

		if task.get('comment'):
			comment_text = '<br>%s'
			# comment color
			if task['comment_status']=='closed':
				comment_text = '<br><font color=grey>%s</font>'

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
			if task.comment_status=='closed':
				comment_status = comment_status.replace('edited by', 'closed by')
			else:
				comment_status.replace('edited by', 'reopened by')
			info.append(comment_status)

		for k in ('status', 'artist', 'comment'):
			if meta.get(k):
				info.append(gaggaga(k))

		if info:
			tooltip += '<br><br><font color=brown>' + '<br>'.join(info) + '</font>'


		self.value = task
		self.value_edit = comment
		self.tooltip = tooltip
		self.value_display = text


	def get_sort_value(self, what, default=''):
		if not self.value:
			return default
		if what=='assignees':
			if self.value['assignees']:
				return self.value['assignees'][0]['name']
			return default
		elif what=='status':
			return self.value['status']
		else:
			raise KeyError(what)



class TaskDelegate(qshot.qgrid.delegates.BaseDelegate):
	def createEditor(self, parent, option, index):
		if not self.editable:
			return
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
##			cursor = self._editor.textCursor()
##			cursor.setPosition(len(task['comment']))
##			self._editor.setTextCursor(cursor)

	def paint(self, painter, option, index):
		model = index.model()
		item = index.internalPointer()
		data = item.itemData[index.column()]

		self.paintBackground(painter, option, index)

		rect = option.rect
		rect = QtCore.QRect(rect.left(), rect.top(), 111, 88)

		if not data.value_display:
			return # temp hack, tasks not loaded yet

		doc = QtGui.QTextDocument(self)

		doc.setHtml(data['value_display'])
		doc.setTextWidth(option.rect.width())

		if data.get('pixmap'):
			doc.addResource(QtGui.QTextDocument.ImageResource,
			                QtCore.QUrl(data['url']), data['pixmap'])

		ctx = QtGui.QAbstractTextDocumentLayout.PaintContext()

		painter.save()
		painter.translate(option.rect.topLeft());
		painter.setClipRect(option.rect.translated(-option.rect.topLeft()))
		dl = doc.documentLayout()
		dl.draw(painter, ctx)
		painter.restore()


##	def paint(self, painter, option, index, data=None, pth=''):
##		'''Derived from ``camelot.view.controls.delegates.imagedelegate``'''
##		data = data or index.internalPointer().itemData[index.column()]
##
##		if data['isGroupingRow']:
##			return self.paintGroupRow(painter, option, index, data)
##		self.paintBackground(painter, option, index)
##		if data['pixmap']:
##			painter.drawPixmap((option.rect.width() - data['pixmap'].rect().width()) / 2 + option.rect.x(),
##				               option.rect.y() + 3, data['pixmap'])


class TaskMenu(qshot.qgrid.menus.ViewContextMenu):
	set_task_status_sig = QtCore.pyqtSignal(list, unicode)
	set_task_artist_sig = QtCore.pyqtSignal(list, unicode)
	set_task_comment_status_sig = QtCore.pyqtSignal(list, unicode)

	__debug = qshot.loggers.register_logger('qgui.menus.TaskMenu').debug

	def __init__(self, parent, position, step):
		self.__debug('')
		self.step = step
		print 'TaskMenu', parent, position, step
		super(TaskMenu, self).__init__(parent, position)


	def setup_menu(self):
		self.__debug('')
		projectname = self.data.get('projectname', 'solan')

		statuses = qshot.config_tasks.get_statuses('Shot', projectname, self.step)
		artists = qshot.config_tasks.get_artists('Shot', projectname, self.step)

		#shot_ids = [x.sourcedata['id'] for x in self.selected]


		headerIcon = self.first.columnConfig.get('headerIcon')
		if headerIcon:
			step_icon = QtGui.QIcon(headerIcon)
			self.makeAction(self.step, icon=step_icon)
			self.addSeparator()

		if 'tasks' in self.data:
			# todo: status menu refactor
			tasks_by_step = dict((t.step, t) for t in self.data['tasks'])
			task = tasks_by_step.get(self.step, {})
##			if task.get('comment'):
##				if task['comment_status'] == 'closed':
##					self.makeAction('Reopen Comment',
##						            lambda x: self.emit_signal(
##						                'set_task_comment_status', self.step, ids, 'open'),
##						            qicons.view.comments_light,
##						            enabled = (len(self.selected)==1))
##				else:
##					self.makeAction('Close Comment',
##						            lambda x: self.emit_signal(
##						                'set_task_comment_status', self.step, ids, 'closed'),
##						            qicons.view.comments_light,
##						            enabled = (len(self.selected)==1))
##				self.addSeparator()

		for status in statuses:
			self.makeAction(status.name + ' (%s)' % status.code,
			                lambda x, code=status.code: self.emit_signal('set_task_status', code),
			                status.icon.getQIcon())

		if not artists:
			return

		self.addSeparator()

		for name in sorted(artists):
			name = name.split(' ')[0]
			icon = qicons.shotgun.HumanUser
			self.makeAction(name,
			                lambda x, n=name: self.emit_signal('set_task_artist', n),
			                icon)

	def emit_signal(self, what, value):
		selected_task_ids = [s.celldata.value['id'] for s in self.selected]
		#task_ids = [t
		print("emit %s(''%s', %s)" % (what, selected_task_ids, value))
		self.__debug("emit %s(''%s', %s)" % (what, selected_task_ids, value))
		if what=='set_task_comment_status':
			self.set_task_comment_status_sig.emit(selected_task_ids, value)
		elif what=='set_task_status':
			self.set_task_status_sig.emit(selected_task_ids, value)
		elif what=='set_task_artist':
			self.set_task_artist_sig.emit(selected_task_ids, value)

TaskColumn._defaults['cellDelegateClass'] = TaskDelegate
TaskColumn._defaults['cellClass'] = TaskCell
TaskColumn._defaults['cellContextMenu'] = TaskMenu
