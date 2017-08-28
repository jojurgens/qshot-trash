import qshot
import qshot.qt.qthelpers as qth
import qshot.qt.QtGui as q
import qshot.lib.debug
import qshot.api.query_custom as query_custom
import qshot.qt.widgets.checkBoxCombo2015 as checkBoxCombo2015
import qshot.loggers as _loggers
LOG = _loggers.register_logger(_loggers.get_logname(__file__))


import sidebar_filters
sidebar_filters.Box_SmShotData__getGuiValues
sidebar_filters.Box_SmVfx__getGuiValues
sidebar_filters.Box_SmVfx__getFiltersSHITBANG
sidebar_filters.Box_SmVfx__getCondition

# 2.6.9 merge
MERGE = 0

def Box_SmShotData__getCondition(self, caller):
	LOG.debug('')
	entries = []
	asset_entries, other_filters = Box_SmShotData__getClearableComboFilters(self)
	if asset_entries \
	   and caller not in ('has_filters','save_settings>setToolTip'):
		# should have and/or toggle here
		entries = query_custom.filter_shots_by_assets(filters=asset_entries,
		                                              project_id=self._project_id,
		                                              previous_result=None,
		                                              caller=caller)
	if other_filters:
		entries.extend(other_filters)

	# filter refactor $2017-07-11-multiChoiceCombo
	if hasattr(self, 'textSearch'):
		searchText = self.textSearch.text()
		if searchText:
			name = qth.getValue(self.textSearchColumns)
			code = [c for n,c in self.dconfig.TEXTSEARCH_COLUMNS if n==name][0]

			if searchText=='/':
				entries.append([code, 'is_null', None])
			else:
				entries.append([code, 'contains', searchText])

	# filter refactor $2017-07-11-multiChoiceCombo
	if hasattr(self, 'TAGS_2016'):
		TAGS_2016 = _getTAGS_clearableComboFilters(self, self.TAGS_2016)
		if TAGS_2016:
			entries.append(TAGS_2016)

	if hasattr(self, 'TAGS_2016_vfx'):
		# Alvaro's vfx tag filters
		TAGS_2016_vfx = _getTAGS_clearableComboFilters(self, self.TAGS_2016_vfx)
		if TAGS_2016_vfx:
			entries.append(TAGS_2016_vfx)

	if entries:
		filters = {
			'operator': 'all',
			'hello': 'Box_SmShotData.filters',
			'conditions': entries
		}
	else:
		filters = {}

	##if filters and caller not in ('hasFilters','save_settings>setToolTip'):
	##	print 'Box_SmShotData.filters:'
	##	import pprint
	##	pprint.pprint(filters)
	replace_bobby(filters)
	return filters



def _Box_FilterRows__getClearableComboFilters(self):
	LOG.debug('')
	from qshot.qt.qthelpers import getValue

	values = {}
	for k in [x[0] for x in self.entries()]:
		widget = getattr(self, 'f_'+k)
		operator = 'is'
		if hasattr(widget, 'operator'):
			operator = widget.operator
		else:
			operator = 'is'
		value = widget.getValue()
##			# hugo 2.5.3
##			if isinstance(value, list) \
##			   and all([isinstance(v, filterwidgets.Bobby) for v in value]):
##				value = [v.code for v in value]
		if value=='yes':
			value = True
		elif value == 'no':
			value = False
		values[k] = [operator, value]

	entries = []
	url = []

	for k, (operator, value) in values.items():
		if value not in ('',None):
			entries.append([k, operator, value])
	return entries



def Box_SmShotData__getClearableComboFilters(self):
	LOG.debug('')
	entries = _Box_FilterRows__getClearableComboFilters(self)
	#_DEBUG(unicode(entries))
	entries_cleaned	= []
	entries_cleaned2 = []
	other_filters = []

	if entries:
		# Bad place to fix this, but gotta do it somwhere: Replace Bobby instances
		# with just its value, UNLESS it's asset search (t
		for i, entry in enumerate(entries):
			if isinstance(entry[2], checkBoxCombo2015.Bobby):
				entry[2] = entry[2].value
			elif (entry[2]
				  and isinstance(entry[2], list)
				  and isinstance(entry[2][0], checkBoxCombo2015.Bobby)):

				# asset search hack $9383df
				if entry[0] not in ('sm_prop_anim','sm_puppet','sm_puppet_not','location'):
					entry[2] = map(lambda x: x.value, entry[2])

			#if entry[0] == 'location':
			#	entries

		assets_contains = []
		assets_not_contains = []
		for i, entry in enumerate(entries):
			if entry[2]:
				##if entry[0] in ('sm_passes','time_of_day', 'sm_puppet_count'):
				##	entry[2] = [x.code for x in entry[2]]
				##
				if entry[0] == 'sm_puppet_not':
					assets_not_contains.extend(entry[2])
					entries_cleaned2.append(['assets', 'not_contains', entry[2]])
				##elif entry[0] == 'location':
				##	if entry[1] == 'is':
				##		assets_contains.append(entry[2])
				##	else:
				##		assets_not_contains.append(entry[2])
				elif entry[0] in ('sm_puppet', 'sm_prop_anim', 'location'):
					# Fixed Hugo's request (no idea what it was, 2017-07-11)
					if entry[1] in ('is', 'contains'):
						assets_contains.extend(entry[2])
						entries_cleaned2.append(['assets', 'contains', entry[2]])
					else:
						assets_not_contains.extend(entry[2])
						entries_cleaned2.append(['assets', 'not_contains', entry[2]])
				else:
					other_filters.append(entry)

		if assets_contains:
			entries_cleaned.append(['assets', 'contains', assets_contains])
		if assets_not_contains:
			entries_cleaned.append(['assets', 'not_contains', sorted(set(assets_not_contains))])
	#print '\n'.join(map(str, entries_cleaned))
	return entries_cleaned2, other_filters

def replace_bobby(filters):
	if not filters:
		return
	for cond in filters['conditions']:
		if isinstance(cond, dict):
			replace_bobby(cond)
		elif isinstance(cond[2], checkBoxCombo2015.Bobby):
			cond[2] = cond[2].value
		elif (cond[2]
              and isinstance(cond[2], list)
              and isinstance(cond[2][0], checkBoxCombo2015.Bobby)):
			cond[2] = map(lambda x: x.value, cond[2])

def _getTAGS_clearableComboFilters(self, widget):
	LOG.debug('')
	from qshot.qt.qthelpers import getValue

	values = {}
	k = 'tagstr'
	if 1:#for k in [x[0] for x in self.entries()]:
		#widget = getattr(self, 'f_'+k)
		operator = 'is'
		if hasattr(widget, 'operator'):
			operator = widget.operator
		else:
			operator = 'is'
		value = widget.getValue()
		if not value:
			return []
		value = [x.code for x in value]
		### hugo 2.5.3
		##if isinstance(value, list) \
		##   and all([isinstance(v, filterwidgets.Bobby) for v in value]):
		##	value = [v.code for v in value]
		if value=='yes':
			value = True
		elif value == 'no':
			value = False
		values[k] = [operator, value]

	entries = []
	url = []

	for k, (operator, value) in values.items():
		if value not in ('',None):
			entries.append([k, operator, value])
	return entries[0] # bug hack boom
