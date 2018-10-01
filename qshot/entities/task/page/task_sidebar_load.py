import os, pprint, time
from sqlalchemy.sql.expression import func

import qshot
from qshot import constants as c
import qshot.config as CONFIG
import qshot.api as api
import qshot.sql.model as m
import qshot.entities.task.page.task_sidebar_debug as tsb_debug
from qshot.entities.task.page import BOXNAMES, HIDE_STEPS, NOT_WORK_STATUSES
PROJECTCACHE = api.cache.ProjectCache()

import qshot._timing
_timing = qshot._timing.MAIN_TIMING['taskSideBar']

import qshot.loggers as _loggers
_info, _debug, _debug2, _debug3 = _loggers._make_sidebar_loggers('SIDEBAR.task_sidebar_load')
LOG = _loggers._make_sidebar_loggers('SIDEBAR.task_sidebar_load')

def BuildBoxQuery__FIND(what, taskSidebarGuiValues, logger):
	"""
	``filters`` is kind of a mess, containing both actual filters and
	various gui data. Obviously this ought to be cleaned up, but I'm not entirely
	certain about side effects.

	Currently, filters may look like this...
	{c.t_showType_asset: False,
	 c.t_steps_asset: [],
	 'conditions': {'conditions': [['projectname', 'is', [u'big_buck_bunny']],
	 							  ['status', 'is_not', ['omt', 'hld', 'fin', 'cmpt', '-1', 'none', '$NULL']],
	 							  ['link_type', 'is_not', ['Sequence']],
	 							  ['usernames', 'is', [u'Jo']],
	 							  ['step', 'is_not',  ['breakdown', 'editorial', 'shoot', 'xsheet']]],
	 			   'operator': 'and'},
	 c.t_dates: {},
	 c.t_default_projects: False,
	 'my_tasks': True,
	 c.t_showType_other: False,
	 c.t_project: [u'big_buck_bunny'],
	 c.t_showType_shot: False,
	 c.t_steps_asset: [],
	 c.t_steps_shot: [],
	 'status': [],
	 'text_search': u'',
	 c.t_users: [u'Jo'],
	 'workStatusesOnly': True}

	And args passed to api.find look like this:
	{'columns': [<sqlalchemy.sql.functions.count at 0xbb123c8; count>,
				 <sqlalchemy.orm.attributes.InstrumentedAttribute object at 0x00000000057756D0>],
	 'conditions': {'conditions': [['projectname', 'is', [u'big_buck_bunny']],
								   ['status', 'is', ['rev']],
								   ['link_type', 'is_not', ['Sequence']],
								   ['usernames', 'is', [u'Jo']],
								   ['step',
									'is_not',
									['breakdown',
									 'editorial',
									 'shoot',
									 'xsheet']]],
					'operator': 'and'},
	 'dates': {},
	 'qq_group_by': [<sqlalchemy.orm.attributes.InstrumentedAttribute object at 0x00000000057756D0>],
	 'query_name': 'q::task.sidebar.BuildBoxQuery (UserBox)',
	 'text_search': u''}
	"""
	logger.debug('BuildBoxQuery__FIND/%s' % what)
	tm = time.time()
	taskSidebarGuiValues = taskSidebarGuiValues.copy()
	taskSidebarGuiValues.pop(what,'')

	filters = getSidebarFilters(taskSidebarGuiValues,
	                            'BuildBoxQuery (%s)' % what)
	conditions = filters['conditions']['conditions']

	# depending on which box this is called from, add count functions
	# for the relevant column
	if what==c.t_status:
		logger.nag('Count/group by '+what)
		columns = [func.count(m.Task.status), m.Task.status]
		qq_group_by = m.Task.status

	elif what==c.t_users:
		logger.nag('Count/group by '+what)
		columns = [func.count(m.Task.usernames), m.Task.usernames]
		qq_group_by = m.Task.usernames

	elif what==c.t_project:
		# If showing users tasks only, simply show whatever is assigned to her.
		# When showing all tasks, restrict to currently active projects
		##if taskSidebarGuiValues[c.t_default_projects]\
		##   and not taskSidebarGuiValues[c.t_user_tasks_only]:
		##	conditions.append(
		##	    ['projectname','is', restrict_to_active_projects()])
		logger.nag('Count/group by '+what)
		columns = [func.count(m.Task.project_id), m.Task.project_id]
		qq_group_by = m.Task.project_id

	elif what.startswith('step'):
		logger.nag('Count/group by '+what)
		columns = [func.count(m.Task.step), m.Task.step]
		qq_group_by = m.Task.step
		if what == c.t_steps_asset:
			conditions.append(['link_type', 'is', 'Asset'])
		else:
			conditions.append(['link_type', 'is', 'Shot'])

	if not filters['project']:
		# If user hasn't selected project, restrict results to currently active projects
		if tsb_debug.BOX_HASHES:
			conditions.append(['project_id','is', restrict_to_active_projects()])
		else:
			conditions.append(
			    ['project_id','is', [x['id'] for x in restrict_to_active_projects()]])

##	if scoped_session:
##		query_name = ('q::task.sidebar.BuildBoxQuery (%s)' % SELF._what)
##	else:
##		query_name = ('q::task.sidebar.BuildBoxQuery (%s)' \
##		              % SELF.parent_box.__class__.__name__)
	args = dict(conditions = filters['conditions'],
                columns = columns,
                qq_group_by = [qq_group_by],
                dates = filters.get(c.t_dates),
                text_search = filters[c.sidebar_textSearch],
                query_name = 'q::task.sidebar.BuildBoxQuery (%s)' % what)
	# this included exclude_omitted = False -  why would we do that?

	logger.debug("BuildBoxQuery__FIND/%s - call api.find to build query" % what)
	query = api._gui_find('Task', **args)
	isinstance(query, api.TaskList) # Wing

##	if logger.debug_printing:
##		print '-'*100
##		print '#BuildBoxQuery.find  %s' % what
##		query.print_query()

##	if scoped_session:
##		# This is a bit clunky, I know, but we've never bothered with threaded
##		# calls to api and scoped sessions before
	return query._queryset
##	else:
##		logger.RAISE("This aint supposed to happen")

##	entitylist = query.execute(map_to_entity=False)
##	result = SELF._cleanup_results(entitylist)
##
####	if qshot.USERNAME in ('jo','joju'):
####		import pprint
####		tip = ('qshot.entities.task.page.task_sidebar_box.BuildBoxQuery\n<pre>%s\n\n%s</pre>' \
####	           % (query._querystring,
####	              pprint.pformat(filters['conditions'])))
####		if not scoped_session:
####			SELF.parent_box.setToolTip(tip)
####			SELF.parent_box.grid.VIEW.setToolTip(tip)
##
##	_add_timing('query '+what, tm)
##
##	logger.info(('BuildBoxQuery__FIND/{what}'
##	               '- finished query in {time:.2f}/{time_total:.2f} sec')
##	               .format(what=what, time=time.time()-tm,
##	                       time_total=_timing['query '+what][1]))
##
##	return result


##def _add_timing(key, tm):
##	if key not in _timing:
##		_timing[key] = [0,0]
##	_timing[key][0] += 1
##	_timing[key][1] += time.time()-tm

def restrict_to_active_projects():
	return qshot._entity_hash(PROJECTCACHE.get_active_projects_with_tasks(),
	                         update_entity=False)

def getGuiValues(SELF, caller):
	import qshot.entities.task.page.task_sidebar_box as tbox

	if caller != 'hasDefaultFilters/getSidebarFilters':
		_debug2('getGuiValues- caller: %s' % caller)
	assert isinstance(caller, str)
	gui = SELF.gui
	#import qshot.entities.task.page.sb_scratch as scratch
	#return sb_scratch.SideBar__get_gui_values(SELF, caller='')

	###if caller not in ('hasFilters', '_fillBoxesAfterBuild', 'taskSideBar.filtersChanged',
    ###                  'BuildBoxQuery_get_filters', 'load/EntityPage.getPageFilters',
	###                  'TaskSideBar.filtersChanged', 'reloadBox', 'getSidebarFilters')\
	###   and CONFIG.debug['print_unknown_callers']:
	###	# FILTERS_CHANGED taskSideBar.filtersChanged/getSidebarFilters  hasDefaultFilters/getSidebarFilters
	###	# EntityPage._on_sidebar_filters_changed/getSidebarFilters
	###	print ("SideBar__get_gui_values - unknown caller: '%s'" % caller)

	user_tasks_only = SELF.gui.show_what.show_my_tasks.isChecked()

	box = gui.boxes[c.t_project]
	isinstance(box, tbox.TaskFilterBox)
	if tsb_debug.BOX_HASHES:
		projects = box.getBoxSelectedHASH()
	else:
		projects   = [x.sourcedata['id']
		              for x in gui.boxes[c.t_project].getBoxSelected()]

	if not projects:
		# If no projects are selected and Show My Tasks only is set, just pass
		# whichever project are showing in the ProjectBox list, since they've been
		# filtered by value already.
		# If showing all tasks, filter by active projects
		if user_tasks_only:
			if tsb_debug.BOX_HASHES:
				visible_projects = gui.boxes[c.t_project].grid.sourceData()
				projects = qshot._entity_hash(visible_projects, update_entity=False)
			else:
				projects = [x['id'] for x in gui.boxes[c.t_project].grid.sourceData()]
		else:
			projects = restrict_to_active_projects()

	dates = gui.boxes[c.t_dates].get_filters('get_gui_values')

	result = {
	    c.t_project:          projects,
	    c.t_users:            gui.boxes[c.t_users].getBoxSelected_text(),
	    c.t_status:           [st.split('-')[-1]
	                           for st in gui.boxes[c.t_status].getBoxSelected_text()],
	    c.t_steps_shot:       [x.sourcedata['code']
	                           for x in gui.boxes[c.t_steps_shot].getBoxSelected()],
	    c.t_steps_asset:      [x.sourcedata['code']
	                           for x in gui.boxes[c.t_steps_asset].getBoxSelected()],
	    c.t_dates:            dates,
	    c.t_workStatusesOnly: gui.boxes[c.t_status].workStatusesOnly.isChecked(),
	    c.t_showType_asset:   gui.show_what.show_asset.isChecked(),
	    c.t_showType_other:   gui.show_what.show_other.isChecked(),
	    c.t_showType_shot:    gui.show_what.show_shot.isChecked(),
	    c.t_default_projects: not projects,
	    c.t_user_tasks_only:  user_tasks_only,
	    c.sidebar_textSearch: SELF.SEARCH_FIELD_UGLY_HACK.text()
	}
	return result

def getSidebarFilters(taskSidebarGuiValues, caller):
	# 2016-12-task_sidebar
	"""TODO 2016-12-06: BuildBoxQuery should just get the filters, not guiValues and then
	calling getSidebarFilters. SideBar is already doing that. Or does it need
	to do it, in order to NOT have filters for the box that is calling. Or no
	the box simply isnt reloading, I think"""
	_debug2('getSidebarFilters - caller: %s' % caller)
	assert caller
	if not taskSidebarGuiValues:
		raise qshot.exc.ArgumentError('taskSidebarGuiValues')
	gui_values = taskSidebarGuiValues
	f = taskSidebarGuiValues.copy()

	f[c.t_project]         = gui_values.get(c.t_project)
	f[c.t_users]           = gui_values.get(c.t_users)
	f[c.t_status]          = gui_values.get(c.t_status)
	f[c.t_steps_shot]      = gui_values.get(c.t_steps_shot)
	f[c.t_steps_asset]     = gui_values.get(c.t_steps_asset)
	f[c.t_dates]           = gui_values.get(c.t_dates)
	f[c.t_workStatusesOnly]= gui_values.get(c.t_workStatusesOnly)
	#c.t_showType_asset:   gui.show_what.show_asset.isChecked(),
	#c.t_showType_other:   gui.show_what.show_other.isChecked(),
	#c.t_showType_shot:    gui.show_what.show_shot.isChecked(),
	#c.t_default_projects: not projects,
	f[c.t_user_tasks_only] = gui_values.get(c.t_user_tasks_only)
	f[c.sidebar_textSearch]= gui_values.get(c.sidebar_textSearch)
	f['helloooo'] = 'getSidebarFilters-3023u'

	has_filters = False
	conditions = {'operator': 'and', 'conditions': []}

	projects = f[c.t_project]
	if projects:
		if isinstance(projects[0], (int,long)):
			# For simplicity's sake, we just use the ids when loading default
			# projects, so check for that first
			ids = projects
		else:
			tsb_debug.BOX_HASHES
			ids = [x['id'] for x in projects]
			##else:
			##	if isinstance(projects[0], dict):
			##		# Annoying bug caused by the hashes having been saved to prefs
			##		ids = [x['id'] for x in projects]
			##	else:
			##		ids = projects
		conditions['conditions'].append(['project_id', 'is', ids])
		has_filters = True

	if f[c.t_status]:
		conditions['conditions'].append(['status', 'is', f[c.t_status]])
		has_filters = True
	elif f[c.t_workStatusesOnly]: # and not status dirty?
		conditions['conditions'].append(
		    ['status', 'is_not', NOT_WORK_STATUSES])
		has_filters = True

	#------------------------------
	if f[c.t_steps_shot] and not gui_values[c.t_showType_asset]:
		conditions['conditions'].append({
		   'conditions': [['step', 'is', f[c.t_steps_shot]],
		                  ['link_type', 'is', 'Shot']],
		   'operator': 'and'})
		has_filters = True

	if f[c.t_steps_asset] and not gui_values[c.t_showType_shot]:# and len(f[c.t_steps_asset]) != len(SELF.steps['Asset']):#len(gui.boxes[c.t_steps_shot].listWidget.children()):
		conditions['conditions'].append({
		   'conditions': [['step', 'is', f[c.t_steps_asset]],
		                  ['link_type', 'is', 'Asset']],
		   'operator': 'and'})
		has_filters = True
	#------------------------------

	# Restrict what entity types to show.
	# Note: when radioBoxes are set to All, that currently means all Asset and
	# Shot tasks, NOT Sequence. If we were to have projects with REAL sequence tasks,
	# that won't work. Fix Fix Fix #49848
	if gui_values[c.t_showType_asset]:
		conditions['conditions'].append(['link_type', 'is', 'Asset'])
	elif gui_values[c.t_showType_shot]:
		conditions['conditions'].append(['link_type', 'is', 'Shot'])
	elif gui_values.get(c.t_showType_other):
		conditions['conditions'].append(['link_type', 'is_not', ['Asset', 'Shot', 'Sequence']])
	else:
		# 2016-04-19 DO NOT limit by asset/shot - we want arbitrarty tasks as well
		conditions['conditions'].append(['link_type', 'is_not', ['Sequence']])

	if f[c.t_user_tasks_only]:
		conditions['conditions'].append(['usernames', 'is', [qshot.LoggedInUser.name]])
		f[c.t_users] = [qshot.LoggedInUser.name]
		has_filters = True
	elif f[c.t_users]:
		conditions['conditions'].append(['usernames', 'is', f[c.t_users]])
		has_filters = True

	# solan hack
	conditions['conditions'].append(['step', 'is_not', HIDE_STEPS])

	if conditions:
		f['conditions'] = conditions
	return f

def dateBox_get_filters(SELF, caller='?'):
	_debug2('dateBox_get_filters - %s, caller:%s' % (SELF.what, caller))

	if not SELF.gui.enable_filters.isChecked():
		return {}
	started = SELF.gui.w_started.isChecked()\
        or SELF.gui.w_started_or_finished.isChecked()
	finished = SELF.gui.w_finished.isChecked() \
        or SELF.gui.w_started_or_finished.isChecked()
	if not started and not finished:
		return {}

	date_from = SELF.gui.w_from_date.date().toPyDate()
	if SELF.gui.w_until.isChecked():
		date_until = SELF.gui.w_until_date.date().toPyDate()
	else:
		date_until = None
	before_after = SELF.gui.w_before_after.currentText()

	conditions = []
	#conditions_enddate = []
	clause_operators = {'On/Before': 'smaller_or_equal',
                        'On': 'is',
                        'On/After': 'larger_or_equal'}

	# only use is (=) operator when date_from and date_until have same value
	if date_from==date_until:
		before_after = 'On'

	if started and finished:
		clauses = _date_clause('oldest', clause_operators[before_after], date_from, date_until)
		clauses.extend(_date_clause('newest', clause_operators[before_after], date_from, date_until))
	else:
##		field = 'oldest' if started else 'newest'
		#if before_after=='On':
		clauses = _date_clause('oldest' if started else 'newest',
	                          clause_operators[before_after], date_from, date_until)
		#else:
		#	clauses = _date_clause('oldest', clause_operators[before_after], date_from)
##	elif finished:
##		if before_after=='On':
##			clauses = _date_clause('newest', 'larger_or_equal', date_from)
##		else:
##			clauses = _date_clause('newest', clause_operators[before_after], date_from)

	conditions = {'conditions': clauses,
                  'operator': 'any'}

	if date_until:
		if date_until == date_from:
			# If from and until dates are the same, shouldnt we just be getting
			# jobs from that day? Not sure, so just ignore it
			pass
		else:
			if started and finished:
				clauses2= _date_clause('oldest', 'smaller_or_equal', date_until)
				clauses2.extend(_date_clause('newest', 'smaller_or_equal', date_until))
			else:
##				field = 'oldest' if started else 'newest'
				clauses2 = _date_clause('oldest' if started else 'newest',
			                      'smaller_or_equal', date_until)
##				clauses2 = [['oldest', 'smaller_or_equal', date_until],
##					        ['newest',  'smaller_or_equal', date_until]]
##			elif started:
##				clauses2 = [['oldest', 'smaller_or_equal', date_until]]
##			elif finished:
##				clauses2 = [['newest', 'smaller_or_equal', date_until]]

			conditions = {'conditions': [conditions,
		                                 {'conditions': clauses2,
		                                  'operator': 'any'}],
		                   'operator': 'all'}

	return conditions

def _date_clause(field, operator, date, date_until=None):
	if operator=='is':
		clauses = [[field, 'larger_or_equal',  str(date)+' 00:00:00']]
		if not date_until:
			clauses.append([field, 'smaller_or_equal', str(date)+' 23:59:99'])
	elif operator=='larger_or_equal':
		clauses = [[field, 'larger_or_equal',  str(date)+' 00:00:00']]
	else:
		clauses = [[field, 'smaller_or_equal', str(date)+' 23:59:99']]
	return [{'conditions': clauses, 'operator': 'all'}]

if __name__=='__main__':
	args = {u'asset_only': False,
	        u'dates': {},
	        u'default_projects': True,
	        u'helloooo': u'getSidebarFilters-3023u',
	        u'other_only': False,
	        u'project': [],
	        u'shot_only': False,
	        u'status_work_only': True,
	        u'steps_asset': [],
	        u'steps_shot': [],
	        u'text_search': u'',
	        u'user_tasks_only': True,
	        u'users': [u'Jo']}