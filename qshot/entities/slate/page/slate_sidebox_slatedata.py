from __future__ import print_function

from  qshot import api
import qshot.entities.shot.page.shot_sidebox_shotdata as shotbox
import qshot.loggers2 as _loggers
LOG = _loggers.getLogger(_loggers.getLogName(__file__))


class Box_SlateData(shotbox.Box_ShotData):
	_info, _debug, _debug2, _debug3 = _loggers._make_sidebar_loggers('sidebar.Box_SlateData')

	def _getFilterRowConfigs(self):
		"""Config for what combos to show in box"""
		prj = self.config_page['project']

		op_is = ['is','is_not']
		op_contains = ['contains','not_contains']
		filterRowConfigs = []
		##assets = api.cache.AssetCache2.get(prj['id'])
		assets = api.execute_query(("SELECT id, code, type from Asset"
								   " WHERE projectname='kardemommeby'"
								   " AND type='set' AND code NOT LIKE 'cg_%'"
								   " AND code NOT LIKE 'tte_%'"
								   " ORDER BY code"))
		for ass in assets:
			ass['name'] = ass['code']

		filterRowConfigs.append({
			'code': 'assetnames',
			'label': 'Sets',
			'operator': op_contains,
			'values': assets})


		prj_id = self.config_page['project']['id']
		filterRowConfigs.append({'code': 'time_of_day','label': 'T. of Day',       'operator': op_is,
								 'values': api.GigaCache.get_columnvalues('Slate', 'time_of_day', prj_id)})
		filterRowConfigs.append({'code': 'moco',      'label': 'MoCo',       'operator': op_is, 'values': ['Yes', 'No']})
		filterRowConfigs.append({'code': 'unit',      'label': 'Unit',       'operator': op_is, 'values': map(str, range(1,5))})
		filterRowConfigs.append({'code': 'shotcount', 'label': 'Shot Count', 'operator': op_is, 'values': map(str, range(1,25))})
		filterRowConfigs.append({'code': 'takecount', 'label': 'Take Count', 'operator': op_is, 'values': map(str, range(1,25))})
		filterRowConfigs.append({'code': 'rotate',    'label': 'Rotate', 'operator': op_is, 'values': ['0', '180']})
		##filterRowConfigs.append({'code': 'lens',      'label': 'Focal Lngth','operator': op_contains,
		##						 'values': map(str, [14, 18, 20, 24, 28, 35, 45, 50, 55, 60, 85, 105, 135])})

		self._applyRowDefaults(filterRowConfigs)
		return filterRowConfigs

	def getCondition(self, caller='?'):
		LOG.nag('')
##		entries = []
##
##		# Get filters for assets
##		asset_entries, other_filters = self._getClearableComboFilters(caller)
##		if other_filters:
##			entries.extend(other_filters)

##		# Some clunky old code this is, only getGuiValues() gives us the tags
		guiValues = self.getGuiValues()

##		condition = {
##			'conditions': [],
##			'operator': 'all',
##			'hello': 'Box_SlateData.getCondition'
##			}
		conditions = []

		for rowName in sorted(guiValues):
			entry = guiValues[rowName]
			if entry['value']:
				colname, operator, value = entry['code'], entry['operator'], entry['value']
				if len(entry['value'])==1:
					values = self._fixYesNoTrueFalse(rowName, entry['value'][0]['code'])
					conditions.append([colname, operator, values])
				else:
					values = [self._fixYesNoTrueFalse(rowName, x['code'])
													  for x in entry['value']]
					conditions.append({
						'operator': 'all',
						'conditions': [[colname, operator, value] for value in values]})

##		tags = guiValues.get('tagstr', {'values': None})
##		if tags['value']:
##			entries.apppend(['tagstr', tags['operator'], tags['values']])


##		if asset_entries and caller=='hasFilters':
##			# Just return som dummy data to assert that filters are active
##			return {'foo': 'barf'}
##		if asset_entries and caller!='save_settings>setToolTip':
##			assnams = [x['code'] for x in asset_entries[0][2]]
##			if len(assnams)==1:
##				entries.append(['assetnames', 'contains', assnams])
##			else:
##				entries.append({
##					'operator': 'all',
##					'hello': 'ksjwdjwsiw-2u',
##					'conditions': [['assetnames', 'contains', assn] for assn in assnams]
##					})

		if conditions:
			####for entry in conditions:
			####	if isinstance(e[2], list):
			####		for i,
			####	for x in e[2]:
			####		if x['code']=='Yes':
			####			x['code'] = True
			####		if x['code']=='No':
			####			x['code'] = False
			condition_group = {
				'operator': 'all',
				'-hello': 'wpopsk2owqp',
				'conditions': conditions
			}
			#import pprint
			#pprint.pprint(condition_group)
		else:
			condition_group = {}
		return condition_group

##		if filters and caller not in ('hasFilters','save_settings>setToolTip'):
##			print('Box_SmShotData.filters:')
##			import pprint
##			pprint.pprint(filters)
##		return filters

	def _fixYesNoTrueFalse(self, rowName, value):
		if isinstance(value, list):
			return map(_fixYesNoTrueFalse, value)
		elif rowName != 'tagstr':
			if value.lower() in ('yes', 'true'):
				return True
			if value.lower() in ('no', 'false'):
				return False
		return value