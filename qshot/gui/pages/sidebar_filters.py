import qshot.qt.qthelpers as qth
import qshot.qt.QtGui as q
if 1:

	def getFiltersNEW(self, called_from):
		m = ('%s-SideBar.getFiltersNEW() - called from %s' \
		     % (self.config_page['page_type'], called_from))
		self._info(m)
		print m

##		ID = int(time.time())
##		self.LOAD_IDS.append(time.time())
##		filters = {'uid': ID, 
##		           'custom_search_filter': False}

		if hasattr(self, 'custom_search_checkbox')\
		   and self.custom_search_checkbox.isChecked():
			key, value = self.custom_search.text().split(':')
			filters = {
			    'custom_search_filter': True,
			    'conditions': {'operator': 'all',
			                   'conditions': [[key, 'is', value.split(',')]]}
			}
			return filters
		
		filters = {'conditions': {'conditions': []}}

		if hasattr(self, 'SEARCH_FIELD_UGLY_HACK')\
		   and self.SEARCH_FIELD_UGLY_HACK.text():
			filters['text_search'] = self.SEARCH_FIELD_UGLY_HACK.text()

		if 'tasks' in self.boxes:
			linked_tasks = self.boxes['tasks'].content.get_values()
			#WHAT THE FLYING FUCK!
			if linked_tasks and 'quickfilters' in self.boxes \
			   and self.boxes['quickfilters'].has_status_filters():
				# hacky - need to use 'any' operator if user has
				# selected shoot AND clean/comp buttons
				# Todo: Disable TaskBox while QuickFilters are active
				# ToDoDo: Have a hidden TaskBox that QuickFilters can use
				# ToDoDoDo: Don't depend on TaskBox at all
				# ToDoDoDoDo: Figure out why any' queries are so goddamn slow
				# ToDoDoDoDoDo: Do all of the above
				values = self.boxes['quickfilters'].status
				status_shoot = [x for x in values \
				                if x in ('shoot_wtg','shoot_ip','shoot_fin')]
				if status_shoot and ('clean_ip' in values or 'comp_ip' in values)\
				   or sorted(values)==['clean_ip', 'comp_ip']:
					linked_tasks['operator'] = 'any'
				else:
					linked_tasks['operator'] = 'all'
			if linked_tasks:
				filters['linked'] = {'Task': linked_tasks}	

		for code, box in self.boxes.items():
			if code in ('tasks', ):
				continue
				
			if code=='quickfilters':
				print 'skip quickfilters'
				continue
			if box._boxType in ('entityList',):
				conditions = box.getCondition('SideBar.getFiltersNEW') 
				if conditions:
					filters['conditions']['conditions'].append(conditions)
			else:
				print 'SKIP BOX', box.__class__.__name__
		if filters == {'conditions': {'conditions': []}}:
			return {}
		if filters['conditions'] == {'conditions': []}:
			del(filters['conditions'])
		CONDITIONS = filters['conditions']['conditions']

		import pprint
		try:
			self.setToolTip('<pre>%s</pre> #3920' % pprint.pformat(filters))	
		except Exception as err:
			self.setToolTip('%s - #3920' % repr(err))
	
		return filters

	#def _build_condition(condition, entries):
	#	if entries:
			

	def Box_FilterRows__getFilters(self, called_from='?', returnEmpty=False):
		if called_from!='hasFilters':
			self._info('')
		values = self.getValues()
		entries = []
		url = []
		for k, entry in values.items():
			if entry['value'] not in ('',None):
				entries.append([k, entry['operator'], entry['value']])

		#if entries:
		condition = {
	        'operator': 'all',
	        'hello': 'Box_FilterRows.getFilters',
	        'called_from': called_from,
	        'conditions': entries
	    }
		return condition

	def _cleanupConditionResult(condition, filtersOnly):
		if filtersOnly:
			return condition['condition']
		else:
			if condition['conditions']:
				return condition
		return []

	def Box_SolanMisc__getCondition(self, called_from='?', filtersOnly=False):
		condition = Box_FilterRows__getFilters(self, called_from, True)
		entries = [] 
		import qshot.gui.pages.details_config as dconfig
		searchText = self.textSearch.text()
		if searchText:
			name = qth.getValue(self.textSearchCombo)
			code = [c for n,c in dconfig.TEXTSEARCH_COLUMNS if n==name][0]
			if searchText=='/':
				entries.append([code, 'is_null', None])
			else:
				entries.append([code, 'contains', searchText])
		if qth.getComboValue(self.f_tagstr):
			entries.append(['tagstr', 'contains', qth.getComboValue(self.f_tagstr)])

		if entries:
			condition['hello2'] = 'Box_SolanMisc'
			condition['conditions'].extend(entries)	

		return _cleanupConditionResult(condition, filtersOnly)


	def Box_SolanVfx__getFiltersNEW(self, called_from='?'):
		comparision = self.comparision()
##		match_how = 'all'
##		if self.gui.rb_match_any.isChecked():
##			match_how = 'any'

		entries = []
		for name, widget in self.gui.__dict__.items():
			name = name.replace('f_','')
			if isinstance(widget, q.QCheckBox) and widget.isChecked():
				entries.append(([name, comparision, True]))

		searchText = self.gui.f_sm_vfx.text()
		if searchText == '/':
			entries.append(['sm_vfx', 'is_null', None])
		elif searchText:
			entries.append(['sm_vfx', 'contains', searchText])

		if self.gui.f_sm_mattepaint.getValue():
			entries.append(self.gui.f_sm_mattepaint.getCondition())

		if entries:
			result = {
			    qshot.CONDITION_GROUP_OPERATOR: self.operator(),
			    qshot.CLAUSES: entries
			}
			return result
		return {}