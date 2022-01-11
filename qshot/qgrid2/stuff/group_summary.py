from __future__ import print_function, division, absolute_import

import warnings
import qshot
from qshot.qt import QtCore, QtGui, Qt
import qshot.config as CONFIG
import qshot.lib.helpers as h

# FixMe: Move elsewhere. Maybe as part o CoolumnConfig - though this probably
# ought to be a row level thing
#@qshot.catch_errors
def doGroupColSummary(columnNames, ROWDATA):
	if not ROWDATA or 'entity_type' not in ROWDATA[0]:
		return {}
	result = {}
	sourcedata = ROWDATA[0]


	if sourcedata['entity_type'] in ('Shot', 'Sequence', 'Version', 'Take', 'Render'):
		fps = sourcedata['project']['fps'] or qshot.constants.FPS_DEFAULT

	if sourcedata['entity_type']=='Shot':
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
		"""
		assets_by_type = {}
		for row in ROWDATA:
			for x in row['assets']:
				assets_by_type.setdefault(x['type'].lower(),[])
				assets_by_type[x['type'].lower()].append(x['code'])
		if any([x for x in assets_by_types()]):
			result['assets'] = '%i pup, %i prp, %i set' % (len(set(assets_by_type.get('char',[]))),
		                                                   len(set(assets_by_type.get('prop', []))),
		                                                   len(set(assets_by_type.get('set', []))))
		"""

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

	elif sourcedata['entity_type']==qshot.constants.QCLOCK_DATA:
		for day in ['mon', 'tue', 'wed', 'thu',
					'fri', 'sat', 'sun']:
			result[day] = sum([row['days'][day].get('hours') or 0
							   for row in ROWDATA])

	elif sourcedata['entity_type']=='Skattefunn':
		result['skattehours'] = sum([x['skattehours'] for x in ROWDATA if x['skattehours']])
		result['hours']       = sum([x['hours'] for x in ROWDATA if x['hours']])

	elif sourcedata['entity_type']=='Version':
		result['length'] = result['_html_summary_frames'] = \
			'%i fr' % sum([x['length'] for x in ROWDATA if x['length']])

	return result