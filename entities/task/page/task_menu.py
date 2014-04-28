import time
from qshot.qt import QtGui, QtCore, Qt
import qshot.qt.icons as qicons
import qshot.entities.user.find as find
import qshot.qgrid.menus

import qshot.loggers
_LOGNAME = qshot.loggers.get_logname(__file__)

class TaskSummaryMenu(qshot.qgrid.menus.ViewContextMenu):
	signal_set_task_status = QtCore.pyqtSignal(str, list, unicode)
	signal_set_task_artist = QtCore.pyqtSignal(str, list, int)
	signal_set_taskcomment_status = QtCore.pyqtSignal(str, list, unicode)

	__debug = qshot.loggers.register_logger(_LOGNAME+'.TaskSummaryMenu').debug

	def __init__(self, parent, position_DECREPATED, selected, columnConfig):
		QtGui.QMenu.__init__(self, parent)
		self.__debug('')
		self.DICT = self.__dict__
		self.selected = selected
		self.single = len(selected)==1
		self.first = selected and selected[0] or {}
		self.first = selected and selected[0] or {}
		self.columnConfig = columnConfig

		if self.first:
			self.data = self.first.sourcedata
		else:
			self.data = {}

		self.projectname = self.data['projectname']

		# te following varies depending on whether this is a column in a task grid,
		# or on a TaskSummary column in a grid for Shot, Asset, etc
		if self.data['entity_type']=='Task':
			self.link_type = self.data['link_type']
			self.step = self.data['step']
		else:
			self.link_type = self.data['entity_type']
			self.step = self.columnConfig['step']

		self.setup_menu()


	def setup_menu(self):
		tm = time.time()
		self.__debug('')
		self.add_header_icon()
		self.add_statuses()
		self.add_users()

		self.__debug('showed menu in %s'%round(time.time()-tm, 4))
		print('showed menu in %s'%round(time.time()-tm, 4))

	def add_header_icon(self):
		headerIcon = self.first.columnConfig.get('headerIcon')
		if headerIcon:
			step_icon = QtGui.QIcon(headerIcon)
			self.makeAction(self.step, icon=step_icon)
			self.addSeparator()

	def emit_signal(self, what, value):
		self.__debug('')

		entities = []
		for ent in self.selected:
			ent = ent['sourcedata']
			if 'tasks' in ent:
				tasks_by_step = dict((t['step'], t) for t in ent['tasks'])
			else:
				tasks_by_step = {}

			if self.step in tasks_by_step:
				entities.append(('Task', tasks_by_step[self.step]['id']))
			else:
				entities.append((ent['entity_type'], ent['id']))

		if what=='set_task_comment_status':
			self.signal_set_taskcomment_status.emit(self.step, entities, value)
		elif what=='set_task_status':
			self.signal_set_task_status.emit(self.step, entities, value)
		elif what=='set_task_artist':
			self.signal_set_task_artist.emit(self.step, entities, value)


	def add_statuses(self):
		statuses = qshot.config_tasks.get_statuses('Shot', self.projectname, self.step)

		for status in statuses:
			self.makeAction(status.name + ' (%s)' % status.code,
		                    lambda x, code=status.code: self.emit_signal('set_task_status', code),
		                    status.icon.getQIcon())

	def add_users(self):
		import qshot.entities.user.find as find
		users = find.get_step_users(self.link_type, self.projectname, self.step)

		task_users = find.get_step_users(self.link_type, self.projectname, self.step)
		task_user_ids = [u['id'] for u in task_users]

		self.addSeparator()

		for usr in task_users:
			action = self.makeAction2(self,
				                      usr['shortname'],
				                      lambda x, id=usr['id']: self.emit_signal('set_task_artist', id),
				                      qicons.shotgun.HumanUser)

		self.addSeparator()
		active_users = QtGui.QMenu(self)
		active_users.setTitle('Active Users')
		self.addMenu(active_users)

		inactive_users = QtGui.QMenu(self)
		inactive_users.setTitle('Inactive Users')
		self.addMenu(inactive_users)

		import qshot.entities.user.find as user_find
		users = user_find.CachedQueries()
		for usr in users.active:
			if usr['id'] not in task_user_ids:
				self.makeAction2(active_users,
					             usr['shortname'],
					            lambda x, id=usr['id']: self.emit_signal('set_task_artist', id),
					            qicons.shotgun.HumanUser)

		for usr in users.inactive:
			if usr['id'] not in task_user_ids:
				self.makeAction2(inactive_users,
					             usr['name'],
					            lambda x, id=usr['id']: self.emit_signal('set_task_artist', id))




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


class TaskStatusMenu(TaskSummaryMenu):
	__debug = qshot.loggers.register_logger(_LOGNAME+'.TaskStatusMenu').debug
	def setup_menu(self):
		self.__debug('')
		self.add_header_icon()
		self.add_statuses()

class TaskUserMenu(TaskSummaryMenu):
	__debug = qshot.loggers.register_logger(_LOGNAME+'.TaskUserMenu').debug
	def setup_menu(self):
		self.__debug('')
		self.add_header_icon()
		self.add_users()