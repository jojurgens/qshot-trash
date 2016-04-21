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



class BuildBoxQuery(object):
	_PROJECTS = None
	_STEPS = {}
	__debug = loggers.register_logger(_LOGNAME+'.SideBar').debug

	def __init__(self, what, parent_sidebar, parent_box, _debug_printing=False):#, projectnames):
		self.__debug('')
		self._PROJECTS = dict((p['code'], p) \
		                      for p in api_project.ProjectCache().get_active_projects())

		self.what = what.replace('2','')
		self.parent_sidebar = parent_sidebar
		self.parent_box = parent_box
		self._debug_printing = _debug_printing


	def FIND(self, gui_values):
		self.__debug('')
		_WHAT = self.what
		gui_values = gui_values.copy()
		gui_values.pop(self.what,'')

		self.filters = get_filters('BuildBoxQuery (%s)'%self.what,
		                           self.parent_box, **gui_values)

		if self.what=='status':
			columns = [m.func.count(m.Task.status), m.Task.status]
			group_by = m.Task.status
		elif self.what==kUSERS:
			columns = [m.func.count(m.Task.usernames), m.Task.usernames]
			group_by = m.Task.usernames
		elif self.what in (kPROJECTS, 'project'):
			columns = [m.func.count(m.Task.projectname), m.Task.projectname]
			group_by = m.Task.projectname
		elif self.what.startswith('step'):
			columns = [m.func.count(m.Task.step), m.Task.step]
			group_by = m.Task.step
			if self.what == 'step_asset':
				self.filters['conditions']['conditions'].append(
				    ['link_type', 'is', 'Asset'])
			else:
				self.filters['conditions']['conditions'].append(
				    ['link_type', 'is', 'Shot'])

		import qshot.api.task as api_task

		args = dict(conditions = self.filters['conditions'],
		            columns = columns,
		            group_by = group_by,
		            dates = self.filters.get('dates'),
		            text_search = self.filters['text_search'],
		            exclude_omitted = False)

		# Goddamn wrong query
		"""
		SELECT count(`Task`.projectname) AS count_1, `Task`.projectname
		FROM `Task`
		WHERE `Task`.retired = 0
			AND `Task`.status NOT IN ('omt', 'hld', 'fin', 'cmpt', '', '-1', `Task`.status != ''
!				AND `Task`.status IS NOT NULL)
			AND `Task`.link_type IN ('Asset', 'Shot')
			AND `Task`.step NOT IN ('breakdown', 'editorial', 'shoot', 'xsheet')
			GROUP BY `Task`.projectname
			ORDER BY `Task`.code
		"""
		query_result = api_task.find(api_version=1, **args)

		if self._debug_printing:# or self.what == 'users':
			query_result.print_(separator=None)

		if RAW_TASK_QUERY:
			self.records = query_result.EXECUTE_QUERY_LATENIGHT_HACK()
		else:
			if isinstance(query_result, dict) and query_result.get('api_version'):
				self.records = query_result['data']
			else:
				self.records = query_result.extract()

		result = self._cleanup_results(self.records)

		import os, pprint
		if os.getenv('USERNAME') in ('jo','joju'):
			import pprint
			import qshot.sql.helpers as sqh
			tip = ('<pre>%s\n\n%s</pre>' \
			       % (sqh.format_query(query_result.query),
			          pprint.pformat(self.filters['conditions'])))
			self.parent_box.setToolTip(tip)
			self.parent_box.grid.VIEW.setToolTip(tip)

		return result


	def _cleanup_results(self, records):
		self.__debug('')
		entries = []
		nada = 0
		#if not RAW_TASK_QUERY:
		for rec in records:
			if 'count_1' in rec:
				rec['count'] = int(rec.pop('count_1'))
			for k,v in rec.items():
				if k.startswith('count(Task.'):
					rec['count'] = rec.pop(k)
				elif k.startswith('Task.'):
					rec[k.split('.')[1]] = rec.pop(k)

		if self.what=='users':
			records = sorted(records, key=lambda x: x['usernames'])

		for i, r in enumerate(records):
			if self.what=='status':
				nada, entries = self._entry_status(i, r, nada, entries)
			elif self.what=='users':
				nada, entries = self._entry_user(i, r, nada, entries)
			elif self.what=='project':
				nada, entries = self._entry_project(i, r, nada, entries)
			elif self.what.startswith('step'):
				nada, entries = self._entry_step(i, r, nada, entries)

		if nada:
			self._add_none(entries, nada)

		entries = sorted(entries, key=lambda x: x['weight'])
		return entries


	def _entry_status(self, i, record, nada, entries):
		"""Return grid data entry, with weight (for sorting) and icon"""
		# #self.__debug('')
		if record['status'] in (None, '', '-1'):
			nada += record['count']
		else:
			if record['status'] not in config_tasks.STATUSES:
				print 'MEGA ERROR: Unknown Task status: %s' % record['status']
				return nada, entries
			status = config_tasks.STATUSES[record['status']]

			entries.append({
		        'id': status.code, # silly, this was probably used by some sort hack. SHou ld just be same as weight
		        'code': status.code,
		        'name': status.name,
		        'icon': status.icon,
		        'weight': status.weight,
		        'count': int(record['count'])
		    })
		return nada, entries


	def _entry_step(self, i, record, nada, entries):
		"""Return grid data entry, with weight (for sorting) and icon"""
		# #self.__debug('')
		if record['step'] in (None, '', '-1'):
			nada += record['count']
		else:
			step_code = record['step']
			entity_type = self.what.split('_')[1].capitalize()
			step = config_tasks.STEPS3[entity_type].get(step_code, {})

			if not step:
				entries.append({
				    'id': 0,
				    'code': step_code, # cheap sort hack
				    'name': step_code,
				    'weight': 0,
				    'count': int(record['count'])
				})
			else:
				entries.append({
					'id': step.id,
					'code': step.code, # cheap sort hack
					'name': step.name,
					'icon': step.icon,
					'weight': step.weight,
					'count': int(record['count'])
				})
		return nada, entries


	def _entry_user(self, i, record, nada, entries):
		"""Return grid data entry, with weight (for sorting) and icon"""
		# #self.__debug('')
		ent = record['usernames']
		if ent in (None, '', '-1'):
			nada += record['count']
		else:
			entries.append({
		        'id': ent,
		        'code': ent,
		        'name': ent,
		        'icon': qicons.qshot.User,
		        'weight': i,
		        'count': int(record['count'])
		    })
		return nada, entries


	def _entry_project(self, i, record, nada, entries):
		"""Return grid data entry, with weight (for sorting) and icon"""
		# #self.__debug('')
		PROJECTS = []
		import qshot.gui.datatypes.project as pp
		prj = self._PROJECTS.get(record['projectname'])
		if prj:
			entries.append({
		        'id': prj['id'],
		        'code': prj['code'],
		        'name': prj['name'],
		        'icon': pp.get_icon('project_type', prj['project_type']),
		        'weight': i,
		        'count': int(record['count'])
		    })
		return nada, entries


	def _add_none(self, entries, count):
		"""Return grid data entry, with weight (for sorting) and icon"""
		# #self.__debug('')
		entries.append({
	        'id': 'none',
	        'code': 'none',
	        'name': '(none)',
	        'icon': None,
	        'weight': -1,
	        'count': count
	    })
