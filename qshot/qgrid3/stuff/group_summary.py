from __future__ import print_function, division, absolute_import

import warnings
import qshot
from qshot.qt import QtCore, QtGui, Qt
import qshot.config as CONFIG
import qshot.lib.helpers as h



#@qshot.swallow
def doGroupColSummary(columnNames, ROWDATA):
	result = {}
	#if len(ROWDATA) < 2:
	#	return {}
	sourcedata = ROWDATA[0]
##	if 'percent_frames' in columnNames:
##		import qshot.apps.taskstatus.gui as taskstatus
##		return taskstatus._gridGroupColSummary(columnNames, ROWDATA, columnList=None)

	if 'cpu_hours' in columnNames:#sourcedata['entity_type']=='Render':
		if 'cpu_avg' in ROWDATA:
			result['cpu_avg']   = [x['cpu_avg'] for x in ROWDATA if x['cpu_avg']]
			result['cpu_avg']   = int(sum(result['cpu_avg']) / len(result['cpu_avg']))

		result['peak']   = [x['peak'] for x in ROWDATA if x['peak']]
		if result['peak']:
			result['peak']   = max(result['peak'])
		else:
			result['peak'] = ''

		##result['cpu_use']   = [x['cpu_use'] for x in ROWDATA if x['cpu_use']]
		##if result['cpu_use']:
		##	result['cpu_use']   = max(result['cpu_use'])
		##else:
		##	result['cpu_use'] = ''

		result['work_avg']  = [x['work_avg']  for x in ROWDATA if x['work_avg']]
		if result['work_avg']:
			result['work_avg']  = int(sum(result['work_avg']) / len(result['work_avg']))
		else:
			result['work_avg'] = ''

		for k in ('waiting', 'fucked', 'running', 'complete', 'total'):
			result[k]  = sum([x[k] for x in ROWDATA if x.get(k)])
			if not result[k]:
				result[k] = ''

		result['cpu_hours'] = [x['cpu_hours'] for x in ROWDATA if x['cpu_hours']]
		if result['cpu_hours']:
			result['cpu_hours'] = int(sum(result['cpu_hours']))
		else:
			result['cpu_hours'] = ''

		return result

	if 'projectname' not in sourcedata:
		# TaskStatus is missing expected columns
		return {}

##	if sourcedata['entity_type']=='Take' and sourcedata['projectname']=='knerten4':
##		result = [t['lens']_display.split(' ')[-1] for t in ROWDATA]
##		result = {'lens': ', '.join(sorted(set(result)))}
##		return result
# this is too hard. assets are lazy
##	if sourcedata['entity_type']=='Shot'\
##	   and sourcedata['projectname'].startswith('solan')\
##	   and 'SoSu' in ROWDATA:
##		result = dict((x,0) for x in CONFIG.SOLAN3_PUPPET_COUNT)
##		for k in CONFIG.SOLAN3_PUPPET_COUNT:
##			result[k] = len([k for row in ROWDATA if row[k]])
##			if not result[k]:##				result[k] = ''
# (207+340+101) / 25.0
# 25.92

	if sourcedata['entity_type'] in ('Shot', 'Sequence', 'Version', 'Take', 'Render'):
		fps = sourcedata['project']['fps'] or qshot.constants.FPS_DEFAULT

	if sourcedata['entity_type']=='Shot':
		if sourcedata['projectname']=='knerten5':
			#result['sec_per_day'] = sum([s['sec_per_day'] or 0 for s in ROWDATA])
			anim_days = 0
			sec_per_day = []
			for s in ROWDATA:
				#if s['cut_duration']:
				if s['cut_duration'] and s['sec_per_day']:
					sec_per_day.append(s['sec_per_day'])
					anim_days += (s['cut_duration'] / fps) / s['sec_per_day']
				##else:
				##	anim_days = -1
				##	break
			result['anim_days'] = '%s d' % round(anim_days, 1)
		else:
			sec_per_day = [s['cut_duration'] for s in ROWDATA]

		frames = sum([s['cut_duration'] for s in ROWDATA if s['cut_duration']])
		result['cut_duration'] = '%i fr' % frames
		result['seconds']      = '%i sec' % int(frames / fps)
		result['edit_summary'] = '%i fr - %s' % (frames, h.seconds_to_string(float(frames) / fps))
		if sec_per_day:
			if len(set(sec_per_day))==1:
				result['sec_per_day'] = '%s d' % sec_per_day[0]
			else:
				result['sec_per_day'] = 'Avg: %s d' % round(sum(sec_per_day)/len(sec_per_day), 1)
	elif sourcedata['entity_type']=='Sequence':
		result['shot_count']   = sum([x['shot_count'] for x in ROWDATA])
		result['cut_duration'] = sum([x['cut_duration'] for x in ROWDATA])
		seconds = int(result['cut_duration'] / fps)
		if seconds > 120:
			result['seconds'] = '%i min' % (seconds / 60)
		else:
			result['seconds'] = '%i sec' % seconds



##	elif sourcedata['entity_type']=='Asset':# and sourcedata['projectname'].startswith('solan'):
##		shot_count = 0
##		for row in ROWDATA:
##			if row.shot_count:
##				shot_count += int(row.shot_count.split(' ')[0])
##		if shot_count:
##			result['shot_count'] = str(shot_count)
##
####		if sourcedata['projectname'].startswith('solan3'):
####			seqColumns = [x.code for x in columnList if x.columnGroup=='Sequences']
####			#result = dict((x,0) for x in CONFIG.SOLAN3_PUPPET_COUNT)
####			for k in seqColumns:
####				result[k] = len([k for row in ROWDATA if row[k]])
####				if not result[k]:
####					result[k] = ''
####		if result:
####			result

	elif sourcedata['entity_type']=='Shot'\
	   and sourcedata['project']['technique']=='Stop Motion' \
	   and sourcedata.get('assets') not in (None,'deferred_assets'):
		#assets = dict((x['type'].lower(),[]) for x in sourcedata['assets'])
		assets_by_type = {}
		for row in ROWDATA:
			for x in row['assets']:
				assets_by_type.setdefault(x['type'].lower(),[])
				assets_by_type[x['type'].lower()].append(x['code'])
		if any([x for x in assets_by_types()]):
			result['assets'] = '%i pup, %i prp, %i set' % (len(set(assets_by_type.get('char',[]))),
		                                                   len(set(assets_by_type.get('prop', []))),
		                                                   len(set(assets_by_type.get('set', []))))

	elif 'bid_days' in columnNames:
		keys = ('bid_days', 'days_adjust',
				qshot.constants.TASK_WORKED,
				qshot.constants.TASK_REMAIN)
		for k in keys:
			result[k] = sum([x[k] for x in ROWDATA if x[k]])
			result[k] = round(result[k], 1)

	elif sourcedata['entity_type']=='TaskWork':
		result['hours'] = sum([x['hours'] for x in ROWDATA if x['hours']])
		if result['hours'] > 7.5:
			result['hours'] = int(result['hours'])
	return result