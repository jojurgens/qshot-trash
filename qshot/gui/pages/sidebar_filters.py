"""
Most fiter getting methods are gathered up in this file, to make debugging easier
"""
import qshot
import qshot.qt.qthelpers as qth
import qshot.qt.QtGui as q
import qshot.api.query_condition as query_condition
import qshot.lib.debug

if 1:

	def getSidebarFilters(self, caller):
		m = ('%s-SideBar.getSidebarFilters() - called from %s' \
		     % (self.config_page['page_type'], caller))
		self._info(m)

		if self.customSearch.checkBox.isChecked():
			key, value = self.customSearch.lineEdit.text().split(':')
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

		linked_tasks = None
		if 'tasks' in self.boxes:
			linked_tasks = self.boxes['tasks'].getCondition()
			if linked_tasks:
				filters['qq_linked'] = {'Task': linked_tasks}

# disabled StopMotion QuickFilters
# Todo: Disable TaskBox while QuickFilters are active
# ToDoDo: Have a hidden TaskBox that QuickFilters can use
# ToDoDoDo: Don't depend on TaskBox at all
# ToDoDoDoDo: Figure out why any' queries are so goddamn slow
# ToDoDoDoDoDo: Do all of the above
##			if linked_tasks and 'quickfilters' in self.boxes \
##			   and self.boxes['quickfilters'].has_status_filters():
##				# hacky - need to use 'any' operator if user has
##				# selected shoot AND clean/comp buttons

##				values = self.boxes['quickfilters'].status
##				status_shoot = [x for x in values \
##				                if x in ('shoot_wtg','shoot_ip','shoot_fin')]
##				if status_shoot and ('clean_ip' in values or 'comp_ip' in values)\
##				   or sorted(values)==['clean_ip', 'comp_ip']:
##					linked_tasks['operator'] = 'any'
##				else:
##					linked_tasks['operator'] = 'all'

		for code, box in self.boxes.items():
			if code in ('tasks', ):
				continue

			conditions = box.getCondition('SideBar.getSidebarFilters')
			if conditions:
				filters['conditions']['conditions'].append(conditions)

		if filters == {'conditions': {'conditions': []}}:
			return {}
		#query_condition.clean_condition(filters['conditions'])

		qshot.lib.debug.pprintTooltip(self, filters, 'k920')

		if linked_tasks:
			return filters
		if filters['conditions']['conditions']:
			return filters
		return {}


	def Box_FilterRows__getCondition(self, caller='?',
	                                 ignore=None, returnEmpty=False):
		self._info('') if caller != 'hasFilters' else self

		values = self.getGuiValues()

		entries = []
		ignore = ignore or []

		special_wildcard_condition_hack = False
		for k, entry in values.items():
			if entry.get('isFilter', None) is False:
				continue
			if isinstance(entry['value'], dict):
				print Exception("Box_FilterRows__getCondition: entry['value'] is dict")
				entry = entry.copy()
				entry['value'] = entry['code'] # 2015-10-30
			if entry['value'] not in ('',None, [])\
			   and k not in ignore:
				# special Version hack - use wildcards for fx, fix, custom layers
				# move this to version_sidebar.Layer box
				if self.__dict__.get('what') == 'layer':
					value = entry['value']
					values = [x for x in entry['value'] if not x.endswith('*')]
					values_wc = [x.replace('*','') for x in entry['value']
					             if x.endswith('*')]
					if values and values_wc:
						condition = {
						    'operator': 'any',
						    '_hello': 'layer wildcard 38930',
						    'conditions': [['layer','is',values],
						                   ['layer','startswith',values_wc]]}
						special_wildcard_condition_hack = True
					elif values_wc:
						entries.append([k, 'startswith', values_wc])
					else:
						entries.append([k, entry['operator'], entry['value']])
				else:
					if entry['value'] == '- Any':
						entries.append([k, 'is_not', '$NULL'])
					elif entry['value'] == '- None':
						entries.append([k, 'is', '$NULL'])
					else:
						entries.append([k, entry['operator'], entry['value']])

		if not special_wildcard_condition_hack:
			condition = {
			    'operator': 'all',
			    'conditions': entries,
			    '_hello': self.objectName()+'/e789'
			}

		if (entries or special_wildcard_condition_hack) or returnEmpty:
			return condition
		else:
			return {}


	def Box_SmShotData__getGuiValues(self, GUIVALUES):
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


	def Box_SmShotData__getCondition(self, caller='?'):
		import qshot.qt.qthelpers as qth
		import qshot.api.query_condition as query_condition

		# 2.6.5
		"""entries, puppet_count = self._getClearableComboFilters()
		if entries \
	       and caller not in ('has_filters','save_settings>setToolTip'):
			# should have and/or toggle here
			entries = m2m_query_hack(entries, self._project_id)
		if puppet_count:
			entries.append(puppet_count)"""

		guiValues = self.getGuiValues()
		entries = []
		for k in ('sm_prop_anim','sm_puppet','location'):
			if guiValues[k]['value']:
				entries.append(guiValues[k])
		if entries \
	       and caller == 'SideBar.getSidebarFilters':
			# should have and/or toggle here
			entries = query_condition._m2m_query_hack(entries, self._project_id)

		searchText = self.textSearch.text()
		if searchText:
			name = qth.getValue(self.textSearchColumns)
			code = [c for n,c in self.dconfig.TEXTSEARCH_COLUMNS if n==name][0]

			if searchText=='/':
				entries.append([code, 'is', '$NULL']) # i3ww-a21
			elif searchText=='*':
				entries.append([code, 'is_not', '$NULL']) # i3ww-a21
			else:
				entries.append([code, 'contains', searchText])

		if qth.getComboValue(self.f_tagstr):
			entries.append(['tagstr', 'contains', qth.getComboValue(self.f_tagstr)])
		if entries:
			filters = {
		        'operator': 'all',
		        'hello': 'Box_SmShotData.filters',
		        'conditions': entries
		    }
		else:
			filters = {}

		if filters and caller not in ('hasFilters','save_settings>setToolTip'):
			print 'Box_SmShotData.filters:'
			import pprint
			pprint.pprint(filters)
		return filters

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


	def Box_SmVfx__getFiltersSHITBANG(self, caller='?'):
		fittebjelke = self.getGuiValues()
		mattepaint = fittebjelke['clauses'].pop('sm_mattepaint')
		searchText = fittebjelke['clauses'].pop('sm_vfx')
		comparision = fittebjelke['comparision']
		entries = []

		for name, value in fittebjelke['clauses'].items():
			if value:
				entries.append(([name, comparision, True]))

		if searchText == '/':
			entries.append(['sm_vfx', 'is', '$NULL']) # i3ww-a21
		elif searchText == '*':
			entries.append(['sm_vfx', 'is_not', '$NULL']) # i3ww-a21
		elif searchText:
			entries.append(['sm_vfx', 'contains', searchText])

		if mattepaint:
			entries.append(['sm_mattepaint','is',mattepaint])

		return entries

	def Box_SmVfx__getCondition(self, caller='?'):
		entries = Box_SmVfx__getFiltersSHITBANG(self, caller)

		condition = {
	        qshot.CONDITION_GROUP_OPERATOR: self.operator(),
	        qshot.CLAUSES: entries,
		    '_hello': self.objectName()+'/e214'
	    }

		if entries:
			return condition
		else:
			return {}

# this totally isnt merged from 2.5 yet:

def SmSidebar__getClearableComboFilters(self, entries):
	if entries:
		assets_contains = []
		assets_not_contains = []
		for i, entry in enumerate(entries):
			if entry[0] in ('location', 'sm_puppet', 'sm_prop_anim'):
				if isinstance(entry[2], (list, tuple)):
					raise NotImplementedError('assets.extend(entry[2])')
				else:
					if entry[1] in ('is', 'contains'):
						assets_contains.append(entry[2])
					else:
						assets_not_contains.append(entry[2])
				entries.pop(i)
		if assets_contains:
			entries.append(['assets', 'contains', assets_contains])
		if assets_not_contains:
			entries.append(['assets', 'not_contains', assets_not_contains])
	print '\n'.join(map(str, entries))
	return entries