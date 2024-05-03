"""
Funky new csv exporter. This provides data in the same format as when
exporting CSV from gui, and is compatible with Kenneth's Google Sheets setup

Note that this overlaps signficantlywith the older
...
older what? Never finished that comment,
Anyway, this is completely different in Qshot 3 and 4 - not sure which one is more up to date...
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


ASSET_COLUMNS = ['code', 'date_time', 'status', 'type', 'subtype', 'tagstr',
				 'used_in_shots', 'path', 'url'] # 'shot_info',
# Task steps have wrong order in Goog sheet for Kutoppen3, so need to use that
#rather than correct order. This ought to be done in a better way on other movies
#that use the same Goog sheets
ASSET_STEPS = ['design', 'model', 'look', 'cloth', 'groom', 'shapes', 'assfx', 'rig', 'setdress']

SEQ_COLUMNS = ['code', 'id', 'status', 'title', 'current_step', 'production_order',
			   'sequence_type', 'tagstr', 'cut_duration', 'seconds', 'shot_count',
			   '_note_count', 'location', 'time_of_day', 'char_names', 'description']
SEQ_STEPS = ['editorial', 'animatic', 'layout', 'block', 'anim', 'anim2d', 'cache_anim', 'assetsim', 'vfx', 'light', 'preview', 'render', 'comp']

TASK_COLUMNS = ('id', 'step', 'usernames', 'status', 'bid_days',
				c.TASK_WORKED, 'days_adjust', c.TASK_REMAIN) # same as qgrid/stuff/copy_data.py



##
##class MegaDumper(object):
##	def __init__(self, entity_type, projectname):
##		self.entity_type = entit
##		self.entities = api.find(entity_type, projectname=projectname)
##	isinstance(assets, api.AssetList)
##	assets.tasks
##	assets[0]._get_shotinfo(True)
##	assets._get_shotinfo(inject=True)
##	assets.tasks._get_work()

def export_assets(projectname='kutoppen3', write=True):
	assets = api.find('Asset', projectname=projectname)
	isinstance(assets, api.AssetList)
	assets.tasks
	assets[0]._get_shotinfo(True)
	assets._get_shotinfo(inject=True)
	assets.tasks._get_work()

	rows = []
	for ass in assets:
		row = {}
		for k in ASSET_COLUMNS:
			#if k=='shot_info':
			#	row['shot_info'] = ass.shotinfo['shot_info'].replace('\n', ' ')
			if k=='used_in_shots':
				row['used_in_shots'] = ass.shotinfo['shot_count']
			elif k=='frames_used':
				row['frames_used'] = ass.shotinfo['screen_time']
			elif k=='date_time':
				row['date_time'] = NOW
			elif k=='tagstr':
				taglist = sorted(ass.tagstr.split('#'), key=lambda x: x.lower())
				row['tagstr'] = ', '.join(sorted(ass.tagstr.split('#')))
			else:
				row[k] = ass[k]

		add_task_columns(ASSET_STEPS, ass, row)
		rows.append(row)

	headers = ASSET_COLUMNS[:]
	for st in ASSET_STEPS:
		headers.extend(['%s/%s' % (st, k) for k in TASK_COLUMNS])

	text = ['\t'.join(headers)]
	for row in rows:
		row_values = []
		for k in headers:
			value = row[k]
			if value is None:
				value = ''
			row_values.append(str(value))
		text.append('\t'.join(row_values))

	if write:
		from qshot import Path
		outfile = Path(r'C:\qvisten_pipeline\qshot_dump\csv_export\%s-assets.csv' % projectname).append_date(NOW)
		outfile.write('\n'.join(text))
	return '\n'.join(text)

def add_task_columns(steps, ass, row):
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

			for k in TASK_COLUMNS:
				value = taskdata[k]
				if isinstance(value, float):
					if str(value).endswith('.0'):
						value = str(value).split('.')[0]
					else:
						value = round(value, 11)
				task_key = '%s/%s' % (st, k)
				row[task_key] = value
		else:
			placeholder = {'%s/%s' % (st, k): '' for k in TASK_COLUMNS}
			row.update(placeholder)

if __name__=='__main__':
	export_assets('kutoppen3')