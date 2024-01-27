from __future__ import print_function, division, absolute_import

import warnings
import qshot
from qshot.qt import QtCore, QtGui, Qt
import qshot.config as CONFIG
import qshot.lib.helpers as h

# FixMe: Move elsewhere. Maybe as part of ColumnConfig - though this probably
# ought to be a row level thing
def doGroupColSummary(columnNames, ROWDATA):
	if not ROWDATA or 'entity_type' not in ROWDATA[0]:
		return {}
	result = {}
	sourcedata = ROWDATA[0]
	entity_type = sourcedata['entity_type']

	if entity_type in ('Shot', 'Sequence', 'Version', 'Take', 'Render'):
		fps = sourcedata['project']['fps'] or qshot.constants.FPS_DEFAULT

	days = list(map(str, range(1, 32)))
	if ROWDATA and all([x in ROWDATA[0] for x in days]):
		entity_type = 'TaskWorkPivot'

	if entity_type=='Shot':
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

		# Maybe show count o unique assets in asset columns on Shot page

		#assets_by_type = {}
		#for row in ROWDATA:
		#	for x in row['assets']:
		#		assets_by_type.setdefault(x['type'].lower(),[])
		#		assets_by_type[x['type'].lower()].append(x['code'])
		#if any([x for x in assets_by_type()]):
		#	result['assets'] = (
		#		'%i char, %i prp, %i set'
		#		% (len(set(assets_by_type.get('char',[]))),
		#		   len(set(assets_by_type.get('prop', []))),
		#		   len(set(assets_by_type.get('set', []))) ))


	elif 'bid_days' in columnNames:
		keys = ('bid_days', 'days_adjust',
				qshot.constants.TASK_WORKED,
				qshot.constants.TASK_REMAIN)
		for k in keys:
			if k=='worked_total_days' and qshot.__version__.startswith('4'):
				try:
					result[k] = sum([x[k] for x in ROWDATA if x[k]])
					result[k] = round(result[k], 1)
				except:
					print('worked_total_days error')
					result[k] = -1
			else:
				if k == 'remain_total_days' and (
					qshot.__version__.startswith('4') or qshot.api.config.USE_API2
				):
					# fails in 4x on qshot.constants.TASK_REMAIN ('remain_total_days')
					try:
						result[k] = sum([x[k] for x in ROWDATA if x[k]])
						result[k] = round(result[k], 1)
					except:
						print('remain_total_days error')
						result[k] = -1
				else:
					#qshot.RAISE_HELL('leftover from 1qs 4')
					#result[k] = sum([x[k] for x in ROWDATA if x[k]])
					#result[k] = round(result[k], 1)
					result[k] = 666

	elif entity_type=='TaskWork':
		hours = sum([x['hours'] for x in ROWDATA if x['hours']])
		result['hours'] = '{:.1f}'.format(hours / 7.5).replace('.0 d', 'd')

	elif entity_type=='TaskWorkPivot':
		if len(ROWDATA)>1:
			for i in days:
				hours = [x[i] for x in ROWDATA if x[i]]
				num = sum(hours)
				#if num > 100:
				#	num = int(num)
				if num > 30:
					result[i] = '{:.1f}d'.format(num / 7.5).replace('.0', '')
				elif num:
					result[i] = str(num).replace('.0', '')
				else:
					result[i] = ''

##				if num > 100:
##					num = int(num)
##				else:
##					num = round(num, 1)
##					#if num == 0:
##					#	num = ''
##					if str(num).endswith('.0'):
##						num = int(num)
##				result[i] = num

	elif entity_type==qshot.constants.QCLOCK_DATA:
		for day in ['mon', 'tue', 'wed', 'thu', 'fri', 'sat', 'sun']:
			key = 'qr_days' if 'qr_days' in ROWDATA[0] else 'days'
			result[day] = sum([
				x[key][day].get('tw_hours') or 0 for x in ROWDATA
			])


	elif entity_type=='Skattefunn':
		result['skattehours'] = sum([x['skattehours'] for x in ROWDATA if x['skattehours']])
		result['hours']       = sum([x['hours'] for x in ROWDATA if x['hours']])

	elif entity_type=='Version':
		result['length'] = result['_html_summary_frames'] = \
			'%i fr' % sum([x['length'] for x in ROWDATA if x['length']])

	return result