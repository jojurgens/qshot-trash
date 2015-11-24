import sys, time
import datetime as dt
from qshot.qt import QtGui, QtCore, Qt
import qshot.icons2 as qicons
import qshot.qt.qthelpers as qth
import qshot.config as CONFIG
import qshot.api.db as db
from qshot import Path
import qshot.qgrid.menus
import qshot.gui.menus

import qshot.loggers
_LOGNAME = qshot.loggers.get_logname(__file__)

SHOW_EXTRA_SHIT = True

"""
asset actions refactor
def file_operations_menu(self, parent_menu=None, task_specific=True):
	import qshot.programs.maya.maya_overrides as maya_overrides
	maya_overrides.file_operations_menu(self, parent_menu)
"""



def sm_comp_actions(parent_menu_entity_type, menu, data):
	self = menu
	def _add_solan_comp_shit(self, data):
		if parent_menu_entity_type=='Task' and data['step'] not in ('comp','cleanup'):
			return
		else:
			import qshot.programs.dragon.paths as take_paths
			data = dict((str(k),v) for k,v in data.items())
			data['shotname'] = data['code'][:13]
			data['seqname'] = data['code'][:6]

			try:
				paths = take_paths.get_paths(**data)
			except Exception as err:
				qth.makeAction(menu, "Error 38382: "+repr(err), enabled=False)
				return

			comp_files, cleanup_files = [],[]
			comp_dir_exists = paths['comp_dir'].exists()

			if comp_dir_exists:
				comp_files = [f for f in paths['comp_dir'].files('*.nk') if 'cleanup' not in f]# and 'carl' not in f.lower() and 'eva' not in f.lower()]
				cleanup_files = [f for f in paths['comp_dir'].files('*.nk')]#  if 'cleanup' in f or ('carl' in f.lower() or 'eva' in f.lower())]

			def nukeActions(parent, what, icon, files, nuke_versions):
				for v in nuke_versions:
					if not v:
						parent.addSeparator()
					else:
						nuke_version, nukeX, assist = v
						nukeXstr = ['','X'][nukeX]
						label = 'Nuke'
						if assist:
							label = 'Nuke {nuke_version} Assist'.format(**locals())
						else:
							label = 'Nuke{nukeXstr} {nuke_version}'.format(**locals())

##						args = {'nv': nuke_version, 'nx': nukeX, 'ass': assist, 'ff'=comp_files[-1]}
##						qth.makeAction(parent, label,
##						    lambda nv=nuke_version, nx=nukeX, ass=assist, ff=comp_files[-1]: \
##						    solan_nukeshit('open_nukecomp', nv, nx, ass, ff),
##							           icon = icon)
						args = [files[-1], nuke_version, nukeX, assist]
						qth.makeAction(parent, label,
						               lambda x, args=args: solan_nukeshit('startfile', *args),
						               icon = icon)

##			for label, files, what, icon, nuke in [
##			    ('Launch Nuke Comp','open_nukecomp' comp_files,
##			     qicons.logos.nuke8, qicons.apps.nuke_green),
##			    ('Launch Nuke Cleanup','open_nukecomp' comp_files)]:
			if comp_files:
				nukeMenu = QtGui.QMenu(self)
				nukeMenu.setTitle('Launch Nuke Comp')
				nukeMenu.setIcon(qicons.logos.nuke8.QIcon)
				menu.addMenu(nukeMenu)
				nukeActions(nukeMenu, 'open_nukecomp', qicons.logos.nuke8, comp_files,
				            ((8,False, False), (8,True,False), None,
				             (9,False, False), (9,True,False)))
			else:
				qth.makeAction(menu, "Create Nuke Comp",
				               lambda *x: solan_create_compshit('comp', data, paths),
				               icon = qicons.apps.nuke_new)

			if cleanup_files:
				nukeMenu = QtGui.QMenu(self)
				nukeMenu.setTitle('Launch Nuke Cleanup')
				nukeMenu.setIcon(qicons.apps.nuke_green.QIcon)
				menu.addMenu(nukeMenu)
				nukeActions(nukeMenu, 'open_nukecomp', qicons.apps.nuke_green, cleanup_files,
				            ((8,False, False), (8,True,False), None,
				             (9,False, False), (9,True,False), (9,False,True)))
			else:
				qth.makeAction(menu, "Create Nuke Cleanup",
				               lambda *x: solan_create_compshit('cleanup', data, paths),
				               icon = qicons.apps.nuke_green_new)

			menu.addSeparator()
			qth.makeAction(menu, "Open Comp Folder",
			               lambda *x: solan_nukeshit('open_compdir', paths),
			               icon = qicons.folders.folder_nuke,
			               enabled = comp_dir_exists)
			qth.makeAction(menu, "Open Comp Output",
			               lambda *x: solan_nukeshit('open_comp_outdir', paths),
			               icon = qicons.folders.folder_imseq,
			               enabled = paths['output_comp_root'].exists())
			qth.makeAction(menu, "Open Plate Folder",
			               lambda *x: solan_nukeshit('open_platedir', paths),
			               icon = qicons.folders.folder_imseq,
			               enabled = paths['plate_dir'].parent.parent.exists())

			if qshot.EXECUTABLE == 'nuke':
				self.addSeparator()
				qth.makeAction(menu, "Load Footage",
					           lambda *x: load_footage(self),
					           icon = qicons.logos.nuke8)
				qth.makeAction(menu, "Open Template",
					           lambda *x: open_template('comp'),
					           icon = qicons.logos.nuke8)



			if parent_menu_entity_type=='Task':
				scene_dir_exists = True
				if 'smunit' not in paths['scene_dir']:
					scene_dir_exists = paths['scene_dir'].exists()
				qth.makeAction(menu, "Open Take Folder",
				               lambda *x: solan_nukeshit('open_takedir', paths),
				               icon = qicons.apps.dragon_framefolder_16,
				               enabled = scene_dir_exists)
			menu.addSeparator()
		return data


	def solan_create_compshit(what, data, paths):
		from qshot import Path, LoggedInUser
		if what == 'comp':
			templates = Path(r'C:\qvisten\solan2\footage\templates').files('solan2_comp_template_v0*.nk')
			target = paths['comp_dir'] / data['shotname']+'_comp_v001_%s.nk' % LoggedInUser.signature
		else:
			templates = Path(r'C:\qvisten\solan2\footage\templates').files('solan2_cleanup_template_v0*.nk')
			target = paths['comp_dir'] / data['shotname']+'_cleanup_v001_%s.nk' % LoggedInUser.signature

		templates[-1].copy(target)
		_launch_nukecomp(target)
		target.touch()

	def _launch_nukecomp(filepath, nukeversion=9, nukeX=False, assist=False):
		nukeX = ['', ' --nukex '][nukeX]
		assist = ['', ' --nukeassist '][assist]
		cmd = ('set NUKE_PATH=S:\\pipeline\\qscripts\\qscripts_current\\qscripts\\apps\\nuke\n'
		       'set FOUNDRY_LICENSE_FILE=\\\\qlicense\\license\\foundry_client.lic\n'
		       'C:\\qvisten_pipeline\\programfiles\\Nuke{nukeversion}'
		       '\\Nuke{nukeversion}.0.exe {nukeX}{assist} "{filepath}"').format(**locals())
		bat = Path().tempfile(suffix='.bat').write(cmd)
		import subprocess
		subprocess.Popen(bat)

	def solan_nukeshit(what, filepath, nukeversion=8, nukeX=False, assist=False):
		def open_dir(path):
			if not path.exists():
				reply = QtGui.QMessageBox.question(parent(),
				                                   'Folder Missing',
				                                   'The folder %s could does not exist. Do you want to create it?'%path,
				                                   QtGui.QMessageBox.Yes | QtGui.QMessageBox.No,
				                                   QtGui.QMessageBox.No)
				if reply==QtGui.QMessageBox.Yes:
					path.mkdir()
				else:
					return
			path.startfile()
		print locals()
		if what in ('startfile'):
			_launch_nukecomp(filepath, nukeversion, nukeX, assist)
		elif what=='open_compdir':
			open_dir(filepath['comp_dir'])
		elif what=='open_comp_outdir':
			open_dir(filepath['output_comp_root'])
		elif what=='open_platedir':
			open_dir(filepath['plate_dir'].parent.parent)
		elif what=='open_takedir':
			open_dir(filepath['scene_dir'])
		else:
			raise ArithmeticError(what)

	_add_solan_comp_shit(self, data)

	def load_footage(self):
		data = self.firstEntity()
		import qshot.sm.nuke.load_takes_comp as load
		reload(load)
		load.main(data['projectname'], data['code'])

	def open_template(self, what='comp'):
		import nuke
		nuke.scriptOpen(r"G:\hakkebakke\footage\templates\hakkebakke_comp_template_v001.nk")

# task menu, version menu, are almost the same
class ViewContextMenu(qshot.gui.menus.ViewContextMenu):

	__logname = 'qgui.menus.ViewContextMenu'
	__debug = qshot.loggers.register_logger(__logname).debug
	__signal = qshot.loggers.register_logger(__logname+'.signals').warn

	def add_items(self):
		self.__debug('')
		data = self.first.sourcedata

		if not self.parent_is_subtab():
			if data['link_type'] == 'Shot':
				self.makeAction("Jump to ShotList",
				                self.jump_to_shotlist,
				                icon = qicons.arrow.thin_right_12)

		if data['link_type']=='Shot' and data['projectname']=='solan2':
			sm_comp_actions('Task', self, data)
		self.addSeparator()


	def jump_to_shotlist(self, *x):
		shot_ids = [q.sourcedata['shot_id'] for q in self.selected]
		query = ('SELECT sequence_id from Shot '
		         'WHERE id IN (%s) GROUP BY sequence_id') % ','.join(map(str, shot_ids))
		seq_ids = [x['sequence_id'] for x in db.execute(query)]

		self.signal_command.emit('jump_to', {'what': 'Shot',
		                                     'shot_ids': shot_ids,
		                                     'sequences': seq_ids})

	def load_siblings(self, *x):
		shot_ids =  [s.sourcedata['shot_id'] for s in self.selected]
		sidebar = self.parent_page().daddy.sidebar
		sidebar.customSearch.checkBox.setVisible(True)
		sidebar.customSearch.setVisible(False)
		sidebar.customSearch.lineEdit.setText('shot_id:%s' % ','.join(map(str,shot_ids)))
		sidebar.customSearch.checkBox.setChecked(True)
		sidebar.accordion_widget.setEnabled(False)
		sidebar._emit_filters_changed()

	def parent_page(self):
		# hacky
		return self.parent().CONTROLLER.parent()

	def parent_is_subtab(self):
		page = self.parent_page()
		return page.config_page['is_subtab']




class _TaskSummaryMenu_base(object):

	__debug = qshot.loggers.register_logger(_LOGNAME+'._TaskSummaryMenu_base').debug

	def setup_menu(self, parent_menu=None):
		if self.first.sourcedata['entity_type'] == 'Cut':
			print 'Cut not supported'
			return

		step = self.columnConfig.step
		DATE = step not in ('breakdown', 'xsheet', 'shoot', 'editorial', 'convert')
		USER = DATE

		tm = time.time()
		self.__debug('')
		self.parent_menu = parent_menu or self
		data = self.first.sourcedata

		# solan comp shit
		if step in ('comp','cleanup') and data['projectname']=='solan2':
			task = [t for t in data['tasks'] if t['step'] == step]
			if task:
				sm_comp_actions('Task', self, task[0])

		# asset actions refactor
		# file_operations_menu(self, parent_menu)
		if (data['entity_type'] == 'Asset'
		    or data['entity_type'] == 'Task'
		    and data['link_type'] == 'Asset')\
		   and data['projectname'] != 'hakkebakke':
			import qshot.entities.asset.asset_menus as asset_menus
			asset_menus.taskmenu_asset_commands(self, parent_menu)
			self.addSeparator()

##		if data['entity_type'] == 'Shot'\
##		   and self.first.columnConfig.step == 'shoot':
##
##			import qshot.entities.shot.page.shot_actions as shot_actions
##			qth.makeAction(self, 'Approve Shoot',
##			               lambda *x: shot_actions.approve_shoot(self),
##			               qicons.shotgun.apr,
##			               enabled=len(self.selected)==1)
##
##			qth.makeAction(self, 'Finish Shoot',
##			               lambda *x: shot_actions.finish__shoot(self),
##			               qicons.qshot.sg_task,
##			               enabled=len(self.selected)==1)
##			return


		if DATE:
			self._build_datewidget()

		self._add_statuses(False)
		if data['entity_type'] == 'Shot'\
		   and self.first.columnConfig.step == 'shoot':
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

##		if step=='breakdown':
##			def set_breakdown_date(*x):
##				import qshot.entities.task.page.scratch as scratch
##				reload(scratch)
##				scratch.set_breakdown_date(self.selected)
##			qth.makeAction(self,
##	                       'Set breakdown date to today',
##	                       set_breakdown_date,
##	                       qicons.view.calendar)


		self.__debug('showed menu in %s'%round(time.time()-tm, 4))

	def _build_solan_breakdown_date(self):
		1

	def _build_datewidget(self):
		import qshot.entities.task.page.task_summary as task_summary
		task_summary._build_datewidget(self)

##		def on_set_date(x):
##			self.close()
##			self.emit_signal(None, None, x)
##		submenu = QtGui.QMenu(self)
##		submenu.setTitle("Dates")
##		submenu.setIcon(qicons.view.calendar.getQIcon())
##		self.addMenu(submenu)
##
##		if self.data['entity_type']=='Task':
##			self.form = Ui_Form(submenu, **self.data)
##		else:
##			#start_date, due_date = None, None
##
##			if len(self.selected)==1:
##				step = self.columnConfig.step
##				tasks = [t for t in self.data['tasks'] if t['step']==step]
##				if tasks:
##					#	start_date, due_date = tasks[0]['start_date'], tasks[0]['due_date'],
##					data = dict((str(k),v) for k, v in tasks[0].items())
##					self.form = Ui_Form(submenu, **data)
##				else:
##					self.form = Ui_Form(submenu)
##					submenu.setDisabled(True)
##			else:
##				self.form = Ui_Form(submenu)
##				# todo: assert that tasks exist, dim if not
##
##
##		self.form.signal_set_task_multiple_values.connect(on_set_date)
##		#self.form.signal_set_task_multiple_values.connect(lambda x: self.close())
##
##		wac=QtGui.QWidgetAction(submenu)
##		wac.setDefaultWidget(self.form)
##		submenu.addAction(wac)
##		self.parent_menu.addSeparator()

##	def add_header_icon(self):
##		headerIcon = self.first.columnConfig.get('headerIcon')
##		if headerIcon:
##			step_icon = QtGui.QIcon(headerIcon)
##			self.makeAction(self.step, icon=step_icon)
##			self.addSeparator()

	def emit_signal(self, key, value, multiple=None):
		self.__debug('')

		entities = []
		for item in self.selectedItems:
			ent = item.itemRowSourceData
			if 'tasks' in ent:
				tasks_by_step = dict((t['step'], t) for t in ent['tasks'])
			else:
				tasks_by_step = {}

			if self.step in tasks_by_step:
				entities.append(('Task', tasks_by_step[self.step]['id']))
			else:
				entities.append((ent['entity_type'], ent['id']))


		args = {'entities':entities,
		        'step': self.step,
		        'key': key, # need this for backward comp with grid.inject_task
		        'value': value, # need this for backward comp with grid.inject_task
		        'values': {key: value}}
		if multiple:
			#raise Exception('not tested')
			args['values'] = multiple
			self.parent_menu.signal_set_task_multiple_values.emit(args)
		else:
			self.parent_menu.signal_set_task_value.emit(args)


	def _add_statuses(self, show_clear=True):
		statuses = qshot.config_tasks.get_statuses('Task', self.projectname, self.step)
		if self.first.sourcedata.get('pivotGridMappingHackBang')\
		   or self.columnConfig.code.startswith('str'):
			# hakke assets hack bohahaha
			stats = dict((st.code, st) for st in statuses)
			stats2 = []
			for k in ('wtg','rev','rej','apr','omt'):
				stats2.append(stats[k])
				statuses = stats2
		for status in statuses:
			key = 'status'
			# shitty hackbang to make this work w asset custom approvals on hakke
			mapTo = self.columnConfig.get('mapTo', None)
			if mapTo:
				key = mapTo
			elif self.first.sourcedata.get('pivotGridMappingHackBang'):
				def saveHackBang(status):
					import qshot.entities.hakketasks.page.hakketasks_read as read
					reload(read);print 'reload setApproval'
					read.setApproval(self, self.selectedEntities(),
					                             self.columnConfig.code, status)

				qth.makeAction(self.parent_menu,
			                   status.name,
			                   lambda x, code=status.code: saveHackBang(code),
			                   status.icon)
				continue
			qth.makeAction(self.parent_menu,
		                   status.name,
		                   lambda x, code=status.code: self.emit_signal(key, code),
		                   status.icon)

		if show_clear:
			self.parent_menu.addSeparator()
			qth.makeAction(self.parent_menu, 'Clear Status',
			               lambda x: self.emit_signal('status', ''))

	def _add_users(self, show_clear=True):
		import qshot.entities.user.find as user_find
##		users = find.get_step_users(self.link_type, self.projectname, self.step)
##
##		task_users = find.get_step_users(self.link_type, self.projectname, self.step)
		import qshot.api.task as api_task
		task_users = api_task.get_users_per_step(self.link_type, self.projectname, self.step)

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


#class TaskSummaryMenu(_TaskSummaryMenu_base, qshot.qgrid.menus.ViewContextMenu):
class TaskSummaryMenu(_TaskSummaryMenu_base,
                      qshot.gui.menus.ViewContextMenu):
	signal_set_task_value = QtCore.pyqtSignal(dict)
	signal_set_task_multiple_values = QtCore.pyqtSignal(dict)

	__debug = qshot.loggers.register_logger(_LOGNAME+'.TaskSummaryMenu').debug

	def __init__(self, parent, position_DEPRECATED, selected, columnConfig,
	             show_task_history=True):
		QtGui.QMenu.__init__(self, parent)
		self.__debug('')
		self.parent_menu = self
		self.DICT = self.__dict__
		self.selected = selected
		self.selectedItems = parent.getSelectedItems()
		self.single = len(selected)==1
		self.first = selected and selected[0] or {}
		self.firstItem = self.selectedItems and self.selectedItems[0] or None
		self.columnConfig = columnConfig

		if self.first:
			self.data = self.first.sourcedata
		else:
			self.data = {}

		self.projectname = self.data['projectname']

		# The following varies depending on whether this is a column in a task grid,
		# or on a TaskSummary column in a grid for Shot, Asset, etc
		if self.data['entity_type']=='Task':
			self.link_type = self.data['link_type']
			self.step = self.data['step']
		else:
			self.link_type = self.data['entity_type']
			self.step = self.columnConfig['step']

		self.setup_menu()
		self.addSeparator()

		if show_task_history:
			try:
				if self.first.sourcedata['entity_type']=='Task':
					self.makeAction('Show History',
					                self.SHOW_HISTORY_FUCK_YEAH)
				else:
					tasks = [t for t in self.first.sourcedata['tasks']\
					         if t['step']==self.columnConfig['step']]
					self.makeAction('Show Task History',
					                self.SHOW_HISTORY_FUCK_YEAH,
					                enabled = len(tasks)>0)
			except:
				pass

		if CONFIG.debug['show_menu_labels']:
			qth.makeAction(self, 'm-9231')


	def SHOW_HISTORY_FUCK_YEAH(self):
		import qshot.gui.misc as misc
		if self.first.sourcedata['entity_type']=='Task':
			misc.SHOW_HISTORY_FUCK_YEAH(self.parent(), 'Task', self.first.sourcedata['id'])
		else:
			step = self.columnConfig['step']
			tasks = [t for t in self.first.sourcedata['tasks']\
			         if t['step']==self.columnConfig['step']]
			for task in tasks:
				misc.SHOW_HISTORY_FUCK_YEAH(self.parent(), 'Task', tasks[0]['id'])

class TaskStatusMenu(TaskSummaryMenu):
	__debug = qshot.loggers.register_logger(_LOGNAME+'.TaskStatusMenu').debug
	def setup_menu(self):
		self.__debug('')
		#self.add_header_icon()
		self._add_statuses()

class TaskUserMenu(TaskSummaryMenu):
	__debug = qshot.loggers.register_logger(_LOGNAME+'.TaskUserMenu').debug
	def setup_menu(self):
		self.__debug('')
		#self.add_header_icon()
		self._add_users()


class TaskDateMenu(TaskSummaryMenu):
	#def __init__(self, parent, position_DEPRECATED, selected, columnConfig,
	#             show_task_history=True):
	def setup_menu(self):

		def on_set_date(x):
			self.close()
			self.emit_signal(None, None, x)

		kwargs = {}
		for k,v in self.data.items():
			kwargs[str(k)] = v
		self.form = Ui_Form(self, **kwargs)
		self.form.signal_set_task_multiple_values.connect(on_set_date)

		wac=QtGui.QWidgetAction(self)
		wac.setDefaultWidget(self.form)
		self.addAction(wac)

def tr(x, text, *xxx):
	return text
utf8 = unicode
utf = unicode
_fromUtf8 = unicode

class Ui_Form(QtGui.QWidget):
	signal_set_task_multiple_values = QtCore.pyqtSignal(dict)

	def __init__(self, parent, progress=None, duration=None, worked=None,
	             start_date=None, due_date=None, **swallow):
		super(Ui_Form, self).__init__(parent)
		self.changed = {}
		self.build(self)

		def GOGOHGO(key, value):
			self.changed[key, value]
			print x

##		self.f_progress.sliderReleased.connect(
##		    lambda: self._on_set_value('progress', self.f_progress.value()))
##
##		self.f_duration.valueChanged.connect(
##		    lambda: self._on_set_value('duration', self.f_progress.value()))
##
##		self.f_worked.valueChanged.connect(
##		    lambda: self._on_set_value('worked', self.f_worked.value()))

		if start_date:
			self.startDateLabel.setChecked(True)
			self.f_start_date.setEnabled(True)
		else:
			start_date = dt.datetime.now()

		if due_date:
			self.deadlineLabel.setChecked(True)
			self.f_due_date.setEnabled(True)
		else:
			due_date = start_date

		self.f_start_date.setDate(start_date)
		self.f_due_date.setDate(due_date)

##		self.f_start_date.dateChanged.connect(
##		    lambda: self._on_set_value('start_date', self.f_start_date.date()))
##
##		self.f_due_date.dateChanged.connect(
##		    lambda: self._on_set_value('due_date', self.f_due_date.date()))

		self.button_save.clicked.connect(self.save)
		self.button_clear.clicked.connect(self.clear)


##	def _on_set_value(self, key, value):
##		if isinstance(value, QtCore.QDate):
##			value = value.toPyDate()
##		self.changed[key] = value
##		print key, value

	def get_values(self):
		values = {}
		if self.startDateLabel.isChecked():
			values['start_date'] = self.f_start_date.date().toPyDate()
		if self.deadlineLabel.isChecked():
			values['due_date'] = self.f_due_date.date().toPyDate()
		return values

	def save(self):
		#print 'SAVE', self.changed
		values = self.get_values()
		#self.parent().parent().hide()
		if values:
			self.signal_set_task_multiple_values.emit(values)
		#self.parent().parent().close()

	def clear(self):
		self.signal_set_task_multiple_values.emit({'start_date':None,
		                                           'due_date':None})
		#self.parent().parent().close()

##	def hideEvent(self, event):
##		print 'HIDE MENU WIDGET'
##		super(Ui_Form, self).hideEvent(event)

	def build(self, Form):
		Form.setObjectName(_fromUtf8("Form"))

		Form.resize(168, 177)
		self.verticalLayout = QtGui.QVBoxLayout(Form)

		self.widget = QtGui.QWidget(Form)

		self.horizontalLayout = QtGui.QHBoxLayout(self.widget)
		self.horizontalLayout.setMargin(0)
		self.horizontalLayout.setMargin(0)

##		self.label_2 = QtGui.QLabel(self.widget)
##		self.label_2.setObjectName(_fromUtf8("label_2"))
##
##		self.horizontalLayout.addWidget(self.label_2)
##		self.f_progress = QtGui.QSlider(self.widget)
##		self.f_progress.setMinimum(0)
##		self.f_progress.setMaximum(10)
##		self.f_progress.setSingleStep(1)
##		self.f_progress.setPageStep(1)
##		self.f_progress.setOrientation(QtCore.Qt.Horizontal)
##		self.f_progress.setTickPosition(QtGui.QSlider.TicksBelow)
##		self.f_progress.setTickInterval(5)
##		self.f_progress.setObjectName(_fromUtf8("f_progress"))
##
##		self.horizontalLayout.addWidget(self.f_progress)
##		self.label = QtGui.QLabel(self.widget)
##		self.label.setMinimumSize(QtCore.QSize(12, 0))
##		self.label.setMaximumSize(QtCore.QSize(12, 16777215))
##		self.label.setObjectName(_fromUtf8("label"))
##
##		self.horizontalLayout.addWidget(self.label)
##		self.verticalLayout.addWidget(self.widget)
		self.formLayout = QtGui.QFormLayout()
		self.formLayout.setFieldGrowthPolicy(QtGui.QFormLayout.AllNonFixedFieldsGrow)
		self.formLayout.setObjectName(_fromUtf8("formLayout"))
##
##		self.workedLabel = QtGui.QLabel(Form)
##		self.workedLabel.setObjectName(_fromUtf8("workedLabel"))
##
##		self.formLayout.setWidget(0, QtGui.QFormLayout.LabelRole, self.workedLabel)
##		self.f_worked = QtGui.QDoubleSpinBox(Form)
##		self.f_worked.setMinimumSize(QtCore.QSize(88, 0))
##		self.f_worked.setMaximumSize(QtCore.QSize(88, 16777215))
##		self.f_worked.setAlignment(QtCore.Qt.AlignRight|QtCore.Qt.AlignTrailing|QtCore.Qt.AlignVCenter)
##		self.f_worked.setDecimals(1)
##		self.f_worked.setMaximum(6666.0)
##		self.f_worked.setObjectName(_fromUtf8("f_worked"))
##
##		self.formLayout.setWidget(0, QtGui.QFormLayout.FieldRole, self.f_worked)
##		self.durationLabel = QtGui.QLabel(Form)
##		self.durationLabel.setObjectName(_fromUtf8("durationLabel"))
##
##		self.formLayout.setWidget(1, QtGui.QFormLayout.LabelRole, self.durationLabel)
##		self.f_duration = QtGui.QDoubleSpinBox(Form)
##		self.f_duration.setMinimumSize(QtCore.QSize(88, 0))
##		self.f_duration.setMaximumSize(QtCore.QSize(88, 16777215))
##		self.f_duration.setAlignment(QtCore.Qt.AlignRight|QtCore.Qt.AlignTrailing|QtCore.Qt.AlignVCenter)
##		self.f_duration.setDecimals(1)
##		self.f_duration.setMaximum(6666.0)
##		self.f_duration.setObjectName(_fromUtf8("f_duration"))
##
##		self.formLayout.setWidget(1, QtGui.QFormLayout.FieldRole, self.f_duration)


		class DateEdit(QtGui.QDateEdit):
			clicked = QtCore.pyqtSignal()
			def __init__(self, parent, checkBox):
				super(DateEdit, self).__init__(parent)
				self.setMinimumSize(QtCore.QSize(88, 0))
				self.setMaximumSize(QtCore.QSize(88, 16777215))
				self.setCalendarPopup(True)
				self.setDate(dt.datetime.now())
				self.checkBox = checkBox

				#self.lineEdit().clicked.connect(lambda: self.setEnabled(True))

			def focusInEvent(self, event):
				super(DateEdit, self).focusInEvent(event)
				self.setEnabled(True)

			def setEnabled(self, state):
				self.checkBox.setChecked(state)
				self.setStyleSheet(['color:grey',''][state])

		self.startDateLabel = QtGui.QCheckBox(Form)
		self.f_start_date = DateEdit(Form, self.startDateLabel)
		self.startDateLabel.clicked.connect(lambda x: self.f_start_date.setEnabled(x))
		self.f_start_date.setEnabled(False)

		self.deadlineLabel = QtGui.QCheckBox(Form)
		self.f_due_date = DateEdit(Form, self.deadlineLabel)
		self.deadlineLabel.clicked.connect(lambda x: self.f_due_date.setEnabled(x))
		self.f_due_date.setEnabled(False)

		self.formLayout.setWidget(2, QtGui.QFormLayout.LabelRole, self.startDateLabel)
		self.formLayout.setWidget(2, QtGui.QFormLayout.FieldRole, self.f_start_date)
		self.formLayout.setWidget(3, QtGui.QFormLayout.LabelRole, self.deadlineLabel)
		self.formLayout.setWidget(3, QtGui.QFormLayout.FieldRole, self.f_due_date)
		self.verticalLayout.addLayout(self.formLayout)



		self.button_save = QtGui.QPushButton(Form)
		self.button_save.setText('Save')
		self.button_clear = QtGui.QPushButton(Form)
		self.button_clear.setText('Clear')


		lay = QtGui.QHBoxLayout()
		lay.addWidget(self.button_clear)
		lay.addWidget(self.button_save)
		self.verticalLayout.addLayout(lay)

##		def set_date_enabled(dateWidget, state, setCheckBox):
##			dateWidget.setStyleSheet(['color:grey',''][state])
##		set_date_enabled(self.f_start_date, False, False)
##		set_date_enabled(self.f_due_date, False, False)

##		self.f_start_date.clicked.connect(lambda: set_date_enabled(self.f_start_date, True, True))
##		self.f_due_date.clicked.connect(lambda: set_date_enabled(self.f_due_date, True, True))


##		Form.setWindowTitle(QtGui.QApplication.translate("Form", "Form", None, QtGui.QApplication.UnicodeUTF8))
##		self.label_2.setText(QtGui.QApplication.translate("Form", "Progress:", None, QtGui.QApplication.UnicodeUTF8))
##		self.label.setText(QtGui.QApplication.translate("Form", "10", None, QtGui.QApplication.UnicodeUTF8))
##		self.workedLabel.setText(QtGui.QApplication.translate("Form", "Worked:", None, QtGui.QApplication.UnicodeUTF8))
##		self.f_worked.setSuffix(QtGui.QApplication.translate("Form", " hours", None, QtGui.QApplication.UnicodeUTF8))
##		self.durationLabel.setText(QtGui.QApplication.translate("Form", "Duration:", None, QtGui.QApplication.UnicodeUTF8))
##		self.f_duration.setSuffix(QtGui.QApplication.translate("Form", " hours", None, QtGui.QApplication.UnicodeUTF8))
		self.startDateLabel.setText(QtGui.QApplication.translate("Form", "Start Date:", None, QtGui.QApplication.UnicodeUTF8))
		self.f_start_date.setDisplayFormat(QtGui.QApplication.translate("Form", "MMM d, yyyy", None, QtGui.QApplication.UnicodeUTF8))
		self.deadlineLabel.setText(QtGui.QApplication.translate("Form", "Deadline:", None, QtGui.QApplication.UnicodeUTF8))
		self.f_due_date.setDisplayFormat(QtGui.QApplication.translate("Form", "MMM d, yyyy", None, QtGui.QApplication.UnicodeUTF8))


class Ui_Form__SOLAN_BREAKDOWN(Ui_Form):
	signal_set_task_multiple_values = QtCore.pyqtSignal(dict)

	def __init__(self, parent, *args, **kwargs):
		super(Ui_Form__SOLAN_BREAKDOWN, self).__init__(parent, *args, **kwargs)

		self.startDateLabel.hide()
		self.f_start_date.hide()
		self.deadlineLabel.hide()
		self.f_start_date.hide()
		self.f_due_date.setEnabled(True)