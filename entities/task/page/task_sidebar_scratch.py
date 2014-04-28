import os, time
import qshot
import qshot.sql.model as m
import qshot.config_tasks as config_tasks

import os
MYTASKS_ONLY = True

kPROJECTS = 'project'
kUSERS = 'users'
INCLUDE_BUNNY=("big_buck_XXXXbunny",'big_buck_bunny')['jj' in __file__]
ROW_HEIGHT = 17

PEKKA = False
NEW_STYLE_BOXES = False


def get_gui_values(self):
	projects   = [x.text() for x in self.boxes[kPROJECTS].listWidget.selectedItems()]
	if not projects:
		import qshot.entities.task.page.task_sidebar as task_sidebar
		projects = [x[0] for x in task_sidebar.PROJECTS]
	users      = [x.text() for x in self.boxes[kUSERS].listWidget.selectedItems()]
	status     = [x.text() for x in self.boxes['status'].listWidget.selectedItems()]
	shot_steps = [x.text() for x in self.boxes['shot_steps'].listWidget.selectedItems()]
	asset_steps= [x.text() for x in self.boxes['asset_steps'].listWidget.selectedItems()]
	dates      = self.boxes['date'].get_filters()
	my_tasks   = self.show_my_tasks_only.isChecked()
	#text_search = self.SEARCH_FIELD_UGLY_HACK.text()

	if shot_steps==[[]]:
		shot_steps = []
	if asset_steps==[[]]:
		asset_steps = []

	return {kPROJECTS: projects,
	        kUSERS: users,
	        'status':status,
	        'text_search': '',
	        'shot_steps':shot_steps,
	        'asset_steps':asset_steps,
	        'dates':dates,
	        'my_tasks': my_tasks
	        }
#'my_tasks': self.show_my_tasks_only.checkState()}


def get_filters(self, prnt=False, **gui_values):
	import qshot.entities.task.page.task_sidebar as task_sidebar

	if not gui_values:
		gui_values = get_gui_values(self)
	projects = gui_values.get(kPROJECTS)
	users    = gui_values.get(kUSERS)
	status   = gui_values.get('status')
	dates    = gui_values.get('dates')
	shot_steps  = gui_values.get('shot_steps')
	asset_steps = gui_values.get('asset_steps')
	text_search = gui_values.get('text_search')
	my_tasks    = gui_values.get('my_tasks')


	has_filters = False
	filters = {}
	conditions = {'operator': 'and', 'conditions': []}

	if projects:
		conditions['conditions'].append(['projectname', 'is', projects])
		filters[kPROJECTS] = projects

	if status:
		conditions['conditions'].append(['status', 'is', status])
		filters['status'] = status
		has_filters = True

	if shot_steps and len(shot_steps) != len(self.steps['Shot']):#len(self.boxes['shot_steps'].listWidget.children()):
		conditions['conditions'].append(['step', 'is', shot_steps])
		filters['shot_steps'] = shot_steps
		has_filters = True

	if asset_steps and len(asset_steps) != len(self.steps['Asset']):#len(self.boxes['shot_steps'].listWidget.children()):
		conditions['conditions'].append(['step', 'is', asset_steps])
		filters['asset_steps'] = asset_steps
		has_filters = True

	if dates:
		filters['dates'] = dates

	if my_tasks:#self.show_my_tasks_only.checkState():
		conditions['conditions'].append(['usernames', 'is', [qshot.LoggedInUser.name]])
		filters[kUSERS] = [qshot.LoggedInUser.name]
		has_filters = True
	elif users:
		conditions['conditions'].append(['usernames', 'is', users])
		filters[kUSERS] = users
		has_filters = True

##		if not has_filters:
##			print "At least one filter, in addition to Projects, must be enabled"
##			return {}


	if conditions:
		filters['conditions'] = conditions

	if prnt:
		import pprint
		print '-'*80
		print '# task_sidebar.filters:'
		print pprint.pformat(filters)
		print '-'*80

	return filters



def load_shittybang_banana(self, what, filters, projectnames):
	import qshot.entities.task.page.task_sidebar as task_sidebar

	filters = filters or {}
	if what == 'status':
		FILTHY = filters.copy()
	# if any rows are currently selected, make sure thattheyre still shown after
	# applying filters, even if no matches
	if what=='status2':
		current_selection = self.grid.VIEW.getSelectedItems()
	else:
		current_selection = [x.text() for x in self.listWidget.selectedItems()]

	def join_list(lst):
		return ', '.join(['"%s"'%x for x in lst])

	if what==kUSERS:
		query = ('SELECT usernames FROM task WHERE usernames!=""'
		         'AND usernames IS NOT NULL and retired!=1\n')

	elif what in ('status', 'status2'):
		query = ('SELECT COUNT(`status`), `status` FROM task WHERE `status`!="" '
		         'AND `status` IS NOT NULL and retired!=1\n')
		if self.work_only.isChecked():
			query += "AND `status` NOT IN ('wtg','hld','cmpt','omt','fin')\n"

	elif what=='shot_steps':
		query = ('SELECT `step` FROM task WHERE `step`!="" '
		         'AND `step` IS NOT NULL and retired!=1\n'
		         'AND link_type="Shot"')
	elif what=='asset_steps':
		query = ('SELECT `step` FROM task WHERE `step`!="" '
		         'AND `step` IS NOT NULL and retired!=1\n'
		         'AND link_type="Asset"')


	if 1:
		if filters.get(kPROJECTS):
			query += 'AND `projectname` IN (%s)\n' % join_list(filters[kPROJECTS])
		else:
			projects = [p[0] for p in projectnames]
			query += 'AND `projectname` IN (%s)\n' % join_list(projects)

		if what != 'status' and filters.get('status'):
			currently_selected_statuses = filters['status']
##			if filters['work_status_only']:
##				self.work_only.isChecked():
##				for skip in ('wtg','hld','cmpt','omt','fin'):
##					currently_selected_statuses
			query += 'AND `status` IN (%s)\n' % join_list(filters['status'])

		if what != kUSERS and filters.get(kUSERS):
			query += 'AND `usernames` IN (%s)\n' % join_list(filters[kUSERS])

		if what==kUSERS:
			query += 'GROUP BY usernames'
		elif what=='status':
			query += 'GROUP BY status'

		#print '\n'+query

		import itertools
		import qshot.sql.helpers as sqh
		tm = time.time()
		records = sqh.execute(query, as_dict=False)

		#print 'EXECUTE QUERY:', time.time()-tm
		if what=='status':
			STATSUTSUS = records.fetchall()
			records = [record[1].split(', ') for record in STATSUTSUS]
		elif what != 'status2':
			records = [record[0].split(', ') for record in records.fetchall()]
		if len(current_selection)==1:
			records.append(current_selection)
		elif current_selection:
			records.extend([[x] for x in current_selection])

		records = sorted(set([(record, None) for record in itertools.chain(*records)]))


	#gui_values = get_gui_values(self)
	if what == 'status2' and task_sidebar.NEW_STYLE_BOXES:
		filters.pop('status2', None)
		columns = [m.func.count(m.Task.status), m.Task.status]
		group_by = m.Task.status
		filters = get_filters(self, **filters)

		import qshot.sql._find.find_shots as find_shots
		reload(find_shots)

		records2 = find_shots.find_tasks(filters['conditions'],
		                                 columns = columns,
		                                 group_by = group_by,
		                                 dates = filters.get('dates'),
		                                 exclude_omitted = False)
		records2 = records2.extract()

##		if not len(records) == len(records2):
##			print '='*80
##			print filters['conditions']
##			print query
##			tits_and_tats.print_()
##			print len(records), len(records2)
##			print '*'*80
		#return current_selection, records2


	if records:
		if what!='status2':
			w = self.listWidget
			ROW_HEIGHT = w.rectForIndex(w.indexFromItem(w.item(0))).height()
			ROW_HEIGHT = 16
			height = 30 + len(records)*ROW_HEIGHT
			height = [height, 220][height > 220]
			height = [height, 60][height < 60]

		if what == 'status':
			# sort statuses by weight
			statuses = []
			for r in records:
				statuses.append(config_tasks.STATUSES[r[0]])
			statuses = sorted(statuses, key=lambda st: st['weight'])
			records = [(st['code'], st['icon']) for st in statuses]

		if what == 'status2' and task_sidebar.NEW_STYLE_BOXES:
			# sort statuses by weight
			statuses = []
			nada = 0

			for r in records2:
				if r['Task.status'] in (None, ''):
					nada += r['count(Task.status)']
					continue

				status = config_tasks.STATUSES[r['Task.status']]
				statuses.append({
			        'code': status.code,
			        'name': status.name,
			        'icon': status.icon,
			        'weight': status.weight,
			        'count': int(r['count(Task.status)'])
			    })
			records = sorted(statuses, key=lambda st: st['weight'])
			#records.reverse()
			#records = reversed(records)
			for i, r in enumerate(records):
				r['code'] = 'SORTHACK:%02d-%s' % (r['weight']+1, r['code'])

			if nada:
				records.append({
			        'code': 'SORTHACK:00-none',
			        'name': '(none)',
			        'icon': None,
			        'weight': 0,
			        'count': nada
			    })


		elif 'step' in what:
			steps = []
			for rec in records:
				code = rec[0]
				if code in self.steps:
					step = self.steps[code]
					steps.append([step.id, step.code, step.icon])
				else:
					# decrepated step left behind in database
					steps.append([666, code, None])
				step = sorted(steps)
				records = [(st[1], st[2]) for st in steps]

	else:
		height = 40

	if what=='status':
		STATUS_MINIMUM_HEIGHT = 100
		height = [height, STATUS_MINIMUM_HEIGHT][height < STATUS_MINIMUM_HEIGHT] + 20
		#height = STATUS_MINIMUM_HEIGHT
		#if height < self.height():
		#	height = self.height()
		#print height

	if what!='status2':
		self.setMinimumHeight(height)
		self.setMaximumHeight(height)
	else:
		self.setMinimumHeight(155)
		self.setMaximumHeight(155)

	return current_selection, records
