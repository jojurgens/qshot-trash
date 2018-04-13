"""
Various methods that are being actively developed, where we want to
reload the code each time the method is called.

Some of these should have been moved back into the maijn code long time ago,
but we're keeping them here to preserver compatibility with QShot 3 for the
time being.
"""
import datetime as dt
import pprint
import qshot.qt.qthelpers as qth


def ShotSidebar_getFilters(self, caller):
	filters = self.get_standard_filters(caller)
	if filters.get('custom_search_filter', None):
		return filters

	if hasattr(self, 'custom_search_checkbox')\
       and self.custom_search_checkbox.isChecked():
		key, value = self.custom_search.text().split(':')
		filters['conditions'] = {'operator': 'all',
	                             'conditions': [[key, 'is', value.split(',')]]}
		return filters

	sequences = self.boxes['seqlist'].content.selected_entities()

	if 'tasks' in self.boxes:
		linked_tasks = self.boxes['tasks'].content.get_values()
		#WHAT THE FLYING FUCK!
		if linked_tasks \
	       and 'quickfilters' in self.boxes \
	       and self.boxes['quickfilters'].has_status_filters():
			# 2016-09-04 moved quicksearch
			import qshot.entities.shot.page.shot_sidebar_sm_quicksearch as quicksearch
			quicksearch._sidebar_get_quickfilters(self, linked_tasks)
			"""
			# hacky business - need to use 'any' operator if user has
			# selected shoot AND clean/comp buttons
			# Todo: Disable TaskBox while QuickFilters are active
			# ToDoDo: Have a hidden TaskBox that QuickFilters can use
			# ToDoDoDo: Don't depend on TaskBox at all
			# ToDoDoDoDo: Why 'any' queries so goddamn slow
			values = self.boxes['quickfilters'].status
			status_shoot = [x for x in values \
							if x in ('shoot_wtg','shoot_ip','shoot_fin')]
			if status_shoot and ('clean_ip' in values or 'comp_ip' in values)\
			   or sorted(values)==['clean_ip', 'comp_ip']:
				linked_tasks['operator'] = 'any'
			else:
				linked_tasks['operator'] = 'all'
			"""
	else:
		# no tasks in movie page, which inherits this
		linked_tasks = None
	#filters['deleted'] = not self.hide_deleted.isChecked()

	if linked_tasks:
		filters['linked'] = {'Task': linked_tasks}
	del(linked_tasks)

	filters['text_search'] = self.SEARCH_FIELD_UGLY_HACK.text()

	filters['conditions'] = {'operator': 'all', 'conditions': []}
	# todo 2015-05-12: Find boxes automatically
	if 'sm_vfx' in self.boxes:
		vfx_conditions = self.boxes['sm_vfx'].get_filters('SideBar.get_filters')
		if vfx_conditions:
			filters['conditions']['conditions'].append(vfx_conditions)

	# SOLAN MISC SHOT SEARCHES
	if 'sm_misc' in self.boxes:
		shot_data_conditions = self.boxes['sm_misc'].get_filters('SideBar.get_filters')
		if shot_data_conditions:
			filters['conditions']['conditions'].append(shot_data_conditions)

	if 'qube' in self.boxes:
		shot_data_conditions = self.boxes['qube'].get_filters('SideBar.get_filters')
		if shot_data_conditions:
			filters['conditions']['conditions'].append(shot_data_conditions)

	if 'sm_shoot_more' in self.boxes:
		shoot_conditions = self.boxes['sm_shoot_more'].get_filters('SideBar.get_filters')
		if shoot_conditions:
			filters['conditions']['conditions'].append(shoot_conditions)

		if 'sm_offline' in self.boxes:
			shoot_conditions = self.boxes['sm_offline'].get_filters('SideBar.get_filters')
		if shoot_conditions:
			filters['conditions']['conditions'].append(shoot_conditions)

	if 'knutsen_box' in self.boxes:
		knut_conditions = self.boxes['knutsen_box'].get_filters('SideBar.get_filters')
		if knut_conditions:
			filters['conditions']['conditions'].append(knut_conditions)

	if self._stopMotion and self.config_page['page_type']=='Shot':
		# very hacky
		import qshot.entities.shot.page.shot_sidebar_scratch as scr
		quickfilters = scr.get_sm_quickFilters(self, filters)
		if quickfilters:
			filters['conditions']['conditions'].extend(quickfilters[0])
			if quickfilters[1]:
				filters['linked'] = {'Task': quickfilters[1]}

	if not filters['conditions']['conditions']:
		del(filters['conditions'])

	print '.' + ('-'*20) + ('#94839 getFilters() (%s)'  % caller) + ('.'*20)
	import pprint
	pprint.pprint(filters, width=200)
	#from qshot.api.find import find
	#renderquery = find('Renderjob', conditions=filters, return_query=True)
	#print renderquery.format_query()
	print '.'*80

	return filters

def getQubeGuiValues(self):
	values = {}
	for name, widget in self.gui.__dict__.items():
		if name.startswith('w_'):
			values[name[2:]] = qth.getValue(widget)

	if not isinstance(values['date'], dt.date):
		if hasattr(values['date'], 'toPyDate'):
			values['date'] = values['date'].toPyDate()
		else:
			values['date'] = values['date'].toPython()

	values['_filter_by_status'] = any([getattr(self.gui, w).isChecked()
                                           for w in ['w_status_complete', 'w_status_failed',
                                                     'w_status_pending', 'w_status_running']])
	if not self.gui.w_rendertype.isVisible():
		values['rendertype'] = ''

	return values

##class SimpleFilter(list):
##	def __init__(self, column, operator, value):
##		super(SimpleFilter, self).__init__([column, operator, value])
##	def __repr__(self):
##		return 'FLT'+str([self[0],self[1],self[2]])
##if __name__=='__main__':
##	assert isinstance(SimpleFilter(1,2,3), list)
##	#assert isinstance(SimpleFilter(1,2,3), tuple)
##	assert isinstance(SimpleFilter(1,2,3), SimpleFilter)


def getQubeFilters(project_id, values):
	statuses = []
	filters = [['project_id', 'is', project_id]]
	OP, COND = 'operator', 'conditions'
	FLT = list
	conditions = {
	    OP: 'all',
	    COND: filters,
	    'this_gonna_be_changed_in_qshot3':'qube',
	    'custom_search':True}

	if values['status_blocked']:
		statuses.append('blocked')
	if values['status_pending']:
		statuses.append('pending')
	if values['status_running']:
		statuses.append('running')
	if values['status_failed']:
		statuses.append('failed')
	if values['status_complete']:
		statuses.append('complete')

	# TODO @3404a: API query builder fails if FIRST entry in a condition is another
	# condition, and the subsequent entries are simple filters. It works when
	# putting a simple filter before the condition (as we do above with project_id).
##	if 'completed' in statuses:#==['complete']:
##		# pil of bugs here: Test soon
####		cond = {OP: 'any',
####	            COND:[{OP: 'all',
####	                   COND: [FLT(['status', 'is', 'completed']),
####		                      # ('status_override', 'is_not', 'ignored') is probably redundant,
####		                      # but should to do some testing with this query
####	                          FLT(['status_override', 'is_not', 'ignored'])]},
####		              #FLT(['status_override', 'is', 'complete'])
####		              ]}
##
##		other_statuses = [x for x in statuses if x!='completed']
##		cond = {OP: 'any',
##	            COND:[
##		            FLT(['status', 'is', ['completed']+other_statuses]),
##		            FLT(['status_override', 'is', 'completed'])
##		        ]
##		    }
##
##		filters.append(cond)
##		filters.append(FLT(['status_override', 'is_not', 'ignored']))
##	elif statuses:
	# kutoppen: q012.0_s003.0 - main v001 (ass, raymond) 192923
	if statuses:
##		statusclauses = []
##		for stat in statuses:
##			statusclauses.extend([
##			    {'conditions': [['status', 'is', stat],
##			                    ['status_override','is','']],
##			     'operator': 'all'},
##			    {'conditions': [['status_override','is',stat]],
##			                      'operator': 'any'}])
####			statusclauses.append({'conditions': [['status_override','is',stat]],
####			                      'operator': 'any'})
####			statusclauses.append([['status_override','is',stat]])
##
##		filters.append({'conditions': statusclauses,
##		                 'operator': 'any'})
		filters.append({
		    'conditions': [{
		        'conditions': [['status', 'is', statuses],
		                       ['status_override','is','']],
		        'operator': 'all'
		        },{
		        'conditions': [['status_override','is',statuses]],
		        'operator': 'all'}],
		    'operator': 'any'
		})

		print '='*100
		pprint.pprint(filters)
		print '.'*100

	if statuses and values['enable_date_search']:
		date = values['date']
		operator = {'Before': '<', 'On': 'is', 'Since':'>='}[values['date_when']]
		if values['date_action']=='All':
			filters.append({OP: 'any',
			                COND:[['timesubmit',   operator, date],
			                      ['timestart',    operator, date],
			                      ['timecomplete', operator, date]]})
		else:
			column = {'Submitted': 'timesubmit',
			          'Started': 'timestart',
			          'Completed': 'timecomplete'}
			column = column[values['date_action']]
			filters.append([column, operator, values['date']])

	if len(filters) > 1:
		if values['rendertype'] == 'Render (all)':
			filters.append(FLT(['rendertype', 'is', ['render',
			                                        'render_extra',
			                                        'render_main',
			                                        'render_preview',
			                                        'render_still',
			                                        'render_test']]))
		elif values['rendertype'] == 'Render (main)':
			filters.append(['rendertype', 'is', 'render_main'])

		elif values['rendertype'] == 'Preview':
			filters.append(['rendertype', 'is', ['render_preview', 'render_still']])

		elif values['rendertype'] == 'Render (extra layers)':
			filters.append(['rendertype', 'is', 'render_extra'])

		elif values['rendertype'] == 'Render Main/Extra':
			filters.append(['rendertype', 'is', ['render_main', 'render_preview']])

		elif values['rendertype'] == 'Stills':
			filters.append(['rendertype', 'is', 'render_still'])

		elif values['rendertype']  in ('Nuke', 'Comp'):
			filters.append(['rendertype', 'is', 'comp'])

		elif values['rendertype'] in ('Ass','Houdini','Comp'):
			filters.append(['rendertype', 'is', values['rendertype'].lower()])

		elif values['rendertype'] != '':
			raise ArithmeticError(values['rendertype'])

		return conditions
	return {}

def qubeSetEnabledWidgets(self):
##	def clickedCompletedButton(*x):
##		what = qth.getComboValue(self.gui.w_date_what)
##		if what=='Completed':
##			self.gui.w_status_pending.setChecked(False)
##			self.gui.w_status_running.setChecked(False)
##			self.gui.w_status_failed.setChecked(False)
##			self.gui.w_status_all.setChecked(False)
##			self.gui.w_status_complete.setChecked(True)
##			self.onChanged()
##	self.gui.w_date_action.currentIndexChanged.connect(clickedCompletedButton)

	values = self.getGuiValues()
	#if self.gui.w_filter_by_status.isChecked():
	statusChecked = any([w.isChecked() for w in self.statusButtons()])
	dateWidgets = [self.gui[x] for x in ('w_date_action', 'w_date_when',
	                                     'w_date', 'num_days_checkBox')]
##	if statusChecked:
##		self.gui.w_enable_date_search.setEnabled(True)
##		self.gui.w_enable_date_search.clicked.emit(True)
##	else:
	self.gui.w_enable_date_search.setEnabled(statusChecked)
	[w.setEnabled(statusChecked) for w in dateWidgets]

	self.gui.num_days_spinBox.setEnabled(self.gui.num_days_checkBox.isChecked()
	                                     if statusChecked else False)
		#self.gui.w_enable_date_search.clicked.emit(False)
##		if ((f['status_pending'] or f['status_running'])\
##		    and not f['status_failed']
##		    and not f['status_complete']):
##			enableDateWidgets = False
##			else:
##				enableDateWidgets = True
##		else:
##			enableStatusWidget = True
##			enableDateWidgets = True
##	else:
##		enableStatusWidget = False
##		enableDateWidgets = False
##
##	for w in ('w_rendertype', 'w_status_pending', 'w_status_running',
##              'w_status_failed', 'w_status_complete'):
##		getattr(self.gui, w).setEnabled(enableStatusWidget)
##
##	self.gui.w_date_action.setEnabled(enableDateWidgets)
##	self.gui.label.setEnabled(enableDateWidgets)
##	self.gui.w_date.setEnabled(enableDateWidgets)

##	jobTypes = {
##	    "ass"
##	    "cache"
##	    "command"
##	    "comp"
##	    "denoise"
##	    "houdini"
##	    "movie"
##	    "render"
##	    "render_extra"
##	    "render_main"
##	    "render_preview"
##	    "render_still"
##	    "render_test"
##	    "rvio"
##	    "sim"
##	    "test"
##	    """


def qubeSetNumDays(self):
	days = self.gui.num_days_spinBox.value()
	self.gui.w_date.setDate(dt.date.today()-dt.timedelta(days=days))
	self.onChanged()

def qubeSetToday(self):
	statusButtons = [self.gui['w_'+x] for x in ['status_blocked', 'status_complete',
	                        'status_failed', 'status_pending', 'status_running']]
	self.gui.w_date.setDate(dt.date.today())

	if not any([b.isChecked() for b in statusButtons]):
		[b.setChecked(True) for b in self.statusButtons()]

	self.gui.w_enable_date_search.setChecked(True)
	self.gui.w_enable_date_search.clicked.emit(True)

def get_sm_quickFilters(self, filters):
	today = dt.datetime.now().strftime('%A').lower()
	quick_conditions = self.boxes['quickfilters'].get_filters('SideBar.get_filters')
	#if quick_conditions:
	#	filters['conditions']['conditions'].extend(quick_conditions)

	# filthy hacking to make sure seqlist lights up in pretty blue if this
	# is still initial load and something has been selected
	if filters.get('sequences'):
		self.accordions['seqlist'].setShowClearButton(True, repaint=True)

	# even filthier hacking to include shots that are still shooting but not on date in question
	if quick_conditions and quick_conditions[0][2] in (today, 'this_week'):
		linked = {'conditions': [{'conditions': [['status', 'is', ['ip','rev']],
		                                         ['step', 'is', 'shoot'],
		                                         ['link_type', 'is', 'Shot']],
		                          'operator': 'and'}],
		          'operator': 'all',
		          'operator_above_hackyschmack': 'fuck yeah'}
	else:
		linked = None

	return quick_conditions, linked


def odd_boxes(self, boxes):
	boxes.sm_misc = ('sm_misc', 'Shot Data')
	#boxes.sm_shoot_more = ('sm_shoot_more', 'Shoot')
	boxes.sm_vfx = ('sm_vfx', 'Vfx')

def elias_boxes(self, boxes):
	boxes.sm_misc = ('sm_misc', 'Shot Data')

def knerten_boxes(self, boxes):
	boxes.sm_misc = ('sm_misc', 'Shot Data')

# deperecated:


##		for code, box in self.boxes.items():
##			self.accordions[code].clear_selection.connect(
##				lambda b=box: b.clear_selection())


##	def apply_sidebar_settings(self):
##		super(SideBar, self).apply_sidebar_settings()
####		if 'quickfilters' in self.boxes:
####			quickf = self.boxes['quickfilters']
####			#status = quickf.get_saved_settings().get('status')
####			#if status:
####			"""Set QuickFilters box, AND Task box if any relevant status buttons
####			were previously checked. Note that this should NOT fire a filters changed
####			event that will then call grid.load, as that is done no matter what by
####			EntityPage."""
####			quickf.apply_settings()
##
##		for box in self.boxes.values():
##			if hasattr(box, 'apply_settings'):
##				box.apply_settings()
##		self.set_accordion_clearButton()



if 1:
	import time

	def sec_or_min(frames, fps=24):
		if frames > 86400:#(fps*60*60)  bug: 24fps, wont work w frames > 2 hours
			frames -= 86400
			seconds = round((frames/fps))

			import datetime as dt
			sec = dt.timedelta(seconds=seconds)
			d = dt.datetime(1,1,1) + sec
			return '1hr, %i min, %i sec' % (d.minute, d.second)
		else:
			seconds = round((frames/fps))
			if seconds > 120:
				import datetime as dt
				sec = dt.timedelta(seconds=seconds)
				d = dt.datetime(1,1,1) + sec
				return '%i min, %i sec' % (d.minute, d.second)
			return '%i sec' % seconds

	def get_info(self, length_key=''):
		tm = time.time()
		what = self.page_type.lower() + 's'
		if not length_key:
			# cheap Shot/Take page hack
			length_key = ['cut_duration', 'length_real'][self.page_type=='Take']

		if not self.ENTITY_LIST2:
			return ''

		shots_by_type = {
		    'main': {'shots': [x for x in self.ENTITY_LIST2 if not x['parent_id']]},
		    'nochild': {'shots': [x for x in self.ENTITY_LIST2
		                          if not x['parent_id'] and not x['_cache_parent_child']]},
		    'parent': {'shots': [x for x in self.ENTITY_LIST2
		                         if x['_cache_parent_child'] and not x['parent_id']]},
		    'child': {'shots': [x for x in self.ENTITY_LIST2 if x['parent_id']]},
		    }

		for k,v in shots_by_type.items():
			if not v['shots']:
				shots_by_type[k] = {}
			else:
				shots_by_type[k].update({'count': len(v['shots']), 'length': 0, 'atleast':''})

		slected = self.get_selected_entities()
		slected_mainshots = 0
		slected_childshots = 0
		items = self.get_selected_entities()
		count_selected = len(items)
		count_all = (shots_by_type['main'].get('count',0)
		             + shots_by_type['child'].get('count',0))

		#for s in self.ENTITY_LIST2:


		if shots_by_type['main']:
			text = '%i %s' % (shots_by_type['main']['count'], what)
		else:
			text = ''
		approx = ''
		#if shots_by_type['child']:
		#	if not slected:
		for category, data in shots_by_type.items():
			if data:
				for x in data['shots']:
					if x[length_key]:
						data['length'] += x[length_key]
					else:
						data['atleast'] = 'At least '

		if shots_by_type['main'] and shots_by_type['child']\
		   and (not slected or len(slected)==len(self.ENTITY_LIST2)):
				fps = 24
				shots_by_type['main']['seconds'] = int(shots_by_type['main']['length']) / fps
				shots_by_type['child']['seconds'] = int(shots_by_type['child']['length']) / fps
				shots_by_type['total'] = {
				    'count': shots_by_type['main']['count'] + shots_by_type['child']['count'],
				    'length': shots_by_type['main']['length'] + shots_by_type['child']['length'],
				    'seconds': shots_by_type['main']['seconds'] + shots_by_type['child']['seconds']}


				text = ('{main[count]} shots/{child[count]} subshots'
				        ' - {main[length]}/{child[length]} frames,'
				        ' ({main[seconds]}/{child[seconds]} seconds)'
				        ' - Total: {total[count]} shots, {total[length]}'
				       ' frames ({total[seconds]} seconds) ').format(**shots_by_type)
				return text



		if items and count_all!=count_selected:
			text = '%i/%s %s' % (count_selected, count_all, what)
			frames = 0
			for x in items:
				if x[length_key]:
					frames += x[length_key]
				else:
					approx = 'At least '
			if frames >  0:
				seconds = sec_or_min(frames)
				text += ' - %s%i frames  (%s)' % (approx, frames, seconds)

		elif self.ENTITY_LIST2:
			frames = 0
			for x in self.ENTITY_LIST2:
				if x[length_key]:
					frames += x[length_key]
				else:
					approx = 'At least '
			if frames >  0:
				seconds = sec_or_min(frames)
				text += ' - %s%i frames  (%s)' % (approx, frames, seconds)
		else:
			text = 'xxx'
		#self.__debug(text)

##		if CONFIG.IS_DEV:
##			return str(round(time.time()-tm,2)) + 's ' + text
		return text