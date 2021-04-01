"""
Most filter getting methods are gathered up in this file, to make debugging easier
"""
from __future__ import print_function
import qshot
from qshot import constants as c
import qshot.qt.qthelpers as qth
import qshot.qt.QtGui as q
import qshot.lib.debug

if 1:
	def getSidebarFilters(self, caller, extraFilters=None): # Main filter method!
		msg = ('%s-SideBar.getSidebarFilters() - called from %s' \
		       % (self.config_page['page_type'], caller))
		self._log.info(msg)
		extraFilters = extraFilters or []

		if self.gui.customSearch.checkBox.isChecked():
			# FIXME issues/76 2019-02-28: custom_search_filter stuff is done by
			# both SideBar.get_standard_filters() and sidebar_filters.getSidebarFilters().
			# Should only happen in one place
			self._log.debug('custom_search_filter')

			# tried to implement Qshot url system. Doesn't work at all. Keep this for reference:
			##if customSearch.text().startswith('qshot://'):
			##	filters.update({
			##	    'url': True,
			##		'custom_search_filter': True,
			##	    c.sidebar_textSearch: customSearch.text()})
			##	return filters

			key, value = self.gui.customSearch.lineEdit.text().split(':')
			filters = {
			    'conditions': {
			        'operator': 'all',
			        'conditions': [[key, 'is', value.split(',')]]}
			}
			if extraFilters:
				filters['conditions']['conditions'].extend(extraFilters)
			return filters

		filters = {'conditions': {'conditions': extraFilters}}

		if hasattr(self, 'SEARCH_FIELD_UGLY_HACK')\
		   and self.SEARCH_FIELD_UGLY_HACK.text():
			self._log.debug('text_search')
			filters['text_search'] = self.SEARCH_FIELD_UGLY_HACK.text()

		for code, box in self.boxes.items():
			conditions = box.getCondition('SideBar.getSidebarFilters')
			if conditions:
				if code == c.sb_tasks:
					filters['qq_linked'] = {'Task': conditions}
				else:
					filters['conditions']['conditions'].append(conditions)

		if filters == {'conditions': {'conditions': []}}:
			return {}
		qshot.lib.debug.pprintTooltip(self.sideBarWidget, filters, 'k920')

		if (filters['conditions']['conditions']
		    or any([x in filters for x in ('qq_linked','text_search')])):
			return filters
		return {}


	def ComboFilterBox__getCondition(self, caller='?',
	                                 ignore=None, returnEmpty=False):
		self._log.debug('') if caller != 'hasFilters' else self

		values = self.getGuiValues()

		entries = []
		ignore = ignore or []

		special_wildcard_condition_hack = False
		for k, entry in values.items():
			if entry.get('isFilter', None) is False:
				continue
			if isinstance(entry['value'], dict):
				print(Exception("ComboFilterBox__getCondition: entry['value'] is dict"))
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
					if entry['value'] == c.FILTER_ANY:
						entries.append([k, 'is_not', '$NULL'])
					elif entry['value'] == c.FILTER_ANY:
						entries.append([k, 'is', c.FILTER_NULL])
					else:
						entries.append([k, entry['operator'], entry['value']])

		# Cheap subshot custom search hack
		# Should define what filters to use in the filterRowConfigs declaration
		for i, entry in enumerate(entries):
			if entry[0]=='subshots':
				criterion = entry[2]
				null = '$NULL'
				if criterion=='Parent':
					entries[i] = ['parent_id', 'is', null]
					entries.insert(i, ['_cache_parent_child', 'is_not', null])
				elif criterion=='Not Parent/SubShot':
					entries[i] = ['parent_id', 'is', null]
					entries.insert(i, ['_cache_parent_child', 'is', null])
				elif criterion=='SubShots':
					entries[i] = ['parent_id', 'is_not', null]
				elif criterion=='Parent+SubShots':
					entries[i] = {'operator': 'any',
					              'conditions': [['parent_id', 'is_not', null],
					                            ['_cache_parent_child', 'is_not', null]]}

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
		import qshot.config as CONFIG
		tags = self.f_tagstr.getValue()
		values['tagstr']    =  {'code': 'tagstr',
		                        'enabled': True,
		                        #'negate': False,
		                        'operator': 'contains',
		                        'value': tags}
		return values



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
		kw = qshot.api.Keywords
		condition = {
	        kw.operator: self.operator(),
	        kw.conditions: entries,
		    '_hello': self.objectName()+'/e214'
	    }

		if entries:
			return condition
		else:
			return {}
