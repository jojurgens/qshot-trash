import time
import qshot
import qshot.icons2 as qicons
import qshot.sql.model as m
import qshot.config_tasks as config_tasks
import qshot.api.project as api_project

kPROJECTS = 'project'
kUSERS = 'users'
ROW_HEIGHT = 17
HIDE_STEPS = ['breakdown', 'shoot', 'xsheet', 'editorial']
NOT_WORK_STATUSES = ['omt', 'hld', 'fin', 'cmpt', '', '-1', 'none', 'wtg']
RAW_TASK_QUERY = True

"""
def add_BREAKDOWN_days_fucketi(self):
	# solan breakdown hack 986598
	from qshot.qt import QtGui
	import qshot.qt.qthelpers as qth

	self.parent_menu.addSeparator()
	active_users_subMenu = QtGui.QMenu(self.parent_menu)
	active_users_subMenu.setTitle('Breakdown Day')
	self.parent_menu.addMenu(active_users_subMenu)


	def save_day(i):
		import qshot.sql.save as save
		ids = []
##		for row in self.selected:
##			task = [t for t in row['sourcedata']['tasks'] if t['step'] == 'breakdown']
##			if task:
##		ids = [row['sourcedata']['id'] for row in self.selected]
##		re load(save)
##		#save.set_multi_value('Task', ids, key, value)

	#  lambda x, y=i: save_day(y),

	for i in range(1,40):
		qth.makeAction(active_users_subMenu,
	                   'Day %i' % i,
	                   lambda x, d=i: self.emit_signal('artist', 'Day %i'%d))

#	self.parent_menu.addSeparator()

##	qth.makeAction(self.parent_menu, 'Clear User',
##               lambda x: self.emit_signal('artist', None))
"""

import qshot.loggers as loggers
_LOGNAME = loggers.get_logname(__file__)
DEBUG = loggers.register_logger(_LOGNAME).debug

def on_searchfield_textChanged(sidebar, lineedit, text, set_clear_filters_button=True):
	DEBUG('')
	tx, bg, br = '33', '155', '25'
	tx, bg, br = '240', '55', '150'
	if text:
		if set_clear_filters_button:
			set_clear_filters(sidebar, force_on=True)
	else:
		if set_clear_filters_button:
			set_clear_filters(sidebar)

def set_clear_filters(self, filters=None, force_on=False):
	DEBUG('')
	if force_on:
		self.clear_filters_button.show()
		return

	filters = filters or self.get_filters('set_clear_filters')
	user_limit = False
	if filters['users'] and not filters['my_tasks']:
		user_limit = True
	if filters['default_projects']\
       and not user_limit\
       and not filters['asset_steps']\
       and not filters['dates']\
       and not filters['status']\
       and not filters['status']\
       and not filters['text_search']\
       and not filters['step_asset']:
		self.clear_filters_button.hide()
	else:
		self.clear_filters_button.show()

def get_gui_values(self):
	DEBUG('')
	users      = self.boxes[kUSERS].get_selected_text()
	status     = self.boxes['status2'].get_selected_text()
	status = [st.split('-')[-1] for st in status]
	step_asset = [x.sourcedata['code']
	              for x in self.boxes['step_asset'].get_selected()]
	step_shot = [x.sourcedata['code']
	              for x in self.boxes['step_shot'].get_selected()]
	projects   = [x.sourcedata['code']
	              for x in self.boxes['project2'].get_selected()]
	my_tasks_only = self.show_what.show_my_tasks.isChecked()

	default_projects = projects == []
	if not projects:
		# If no projects are selected and Show My Tasks only is set, just pass
		# whichever project are showing in the ProjectBox list, since they've been
		# filtered by value already.
		# If showing all tasks, filter by active projects
		if my_tasks_only:
			projects = [x['code'] for x in self.boxes['project2'].grid.sourceData()]
		else:
			projects = restrict_to_active_projects()
	dates      = self.boxes['date'].get_filters('get_gui_values')
	#my_tasks   = self.show_my_tasks.isChecked()

	result = {kPROJECTS: projects,
	          'default_projects': default_projects,
	          kUSERS:       users,
	          'status':     status,
	          'text_search': '',
	          'step_shot':  step_shot,
	          'step_asset': step_asset,
	          'dates':      dates,
	          'my_tasks':   my_tasks_only,
	          'work_only':  self.boxes['status2'].work_only.isChecked(),
	          'asset_only': self.show_what.show_asset.isChecked(),
	          'other_only': self.show_what.show_other.isChecked(),
	          'shot_only':  self.show_what.show_shot.isChecked(),
	          }
	if hasattr(self, 'SEARCH_FIELD_UGLY_HACK'):
		# initial call to this method happens BEFORE search field is added
		result['text_search'] = self.SEARCH_FIELD_UGLY_HACK.text()
	return result

def restrict_to_active_projects():
	projects = [p['code'] for p in api_project.ProjectCache().get_active_projects_with_tasks()]
	return projects

def get_filters(self, caller, **gui_values):
	DEBUG('')
	import qshot.entities.task.page.task_sidebar as task_sidebar

	if not gui_values:
		gui_values = get_gui_values(self)
	f = gui_values.copy()
	f[kPROJECTS]     = gui_values.get(kPROJECTS)
	f['status']      = gui_values.get('status')
	f['shot_steps']  = gui_values.get('step_shot')
	f['asset_steps'] = gui_values.get('step_asset')
	f['work_only']   = gui_values.get('work_only')
	f['dates']       = gui_values.get('dates')
	f['text_search'] = gui_values.get('text_search')
	f['users']       = gui_values.get(kUSERS)
	f['my_tasks']    = gui_values.get('my_tasks')

	has_filters = False
	conditions = {'operator': 'and', 'conditions': []}

	if qshot.LOCATION=='animando':
		conditions['conditions'].append(['projectname', 'is', 'elias'])
	elif f[kPROJECTS]:
		conditions['conditions'].append(['projectname', 'is', f[kPROJECTS]])
		has_filters = True

	if f['status']:
		conditions['conditions'].append(['status', 'is', f['status']])
		has_filters = True
	elif f['work_only']: # and not status dirty?
		conditions['conditions'].append(
		    ['status', 'is_not', NOT_WORK_STATUSES])
		has_filters = True

	#------------------------------
	if f['shot_steps'] and not gui_values['asset_only']:
		conditions['conditions'].append({
		   'conditions': [['step', 'is', f['shot_steps']],
		                  ['link_type', 'is', 'Shot']],
		   'operator': 'and'})
		has_filters = True

	if f['asset_steps'] and not gui_values['shot_only']:# and len(f['asset_steps']) != len(self.steps['Asset']):#len(self.boxes['shot_steps'].listWidget.children()):
		conditions['conditions'].append({
		   'conditions': [['step', 'is', f['asset_steps']],
		                  ['link_type', 'is', 'Asset']],
		   'operator': 'and'})
		has_filters = True
	#------------------------------

	# Restrict what entity types to show.
	# Note: when radioBoxes are set to All, that currently means all Asset and
	# Shot tasks, NOT Sequence. If we were to have projects with REAL sequence tasks,
	# that won't work. Fix Fix Fix #49848
	if gui_values['asset_only']:
		conditions['conditions'].append(['link_type', 'is', 'Asset'])
	elif gui_values['shot_only']:
		conditions['conditions'].append(['link_type', 'is', 'Shot'])
	elif gui_values.get('other_only'):
		conditions['conditions'].append(['link_type', 'is_not', ['Asset', 'Shot', 'Sequence']])
	else:
		# 2016-04-19 DO NOT limit by asset/shot - we want arbitrarty tasks as well
		conditions['conditions'].append(['link_type', 'is_not', ['Sequence']])

	if f['my_tasks']:
		conditions['conditions'].append(['usernames', 'is', [qshot.LoggedInUser.name]])
		f[kUSERS] = [qshot.LoggedInUser.name]
		has_filters = True
	elif f['users']:
		conditions['conditions'].append(['usernames', 'is', f['users']])
		has_filters = True

	# solan hack
	conditions['conditions'].append(['step', 'is_not', HIDE_STEPS])

	if conditions:
		f['conditions'] = conditions

	#f['text_search'] = f['text_search']
	DEBUG('get_filters done')
	return f