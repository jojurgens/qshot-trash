from __future__ import print_function

from  qshot import api
import qshot.entities.shot.page.shot_sidebox_shotdata as shotbox
from qshot import loggers
from qshot.qsix import map2
from qshot.qsix import range2
LOG = loggers.getLogger(__name__)


class Box_SlateData(shotbox.Box_ShotData):
	_log = loggers.getLogger('qshot.gui.SIDEBAR.Box_SlateData')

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
		filterRowConfigs.append({'code': 'unit',      'label': 'Unit',       'operator': op_is, 'values': map2(str, range2(1,5))})
		filterRowConfigs.append({'code': 'shotcount', 'label': 'Shot Count', 'operator': op_is, 'values': map2(str, range2(0,25))})
		filterRowConfigs.append({'code': 'takecount', 'label': 'Take Count', 'operator': op_is, 'values': map2(str, range2(0,25))})
		filterRowConfigs.append({'code': 'rotate',    'label': 'Rotate', 'operator': op_is, 'values': ['0', '180']})
		filterRowConfigs.append({'code': 'machine',   'label': 'Machine', 'operator': op_is, 'values': ['Kr-sm01', 'Kr-sm02', 'Kr-sm03', 'Kr-sm04']})
		##filterRowConfigs.append({'code': 'lens',      'label': 'Focal Lngth','operator': op_contains,
		##						 'values': map(str, [14, 18, 20, 24, 28, 35, 45, 50, 55, 60, 85, 105, 135])})

		self._applyRowDefaults(filterRowConfigs)
		return filterRowConfigs

	def getCondition(self, caller='?'):
		LOG.nag('')
		guiValues = self.getGuiValues()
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

		if conditions:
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

	def _fixYesNoTrueFalse(self, rowName, value):
		if isinstance(value, list):
			return map2(_fixYesNoTrueFalse, value)
		elif rowName != 'tagstr':
			if value.lower() in ('yes', 'true'):
				return True
			if value.lower() in ('no', 'false'):
				return False
		return value