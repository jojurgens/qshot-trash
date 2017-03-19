import qshot
import qshot.qt.qthelpers as qth
import qshot.qt.QtGui as q
import qshot.lib.debug


import sidebar_filters
sidebar_filters.Box_SmShotData__getGuiValues
sidebar_filters.Box_SmVfx__getGuiValues
sidebar_filters.Box_SmVfx__getFiltersSHITBANG
sidebar_filters.Box_SmVfx__getCondition


def Box_SmShotData__getCondition(self, caller='?'):
	guiValues = self.getGuiValues()
	entries = []
	for k in ('sm_prop_anim','sm_puppet','location'):
		if k in guiValues and guiValues[k]['value']:
			entries.append(guiValues[k])
	if entries \
       and caller == 'SideBar.getSidebarFilters':
		# should have and/or toggle here
		entries = _m2m_query_hack(entries, self._project_id)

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

	if guiValues['tagstr']:
		import qshot.config as CONFIG
		if CONFIG.CHECKABLE_TAGCOMBO:
			tags = [x.code for x in guiValues['tagstr']['value']]
			entries.append(['tagstr', 'contains', tags])
		else:
			entries.append(['tagstr', 'contains', guiValues['tagstr']['value']])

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

##	if filters and caller not in ('hasFilters','save_settings>setToolTip'):
##		print 'Box_SmShotData.filters:'
##		import pprint
##		pprint.pprint(filters)
	return filters


from qshot.api.db import execute
def _m2m_query_hack(filters, project_id, previous_result=None):
	# only used by Box_SmShotData__getCondition
	#asset_ids = [x['id'] for x in filters[0][2] if isinstance(x, dict)]
	shots_include = []
	shots_exclude = []
	exlude_ids_bye_bye = []
	filter_count = 0
	filters = _m2m_3_0_argument_compat_fix(filters)

	for flter in filters:
		for entry in flter[2]:
			operator = ['!=','='][flter[1]=='contains']
			if project_id==1001:
				# stupid elias shithack need dbconfig for seq/shot asset linking
				seq_query = ('SELECT Sequence.id, Sequence.code FROM Sequence \n'
			                 '   INNER JOIN x_Sequence_Asset AS x_Sequence_Asset_1 ON Sequence.id = x_Sequence_Asset_1.Sequence_id \n'
			                 '   INNER JOIN Asset ON Asset.id = x_Sequence_Asset_1.Asset_id \n'
			                 'WHERE Sequence.retired = 0 \n'
			                 '   AND Sequence.project_id={project_id}  \n'
			                 '   AND `Asset`.id = {asset_id}  \n'
			                 'GROUP BY Sequence.id ORDER BY Sequence.code')\
			         .format(project_id = project_id,
			                 asset_id = entry['id'])
				seqs = execute(seq_query)
				seqs = [x['id'] for x in seqs]
				shot_query = 'SELECT id FROM Shot WHERE sequence_id IN (%s)' % ','.join(map(str, seqs))
			else:
				shot_query = ('SELECT Shot.id, Shot.code FROM Shot \n'
			                '   INNER JOIN x_Shot_Asset AS x_Shot_Asset_1 ON Shot.id = x_Shot_Asset_1.Shot_id \n'
			                '   INNER JOIN Asset ON Asset.id = x_Shot_Asset_1.Asset_id \n'
			                'WHERE Shot.retired = 0 \n'
			                '   AND Shot.project_id={project_id}  \n'
			                '   AND `Asset`.id = {asset_id}  \n'
			                'GROUP BY Shot.id ORDER BY Shot.code')\
			        .format(project_id = project_id,
			                asset_id = entry['id'])

			result = execute(shot_query)

##			print 'ASS QUERY', round(time.time()-tm, 3)

			if flter[1]=='contains':
				shots_include.extend(result)
				filter_count += 1
			else:
				shots_exclude.extend(result)

	esxclude_ids = set([x['id'] for x in shots_exclude])
	if not shots_include:
		if esxclude_ids:
			return  [['id','is_not', list(esxclude_ids)]]
		return []

	id_count = {}
	for shot in shots_include:
		id = shot['id']
		if id not in esxclude_ids:
			id_count.setdefault(id, 0)
			id_count[id] += 1

	shots_ids_with_max_count = [id for id, count in id_count.items()
                                if count==filter_count]
	shots_ids_with_max_count = [x for x in shots_ids_with_max_count
                                if x not in esxclude_ids]
	return  [['id','is',shots_ids_with_max_count]]



def _m2m_3_0_argument_compat_fix(filters):
	"""
	2.5 and 3.0 use different format for filters - convert to 2.5 format

	2.5 examples:
	[['assets', 'contains',
		[{u'code': u'BearFather', u'id': 5083, u'type': u'Char'},
		 {u'code': u'Bakery ext', u'id': 5102, u'type': u'Set'}]]]

	   [['assets', 'contains',     [{u'code': u'Bakery ext', u'id': 5102, u'type': u'Set'}]],
		['assets', 'not_contains', [{u'code': u'BearFather', u'id': 5083, u'type': u'Char'}]]]
	"""
	compat = [['assets','contains',[]],
              ['assets','not_contains',[]]]
	for entry in filters:
		if entry['operator'] == 'is':
			if isinstance(entry['value'], list):
				compat[0][2].extend(entry['value'])
			else:
				compat[0][2].append(entry['value'])
		else:
			if isinstance(entry['value'], list):
				compat[1][2].extend(entry['value'])
			else:
				compat[1][2].append(entry['value'])
	filters = []
	if compat[0][2]:
		filters.append(compat[0])
	if compat[1][2]:
		filters.append(compat[1])

##	print filters
	return filters



def _Box_FilterRows__getClearableComboFilters(self):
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
	entries = _Box_FilterRows__getClearableComboFilters(self)
	#_DEBUG(unicode(entries))
	entries_cleaned = []
	other_filters = []
	if entries:
		assets_contains = []
		assets_not_contains = []
		for i, entry in enumerate(entries):
			if entry[2]:
				#if entry[0] == 'sm_passes':
				#	other_filters.append([entry])
				if entry[0] == 'sm_puppet_not':
					assets_not_contains.extend(entry[2])
				elif entry[0] == 'location':
					if entry[1] == 'is':
						assets_contains.append(entry[2])
					else:
						assets_not_contains.append(entry[2])
				elif entry[0] in ('sm_puppet', 'sm_prop_anim', 'location'):
					# hugo's happy refactor (no idea what it was)
					if entry[1] in ('is', 'contains'):
						assets_contains.extend(entry[2])
					else:
						assets_not_contains.extend(entry[2])
				else:
					other_filters.append(entry)

		if assets_contains:
			entries_cleaned.append(['assets', 'contains', assets_contains])
		if assets_not_contains:
			entries_cleaned.append(['assets', 'not_contains', sorted(set(assets_not_contains))])
	#print '\n'.join(map(str, entries_cleaned))
	return entries_cleaned, other_filters


def _getTAGS_clearableComboFilters(self, widget):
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
