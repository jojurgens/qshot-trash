import warnings
import qshot
from qshot.qt import QtCore, QtGui, Qt
import qshot.config as CONFIG
import warnings

import qshot
import qshot.config as CONFIG
from qshot.qt import QtCore, QtGui, Qt


#@qshot.swallow
def doGroupColSummary(columnNames, ROWDATA):
	result = {}
	if len(ROWDATA) < 2:
		return {}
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
	if sourcedata['entity_type']=='Shot'\
	   and sourcedata['projectname'].startswith('solan')\
	   and 'SoSu' in ROWDATA:
		result = dict((x,0) for x in CONFIG.SOLAN3_PUPPET_COUNT)
		for k in CONFIG.SOLAN3_PUPPET_COUNT:
			result[k] = len([k for row in ROWDATA if row[k]])
			if not result[k]:
				result[k] = ''

	if sourcedata['entity_type']=='Shot':
		sum_columns = ['anim_days','sched_setup_time','sched_light_time']
		result.update(dict((x,0) for x in sum_columns))
		for k in sum_columns:
			if k in ROWDATA[0]:
				result[k] = round(sum([row[k] for row in ROWDATA if row[k]]),1)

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
		keys = ('bid_days','days_adjust','worked','remaining')
		if qshot._SYLVIAS_HACK:
			keys.append('bid2')
		for k in keys:
			result[k] = sum([x[k] for x in ROWDATA if x[k ]])
			result[k] = round(result[k], 1)
	return result