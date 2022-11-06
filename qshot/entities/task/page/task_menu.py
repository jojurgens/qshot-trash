from __future__ import print_function
import sys, time
import datetime as dt
import qshot
from qshot import Path, C, api
from qshot.qt import QtGui, QtCore, Qt
import qshot.icons2 as qicons
import qshot.qt.qthelpers as qth
import qshot.config as CONFIG
import qshot.gui.menus
from qshot.actions import create_files_gui

from qshot import loggers

SHOW_EXTRA_SHIT = True


class ViewContextMenu(qshot.gui.menus.ViewContextMenu):
	_log = loggers.getLogger(__name__+'.ViewContextMenu')

	def add_items(self):
		self._log.debug('')
		data = self.first.sourcedata

		if not self.parent_is_subtab():
			if data['link_type'] == 'Shot':
				self.makeAction("Jump to ShotList",
				                self.goToShotPage,
				                icon = qicons.arrow.thin_right_12)
		self.addSeparator()

	def goToShotPage(self, *x):
		shot_ids = [q.sourcedata['shot_id'] for q in self.selected]
		query = ('SELECT sequence_id from Shot '
		         'WHERE id IN (%s) GROUP BY sequence_id') % ','.join(map(str, shot_ids))
		seq_ids = [x['sequence_id'] for x in api.execute_query(query)]

		self.signal_command.emit('setSelectedSequences',
		                         {'jumpToPage': 'Shot',
		                          'project': self.selected[0].sourcedata['project'],
		                          'shot_ids': shot_ids,
		                          'sequences': seq_ids})

	def load_siblings(self, *x):
		shot_ids =  [s.sourcedata['shot_id'] for s in self.selected]
		sidebar = self.parentPage.sidebar
		sidebar.customSearch.checkBox.setVisible(True)
		sidebar.customSearch.setVisible(False)
		sidebar.customSearch.lineEdit.setText('shot_id:%s' % ','.join(map(str,shot_ids)))
		sidebar.customSearch.checkBox.setChecked(True)
		sidebar.accordion_widget.setEnabled(False)
		sidebar._emit_filters_changed()



class _TaskSummaryMenu_base(object):

	_log = loggers.getLogger(__name__+'._TaskSummaryMenu_base')

	def setup_menu(self, parent_menu=None):
		if self.first.sourcedata['entity_type'] == 'Cut':
			print('Cut not supported')
			return

		step = self.columnConfig.step
		DATE = step not in ('breakdown', 'xsheet', 'shoot', 'editorial', 'convert')
		DATE = False
		USER = step not in ('breakdown', 'shoot', 'convert')

		tm = time.time()
		self._log.nag('')
		self.parent_menu = parent_menu or self
		data = self.first.sourcedata

		# Add menuItem with column title
		self.makeAction(step.capitalize(), enabled=False)
		self.addSeparator()

		if (data['entity_type'] == 'Asset'
			or (data['entity_type'] == 'Task'
				and data['link_type'] == 'Asset')):
			create_files_gui.taskMenu_assetFileFolderCommands(self)
			self.addSeparator()

		elif (data['entity_type'] in ('Sequence', 'Shot')
			  or (data['entity_type'] == 'Task'
				  and data['link_type'] in ('Sequence', 'Shot'))):
			create_files_gui.taskMenu_seqFileFolderCommands(self)
			self.addSeparator()

		self._add_statuses(False)
		if data['entity_type'] == 'Shot'\
		   and self.first.kolumnConfig.step == 'shoot':
			return

		if USER:
			self._add_users(False)

		self.parent_menu.addSeparator()

		qth.makeAction(self.parent_menu,
		               'Clear Status',
		               lambda x: self.emit_signal('status', ''))

		if USER:
			qth.makeAction(self.parent_menu,
			               'Clear User',
			               lambda x: self.emit_signal('artist', []))
		self.addSeparator()


		self._log.nag('showed menu in %s'%round(time.time()-tm, 4))

	def emit_signal(self, column, value):
		import qshot.gui.pages.entity_grid_save_refactor as gridsave
		gridsave.emitSaveTaskSignal(self, C.grSave_saveTask, column, value)

	def _add_statuses(self, show_clear=True):
		import qshot.config.tasks as config_tasks
		statuses = config_tasks.get_statuses('Task', self.projectname, self.step)

		for status in statuses:
			qth.makeAction(self.parent_menu,
		                   status.name,
		                   lambda x, code=status.code: self.emit_signal('status', code),
		                   status.icon)

		if show_clear:
			self.parent_menu.addSeparator()
			qth.makeAction(self.parent_menu, 'Clear Status',
			               lambda x: self.emit_signal('status', ''))

	def _add_users(self, show_clear=True):
		import qshot.api as api # lazy import
		import qshot.entities.user.find as user_find # lazy import
		task_users = api.requests.get_users_per_step(
		    self.link_type, self.firstEntity['project_id'], self.step)
		task_user_ids = [u['id'] for u in task_users]

		self.parent_menu.addSeparator()

		for usr in task_users:
			action = qth.makeAction(self.parent_menu,
			                        usr['shortname'],
			                        lambda x, id=usr['id']: self.emit_signal('artist', id),
			                        qicons.shotgun.HumanUser)

		self.parent_menu.addSeparator()
		active_users_subMenu = QtGui.QMenu(self.parent_menu)
		active_users_subMenu.setTitle('Active Users')
		self.parent_menu.addMenu(active_users_subMenu)

		inactive_users_subMenu = QtGui.QMenu(self.parent_menu)
		inactive_users_subMenu.setTitle('Inactive Users')
		self.parent_menu.addMenu(inactive_users_subMenu)

		users = user_find.CachedQueries()
		for usr in users.active:
			if usr['id'] not in task_user_ids:
				qth.makeAction(active_users_subMenu,
				               usr['shortname'],
				               lambda x, id=usr['id']: self.emit_signal('artist', id),
				               qicons.shotgun.HumanUser)

		for usr in users.inactive:
			if usr['id'] not in task_user_ids:
				qth.makeAction(inactive_users_subMenu,
				               usr['name'],
				               lambda x, id=usr['id']: self.emit_signal('artist', id))

		if show_clear:
			self.parent_menu.addSeparator()
			qth.makeAction(self.parent_menu, 'Clear User',
			               lambda x: self.emit_signal('artist', []))

		if CONFIG.debug['show_menu_labels']:
			qth.makeAction(self, 'm-9718')


class TaskSummaryMenu(_TaskSummaryMenu_base,
                      qshot.gui.menus.ViewContextMenu):
	signal_set_task_value = QtCore.pyqtSignal(dict)
	signal_set_task_multiple_values = QtCore.pyqtSignal(dict)

	_log = loggers.getLogger(__name__+'.TaskSummaryMenu')

	def __init__(self, parent, APPX=None, show_task_history=True, *args, **kwargs):
		QtGui.QMenu.__init__(self, parent)
		#self._log.debug('')
		self.parent_menu = self
		self.DICT = self.__dict__
		if APPX:
			self.appx = APPX
		self.selected = parent.getSelected()
		self.selectedItems = parent.getSelectedItems()
		self.single = len(self.selected)==1
		self.first = self.selected and self.selected[0] or {}
		self.firstItem = self.selectedItems and self.selectedItems[0] or None
		self.columnConfig = self.first.kolumnConfig

		# Remove darkened background on disabled menu items
		self._dontDarkenDisabled()

		if self.first:
			self.firstEntity = self.first.sourcedata
			self.entity_type = self.firstEntity['entity_type']
		else:
			self.firstEntity = {}
			self.entity_type = ''

		self.projectname = self.firstEntity['projectname']

		# The following varies depending on whether this is a column in a task grid,
		# or on a TaskSummary column in a grid for Shot, Asset, etc
		if self.entity_type==qshot.constants.DEADLINE_ENTITY_TYPE:
			self.step = ''
			self.link_type = ''
		elif self.entity_type=='Task':
			self.link_type = self.firstEntity['link_type']
			self.step = self.firstEntity['step']
		else:
			self.link_type = self.entity_type
			self.step = self.columnConfig['step']

		self.setup_menu()
		self.addSeparator()

		if show_task_history:
			if 1:
				if self.first.sourcedata['entity_type']=='Task':
					self.makeAction('Show History',
						            self.showHistoryWindow)
				else:
					tasks = [t for t in self.firstEntity[qshot.RELX+'tasks']\
					         if t['step']==self.columnConfig['step']]
					self.makeAction('Show Task History',
						            self.showHistoryWindow,
					                enabled = len(tasks)>0)

		if CONFIG.debug['show_menu_labels']:
			qth.makeAction(self, 'm-9231')


	def showHistoryWindow(self):
		from qshot.apps.history import showEntityHistoryDialog
		if self.first.sourcedata['entity_type']=='Task':
			showEntityHistoryDialog(self.parent(), 'Task',
									self.first.sourcedata['id'])
		else:
			step = self.columnConfig['step']
			tasks = [t for t in self.firstEntity[qshot.RELX+'tasks']\
			         if t['step']==self.columnConfig['step']]
			for task in tasks:
				showEntityHistoryDialog(self.parent(), 'Task',
										task['id'])


class TaskStatusMenu(TaskSummaryMenu):
	_log = loggers.getLogger(__name__+'.TaskStatusMenu')
	def setup_menu(self):
		self._log.debug('')
		self.makeAction('Status', enabled=False)
		self.addSeparator()
		self._add_statuses()


class TaskUserMenu(TaskSummaryMenu):
	_log = loggers.getLogger(__name__+'.TaskUserMenu')
	def setup_menu(self):
		self._log.debug('')
		self.makeAction('User', enabled=False)
		self.addSeparator()
		self._add_users()

class DeadJobTaskMenu(TaskSummaryMenu):
	def setup_menu(self):
		self._log.debug('')
		self.addSeparator()
		self._add_statuses()
		self.addSeparator()
		self.step = self.firstEntity['step']
		self.link_type = 'Shot'
##		self.userSubMenu = QtGui.QMenu(self)
##		self.userSubMenu.setTitle('Users')
##		self.addMenu(self.userSubMenu)
##		self._add_users(self.userSubMenu)