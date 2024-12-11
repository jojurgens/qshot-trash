"""
Most filter getting methods are gathered up in this file, to make debugging easier
"""
from __future__ import print_function
import qshot
from qshot import constants as c
import qshot.qt.qthelpers as qth
import qshot.qt.QtGui as q

if 1:
	def getSidebarFilters(self, caller, extraFilters=None): # Main filter method!
		"""The main entry point for collecting sidebar filters.

		* If custom search checkbox is enabled, it parses custom search input into filter conditions

		* Optional text search across columns via `SEARCH_FIELD_UGLY_HACK`. If
		enabled, text search clauses are added to the filter dict.

		* Collects conditions from active filter boxes by calling `getCondition`
		on each one.

		Returns a conditions dict
		"""
		msg = ('%s-SideBar.getSidebarFilters() - called from %s' \
		       % (self.config_page['page_type'], caller))
		self._log.debug(msg)
		extraFilters = extraFilters or []

		if self.gui.customSearch.checkBox.isChecked():
			# FIXME issues/76 2019-02-28: custom_search_filter stuff is done by
			# both SideBar.get_standard_filters() and sidebar_filters.getSidebarFilters().
			# Should only happen in one place
			self._log.debug('custom_search_filter')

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
			# hackballs, version date subquery
			try:
				if conditions['conditions'][0].get('custom_query'):
					seq_ids = [x['id'] for x in self.boxes['seqlist'].content.selectedEntities()]
					conditions['conditions'][0]['custom_query']['arguments']['sequence_ids'] = seq_ids
			except:
				pass
			if conditions:
				if code == c.sb_tasks:
					filters['qq_linked'] = {'Task': conditions}
				else:
					filters['conditions']['conditions'].append(conditions)

		if filters == {'conditions': {'conditions': []}}:
			return {}
		#_pprintTooltip(self.sideBarWidget, filters, 'k920')

		if (filters['conditions']['conditions']
		    or any([x in filters for x in ('qq_linked','text_search')])):
			return filters
		return {}


	def ComboFilterBox__getCondition(self, caller='?',
	                                 ignore=None, returnEmpty=False):
		"""
		Constructs filter conditions for combo filter boxes
		"""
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

def _pprintTooltip(widget, data, hello):
	"""Debug helper: Add a prettyprinted tooltip to Qt widget. """
	if not qshot.DEBUGMODE:
		return
	import pprint
	try:
		widget.setToolTip('<pre>%s\n%s</pre>' % (pprint.pformat(data), hello))
	except Exception as err:
		widget.setToolTip('_set_pprintTooltip error: %s>' % repr(err))
