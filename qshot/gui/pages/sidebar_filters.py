import qshot
import qshot.qt.qthelpers as qth
import qshot.qt.QtGui as q
if 1:

	def getSidebarFilters(self, called_from):
		m = ('%s-SideBar.getSidebarFilters() - called from %s' \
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
			#if hasattr._boxType in ('entityList',):
			conditions = box.getCondition('SideBar.getFiltersNEW') 
			if conditions:
				filters['conditions']['conditions'].append(conditions)
			else:
				print 'NO CONDITIONS', box.__class__.__name__
		if filters == {'conditions': {'conditions': []}}:
			return {}
		if filters['conditions'] == {'conditions': []}:
			del(filters['conditions'])

		__CONDITIONS = filters['conditions']['conditions']
		__FILTERS = filters

		def clean_condition(fliters):
			cleaned = []
			if 'conditions' in fliters['conditions']:
				for i, c2 in enumerate(fliters['conditions']['conditions']):
					if c2['conditions']:
						cleaned.append(c2)#['conditions']#fliters['conditions']['conditions'].pop(i)
				fliters['conditions']['conditions']	= cleaned
		clean_condition(filters)
					
		qshot._pprintTooltip(self, filters, 'k920')
	
		if filters['conditions']['conditions']:
			return filters
		return {}
			

	def Box_FilterRows__getCondition(self, called_from='?', 
	                                 ignore=None, returnEmpty=False):
		if called_from!='hasFilters':
			self._info('')
		values = self.getGuiValues()
		entries = []
		ignore = ignore or []
		for k, entry in values.items():
			if entry.get('isFilter', None) is False:
				continue
			if entry['value'] not in ('',None)\
			   and k not in ignore:
				entries.append([k, entry['operator'], entry['value']])

		condition = {
	        'operator': 'all',
	        'conditions': entries,
		    '_hello': self.objectName()+'/e789'
	    }
		
		if entries or returnEmpty:
			return condition
		else:
			return {}


	def Box_Sm_ShotData__getGuiValues(self, GUIVALUES):
		values = GUIVALUES
		values['textSearch'] = {'code': 'textSearch',
		                        'enabled': True,
		                        #'negate': False,
		                        'operator': 'contains',
		                        'value': self.textSearch.text()}
		values['textSearchColumns'] = {'code': 'textSearchColumns',
		                               'enabled': None, 'isFilter': False,
		                               #'negate': None, 'operator': None,
		                               'value': self.textSearchColumns.currentIndex()}
		values['tagstr']    =  {'code': 'tagstr',
		                        'enabled': True,
		                        #'negate': False,
		                        'operator': 'contains',
		                        'value': qth.getComboValue(self.f_tagstr)}
		return values
		
	def Box_Sm_ShotData__getCondition(self, called_from='?'):
		condition = Box_FilterRows__getCondition(self, called_from,
		                                         ignore=['textSearch','tagstr'],
		                                         returnEmpty = True)
		guiValues = self.getGuiValues()
		textSearch = guiValues['textSearch']
		tagstr = guiValues['tagstr']
		entries = [] 
		import qshot.gui.pages.details_config as dconfig

		if textSearch:
			name = qth.getValue(self.textSearchColumns)
			code = [c for n,c in dconfig.TEXTSEARCH_COLUMNS if n==name][0]
			if textSearch['value']=='/':
				entries.append([code, 'is', '$NULL'])
			elif textSearch['value']:
				entries.append([code, 'contains', textSearch['value']])

		if qth.getComboValue(self.f_tagstr):
			entries.append(['tagstr', 'contains', 
			                qth.getComboValue(self.f_tagstr)])

		condition['_hello'] = self.objectName()+'/e271'
		condition['conditions'].extend(entries)	
		
		if entries:
			return condition
		else:
			return {}
	#---------------------------------------------------------------------------
	# VFX
	def Box_SmVfx__getGuiValues(self):
		values = {}
		for name, widget in self.gui.__dict__.items():
			name = name.replace('f_','')
			if isinstance(widget, q.QCheckBox):# and widget.isChecked():
				values[name] = widget.isChecked()
		values['sm_vfx'] = self.gui.f_sm_vfx.text()
		values['sm_mattepaint'] = self.gui.f_sm_mattepaint.currentText()

		data = {
		    'enabled':     True,
		    'comparision': self.comparision(), # comparision
		    'operator':    self.operator(), # operator
		    'clauses':     values # conditions
		}
		return data

	def Box_SmVfx__getFiltersSHITBANG(self, called_from='?'):
		fittebjelke = self.getGuiValues()
		mattepaint = fittebjelke['clauses'].pop('sm_mattepaint')
		searchText = fittebjelke['clauses'].pop('sm_vfx')
		comparision = fittebjelke['comparision']
		entries = []

		for name, value in fittebjelke['clauses'].items():
			if value:
				entries.append(([name, comparision, True]))

		if searchText == '/':
			entries.append(['sm_vfx', 'is_null', None])
		elif searchText:
			entries.append(['sm_vfx', 'contains', searchText])

		if mattepaint:
			entries.append(['sm_mattepaint','is',mattepaint])	

		return entries
	
	def Box_SmVfx__getCondition(self, called_from='?'):
		entries = Box_SmVfx__getFiltersSHITBANG(self, called_from)

		condition = {
	        qshot.CONDITION_GROUP_OPERATOR: self.operator(),
	        qshot.CLAUSES: entries,
		    '_hello': self.objectName()+'/e214'
	    }
		
		if entries:
			return condition
		else:
			return {}