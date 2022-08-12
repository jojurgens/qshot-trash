"""
Funky new csv exporter. This provides data in the same format as when
exporting CSV from gui, and is compatible with Kenneth's Google Sheets setup
"""

if __name__=='__main__':
	import os, sys, imp; x = os.path.dirname(__file__)
	while os.path.basename(x) != 'qshot':
		x = os.path.dirname(x)
	imp.load_module('startup', *imp.find_module('startup', [x])).startup()
	del(x,imp)

import datetime as dt
import qshot
from qshot import api
from qshot import constants as c
from qshot.sql.model import Asset, Sequence, Shot
from qshot.gui.readers import summaries

NOW = dt.datetime.now().strftime('%Y-%m-%d %H.%M.%S')

API_TEST = True

def add_shotinfo(assets):
	shotinfo = summaries.assets_shots([ass.id for ass in assets])
	for ass in assets:
		# Should we make this part of Entity? Or reader? Or what?
		ass.shot_info = {}
		for k in shotinfo:
			if  ass.id in shotinfo[k]:
				ass.shot_info[k] = shotinfo[k][ass.id]

if API_TEST:
	assets = api.find('Asset', projectname='kutoppen3')
	isinstance(assets, api.AssetList)
	assets.tasks
	assets[0]._get_shotinfo(True)
	assets._get_shotinfo(inject=True)
	assets.tasks._get_work()
else:
	assets = Asset.find(Asset.projectname=='kutoppen3',
                        joindload=['tasks'])
	shotinfo = summaries.assets_shots([ass.id for ass in assets])
	for ass in assets:
		# Should we make this part of Entity? Or reader? Or what?
		ass.shot_info = {}
		for k in shotinfo:
			if  ass.id in shotinfo[k]:
				ass.shot_info[k] = shotinfo[k][ass.id]


##for assets in (as
##for ass in assets_api:
##	# Should we make this part of Entity? Or reader? Or what?
##	ass.shot_info = {}
##	for k in shotinfo2:
##		if  ass.id in shotinfo2[k]:
##			ass.shot_info[k] = shotinfo2[k][ass.id]
##


task_columns = ('id', 'step', 'usernames', 'status', 'bid_days',
                c.TASK_WORKED, 'days_adjust', c.TASK_REMAIN) # same as qgrid/stuff/copy_data.py

asset_columns = ['code', 'id', 'status', 'type', 'subtype', 'tagstr', 'shot_info', 'path', 'url'] # 'shot_info',

# Task steps have wrong order in Goog sheet, so need to use that rather than correct order
steps = ['design', 'model', 'look', 'cloth', 'groom', 'shapes', 'assfx', 'rig', 'setdress']
#task_steps = []
#for ent in assets:
#	task_steps.extend([t.step for t in ent.tasks])
#from qshot.config.tasks import sort_steps
#steps = sort_steps(list(set(task_steps)))

rows = []
for ass in assets:
	row = {}
	for k in asset_columns:
		if k=='shot_info':
			row['shot_info'] = ass.shotinfo['shot_info'].replace('\n', ' ')
		elif k=='path':
			row['path'] = ass.shotinfo['shot_count']
		elif k=='url':
			row['url'] = ass.shotinfo['screen_time']
		elif k=='id':
			row['id'] = NOW
		elif k=='tagstr':
			taglist = sorted(ass.tagstr.split('#'), key=lambda x: x.lower())
			row['tagstr'] = ', '.join(sorted(ass.tagstr.split('#')))
		else:
			row[k] = ass[k]

	for st in steps:
		tasks = [t for t in ass.tasks if t['step']==st]
		if tasks:
			if len(tasks)>1:
				raise ArithmeticError('multitask')

			if qshot.__version__.startswith('4'):
				taskdata = tasks[0].DATA.copy() # multitask
			else:
				taskdata = tasks[0].__dict__.copy()

			if taskdata['status'] in ('apr', 'fin', 'wish'):
				# Tiny hack for Kenneth - set remaining to 0 when task is done
				taskdata[c.TASK_REMAIN] = 0

			for k in task_columns:
				value = taskdata[k]
				if isinstance(value, float):
					if str(value).endswith('.0'):
						value = str(value).split('.')[0]
					else:
						value = round(value, 11)
				task_key = '%s/%s' % (st, k)
				row[task_key] = value
		else:
			placeholder = {'%s/%s' % (st, k): '' for k in task_columns}
			row.update(placeholder)
	rows.append(row)

headers = asset_columns[:]
for st in steps:
	headers.extend(['%s/%s' % (st, k) for k in task_columns])

text = ['\t'.join(headers)]
for row in rows:
	row_values = []
	for k in headers:
		value = row[k]
		if value is None:
			value = ''
		row_values.append(str(value))
	text.append('\t'.join(row_values))

with open(r'C:\qvisten_pipeline\QSHOT_DEPLOY-DEV\qshot-4-source\qshot\projects\kutoppen3\kennethdump.csv', 'w') as f:
	f.write('\n'.join(text))