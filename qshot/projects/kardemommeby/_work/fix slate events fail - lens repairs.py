# -*- coding: utf-8 -*-
from __future__ import print_function
if __name__=='__main__':
	# Add this version of Qshot to top of sys.path when running this file directly
	import os, sys, imp; x = os.path.dirname(__file__)
	while os.path.basename(x) != 'qshot':
		x = os.path.dirname(x)
	imp.load_module('startup', *imp.find_module('startup', [x])).startup()
	del(x,imp)

from qshot import api
from qshot.sql.model import TABLES, Activity
from qshot.sql.events import EventLog
from qshot.sql.helpers import print_query, _sq_exe

from qshot import LoggedInUser
LoggedInUser.set_user('qshot')

DRY_RUN = False

slatecols = (
	#'lens',
	#'lighting_camera',
	#'camera_assistant',
	#'rotate',
	#'camera',
	#'focus_dist',
	#'aperture',
)
slatecols = [ 'camera' ]

def PRINT(x):
	try:
		print(x)
	except:
		pass

def compare(fails, slate, event, col, bad='new_value', good='old_value'):
	wrong = event[bad]
	right = event[good]
	if (wrong in (None, '') and right not in (None, '')):
		slate_id = event['entity_id']
		fails.setdefault(slate_id, [])# {'slate': slate, 'fails': []})
		event['slate'] = (slate['code'], slate['id'])
		event['column'] = col
		fails[slate_id].append(event)
		event['set_value'] = right
		PRINT(u"{slate[code]} - {col}: {bad}='{wrong}' >> {good}='{right}'".format(**locals()))
		return True

OLD_COMPARE = False

def round1():
	PRINT('round1')
	slates = _sq_exe("SELECT * FROM Slate"
					 " WHERE takecount > 0"
					 " AND camera=''"
	                 " AND retired=0")
	# 					 " AND id=6027"

	fails = {}
	fails2 = {}


	for slate in slates:
		#query = "SELECT entity_name, attri FROM EventLog WHERE entity_type='Slate' AND attribute_name='%s'"
		#slates = _sq_exe(query)
		#for sl in slate:
		#PRINT(u'{code} ({name}) ({status})'.format(**slate))
		for col in slatecols:
			if not slate[col]:
				query = ("SELECT entity_id, old_value, new_value, user, created_at FROM EventLog"
						 " WHERE entity_type='Slate'"
						 " AND User != 'qshot'"
						 " AND attribute_name='%s'"
						 " AND entity_id=%i") % (col, slate['id'])
				events = _sq_exe(query, scoped_session=True)

				if col in ('focus_dist', 'aperture'):
					values = [x['new_value'] for x in events if x['new_value'] and x['new_value'] not in (None, '0', '')]
				else:
					values = [x['new_value'] for x in events if x['new_value']]
				if len(sorted(set(values)))>1:
					print('Multiple values on %s - %s' % (slate['code'], values))
					continue

				if events:
					if OLD_COMPARE:
						if (events[-1]['new_value'] in (None, '')
							and events[-1]['old_value'] not in (None, '')):
							slate_id = events[-1]['entity_id']
							fails.setdefault(slate_id, [])# {'slate': slate, 'fails': []})
							events[-1]['column'] = col
							fails[slate_id].append(events[-1])
							PRINT(u"\n%s - '%s' >> '%s'" % (slate['code'], col, events[-1]['old_value']))
							wrong = events[-1]['new_value']
							right = events[-1]['old_value']
							PRINT(u"{slate[code]} - {col}: new_value='{wrong}' >> old_value='{right}'".format(**locals()))
							compare({}, slate, events[-1], col, 'new_value',  'old_value')
					else:
						if events[-1]['new_value'] in (None, ''):
							compare(fails, slate, events[-1], col, bad='new_value',  good='old_value')
						elif events[-1]['old_value'] in (None, ''):
							compare(fails, slate, events[-1], col, bad='old_value',  good='new_value')

	PRINT('Checked %i slates' % len(slates))

	for slate_id, fuck in fails.items():
		slate = api.resolve('Slate', slate_id, precommit=False)
		PRINT(slate)
		PRINT(u'\n{code} - {shoot_start} - {shoot_end}'.format(**slate.DATA))
		for event in fuck:
			if event['set_value'] in ('Knut', 'Baard'):
				continue
			if OLD_COMPARE and not event['old_value']:
				raise Exception('what the fuck you doin')
			PRINT(u"    {column}: '{set_value}' ({user}/{created_at})".format(**event))
			if not DRY_RUN:
				slate[event['column']] = event['set_value']
		activity_data = {
			'name': 'Restore missing Slate data v2',
			'code': 'restore_slatedata2',
			'group': 'restore_slatedata2',
			'project_id': slate['project_id'],
			'projectname': 'kardemommeby',
			'entity_type': 'Slate',
			'entity_code': slate['code'],
			'entity_id': slate['id'],
			'text': ('Restored data on slate %s for column%s %s'
					 % (slate['code'],
						'' if len(fuck)==1 else 's',
						', '.join([x['column'] for x in fuck]))),
			'data': fuck
			}

		PRINT(activity_data['text'])
		if not DRY_RUN:
			ac = Activity(**activity_data)
			ac.add_to_session()

	if not DRY_RUN:
		Activity.commit()

if __name__=='__main__':
	round1()

# First round of safe repairs:
def result1():
	"""
	fails
	{5892L: [{'column': 'lens',
			  u'created_at': datetime.datetime(2021, 5, 18, 13, 38, 38),
			  u'entity_id': 5892L,
			  u'new_value': u'',
			  u'old_value': u'14 CM',
			  u'user': u'Unit'}],
	 5931L: [{'column': 'lens',
			  u'created_at': datetime.datetime(2021, 5, 4, 17, 7, 18),
			  u'entity_id': 5931L,
			  u'new_value': u'',
			  u'old_value': u'28 TM',
			  u'user': u'Unit'}],
	 5935L: [{'column': 'lens',
			  u'created_at': datetime.datetime(2021, 4, 20, 12, 6, 45),
			  u'entity_id': 5935L,
			  u'new_value': u'',
			  u'old_value': u'28 TM',
			  u'user': u'Niels'}],
	 5936L: [{'column': 'lens',
			  u'created_at': datetime.datetime(2021, 4, 20, 14, 32, 7),
			  u'entity_id': 5936L,
			  u'new_value': u'',
			  u'old_value': u'28 TM',
			  u'user': u'Niels'}],
	 5956L: [{'column': 'lens',
			  u'created_at': datetime.datetime(2021, 5, 21, 16, 39, 56),
			  u'entity_id': 5956L,
			  u'new_value': u'',
			  u'old_value': u'35 S14',
			  u'user': u'Unit'}],
	 5981L: [{'column': 'lens',
			  u'created_at': datetime.datetime(2021, 5, 5, 14, 15, 6),
			  u'entity_id': 5981L,
			  u'new_value': u'',
			  u'old_value': u'18 LT',
			  u'user': u'Unit'}],
	 5982L: [{'column': 'lens',
			  u'created_at': datetime.datetime(2021, 5, 13, 10, 43, 34),
			  u'entity_id': 5982L,
			  u'new_value': u'',
			  u'old_value': u'24 LT',
			  u'user': u'Unit'}],
	 5988L: [{'column': 'lens',
			  u'created_at': datetime.datetime(2021, 4, 28, 15, 44, 2),
			  u'entity_id': 5988L,
			  u'new_value': u'',
			  u'old_value': u'18 NG',
			  u'user': u'Unit'}],
	 5992L: [{'column': 'lens',
			  u'created_at': datetime.datetime(2021, 4, 28, 16, 50, 59),
			  u'entity_id': 5992L,
			  u'new_value': u'',
			  u'old_value': u'28 CM',
			  u'user': u'Unit'}],
	 6011L: [{'column': 'lens',
			  u'created_at': datetime.datetime(2021, 4, 29, 13, 29, 49),
			  u'entity_id': 6011L,
			  u'new_value': u'',
			  u'old_value': u'28 TM',
			  u'user': u'Unit'}],
	 6018L: [{'column': 'lens',
			  u'created_at': datetime.datetime(2021, 4, 29, 15, 18, 46),
			  u'entity_id': 6018L,
			  u'new_value': u'',
			  u'old_value': u'24 TM',
			  u'user': u'Unit'}],
	 6020L: [{'column': 'lens',
			  u'created_at': datetime.datetime(2021, 5, 3, 10, 0, 35),
			  u'entity_id': 6020L,
			  u'new_value': u'',
			  u'old_value': u'35 S14',
			  u'user': u'Unit'}],
	 6025L: [{'column': 'lens',
			  u'created_at': datetime.datetime(2021, 5, 7, 12, 41, 1),
			  u'entity_id': 6025L,
			  u'new_value': u'',
			  u'old_value': u'14 BG',
			  u'user': u'Unit'}],
	 6026L: [{'column': 'lens',
			  u'created_at': datetime.datetime(2021, 5, 5, 9, 12, 30),
			  u'entity_id': 6026L,
			  u'new_value': u'',
			  u'old_value': u'55 TM',
			  u'user': u'Unit'}],
	 6027L: [{'column': 'lens',
			  u'created_at': datetime.datetime(2021, 5, 4, 13, 7, 55),
			  u'entity_id': 6027L,
			  u'new_value': u'',
			  u'old_value': u'28 TM',
			  u'user': u'Unit'}],
	 6032L: [{'column': 'lens',
			  u'created_at': datetime.datetime(2021, 5, 3, 15, 45, 4),
			  u'entity_id': 6032L,
			  u'new_value': u'',
			  u'old_value': u'28 TM',
			  u'user': u'Unit'}],
	 6042L: [{'column': 'lens',
			  u'created_at': datetime.datetime(2021, 4, 20, 15, 35, 6),
			  u'entity_id': 6042L,
			  u'new_value': u'',
			  u'old_value': u'28 TM',
			  u'user': u'Niels'}],
	 6046L: [{'column': 'lens',
			  u'created_at': datetime.datetime(2021, 5, 11, 10, 36, 12),
			  u'entity_id': 6046L,
			  u'new_value': u'',
			  u'old_value': u'18 NG',
			  u'user': u'Unit'}],
	 6047L: [{'column': 'lens',
			  u'created_at': datetime.datetime(2021, 5, 18, 9, 27, 43),
			  u'entity_id': 6047L,
			  u'new_value': u'',
			  u'old_value': u'18 BG',
			  u'user': u'Unit'}],
	 6049L: [{'column': 'lens',
			  u'created_at': datetime.datetime(2021, 4, 30, 15, 10, 43),
			  u'entity_id': 6049L,
			  u'new_value': u'',
			  u'old_value': u'24 CM',
			  u'user': u'Unit'}],
	 6050L: [{'column': 'lens',
			  u'created_at': datetime.datetime(2021, 5, 7, 15, 53, 20),
			  u'entity_id': 6050L,
			  u'new_value': u'',
			  u'old_value': u'28 TM',
			  u'user': u'Unit'}],
	 6071L: [{'column': 'lens',
			  u'created_at': datetime.datetime(2021, 5, 21, 16, 27, 7),
			  u'entity_id': 6071L,
			  u'new_value': u'',
			  u'old_value': u'28 TM',
			  u'user': u'Unit'}],
	 6084L: [{'column': 'lens',
			  u'created_at': datetime.datetime(2021, 5, 7, 11, 25, 24),
			  u'entity_id': 6084L,
			  u'new_value': u'',
			  u'old_value': u'18 LT',
			  u'user': u'Unit'}],
	 6095L: [{'column': 'lens',
			  u'created_at': datetime.datetime(2021, 4, 19, 18, 26, 52),
			  u'entity_id': 6095L,
			  u'new_value': u'',
			  u'old_value': u'55 TM',
			  u'user': u'Unit'}],
	 6138L: [{'column': 'lens',
			  u'created_at': datetime.datetime(2021, 5, 7, 9, 54, 59),
			  u'entity_id': 6138L,
			  u'new_value': u'',
			  u'old_value': u'14 CM',
			  u'user': u'Morten.S'}],
	 6151L: [{'column': 'lens',
			  u'created_at': datetime.datetime(2021, 5, 10, 9, 40, 14),
			  u'entity_id': 6151L,
			  u'new_value': u'',
			  u'old_value': u'14 CM',
			  u'user': u'Unit'}],
	 6160L: [{'column': 'lens',
			  u'created_at': datetime.datetime(2021, 5, 3, 17, 7, 43),
			  u'entity_id': 6160L,
			  u'new_value': u'',
			  u'old_value': u'14 CM',
			  u'user': u'Unit'}],
	 6162L: [{'column': 'lens',
			  u'created_at': datetime.datetime(2021, 4, 22, 14, 19, 9),
			  u'entity_id': 6162L,
			  u'new_value': u'',
			  u'old_value': u'35 S14',
			  u'user': u'Unit'}],
	 6163L: [{'column': 'lens',
			  u'created_at': datetime.datetime(2021, 4, 26, 15, 14, 39),
			  u'entity_id': 6163L,
			  u'new_value': u'',
			  u'old_value': u'14 BG',
			  u'user': u'Niels'}],
	 6170L: [{'column': 'lens',
			  u'created_at': datetime.datetime(2021, 4, 28, 10, 15, 25),
			  u'entity_id': 6170L,
			  u'new_value': u'',
			  u'old_value': u'20 TM',
			  u'user': u'Unit'}],
	 6172L: [{'column': 'lens',
			  u'created_at': datetime.datetime(2021, 5, 6, 9, 6, 46),
			  u'entity_id': 6172L,
			  u'new_value': u'',
			  u'old_value': u'24 Q',
			  u'user': u'Morten.S'}],
	 6179L: [{'column': 'lens',
			  u'created_at': datetime.datetime(2021, 4, 22, 15, 3, 54),
			  u'entity_id': 6179L,
			  u'new_value': u'',
			  u'old_value': u'20 TM',
			  u'user': u'Unit'}],
	 6180L: [{'column': 'lens',
			  u'created_at': datetime.datetime(2021, 4, 22, 14, 40, 22),
			  u'entity_id': 6180L,
			  u'new_value': u'',
			  u'old_value': u'35 S14',
			  u'user': u'Unit'}],
	 6189L: [{'column': 'lens',
			  u'created_at': datetime.datetime(2021, 4, 23, 14, 39, 54),
			  u'entity_id': 6189L,
			  u'new_value': u'',
			  u'old_value': u'35 S14',
			  u'user': u'Niels'}],
	 6199L: [{'column': 'lens',
			  u'created_at': datetime.datetime(2021, 4, 29, 14, 0, 24),
			  u'entity_id': 6199L,
			  u'new_value': u'',
			  u'old_value': u'14 CM',
			  u'user': u'Morten.S'}],
	 6201L: [{'column': 'lens',
			  u'created_at': datetime.datetime(2021, 4, 27, 10, 44, 30),
			  u'entity_id': 6201L,
			  u'new_value': u'',
			  u'old_value': u'28 CM',
			  u'user': u'Unit'}],
	 6206L: [{'column': 'lens',
			  u'created_at': datetime.datetime(2021, 5, 11, 14, 53, 33),
			  u'entity_id': 6206L,
			  u'new_value': u'',
			  u'old_value': u'14 CM',
			  u'user': u'Unit'}],
	 6209L: [{'column': 'lens',
			  u'created_at': datetime.datetime(2021, 5, 11, 16, 2, 49),
			  u'entity_id': 6209L,
			  u'new_value': u'',
			  u'old_value': u'24 Q',
			  u'user': u'Unit'}],
	 6226L: [{'column': 'lens',
			  u'created_at': datetime.datetime(2021, 4, 22, 16, 45, 14),
			  u'entity_id': 6226L,
			  u'new_value': u'',
			  u'old_value': u'24 Q',
			  u'user': u'Morten.S'}],
	 6283L: [{'column': 'lens',
			  u'created_at': datetime.datetime(2021, 5, 11, 11, 40, 42),
			  u'entity_id': 6283L,
			  u'new_value': u'',
			  u'old_value': u'28 TM',
			  u'user': u'Unit'}],
	 6302L: [{'column': 'lens',
			  u'created_at': datetime.datetime(2021, 4, 30, 16, 24, 41),
			  u'entity_id': 6302L,
			  u'new_value': u'',
			  u'old_value': u'14 BG',
			  u'user': u'Unit'}],
	 6305L: [{'column': 'lens',
			  u'created_at': datetime.datetime(2021, 5, 21, 12, 57, 37),
			  u'entity_id': 6305L,
			  u'new_value': u'',
			  u'old_value': u'14 CM',
			  u'user': u'Unit'}],
	 6317L: [{'column': 'lens',
			  u'created_at': datetime.datetime(2021, 4, 26, 11, 41, 33),
			  u'entity_id': 6317L,
			  u'new_value': u'',
			  u'old_value': u'18 NG',
			  u'user': u'Niels'}],
	 6318L: [{'column': 'lens',
			  u'created_at': datetime.datetime(2021, 4, 21, 16, 44, 20),
			  u'entity_id': 6318L,
			  u'new_value': u'',
			  u'old_value': u'35 S14',
			  u'user': u'Unit'}],
	 6333L: [{'column': 'lens',
			  u'created_at': datetime.datetime(2021, 5, 7, 11, 37, 33),
			  u'entity_id': 6333L,
			  u'new_value': u'',
			  u'old_value': u'14 CM',
			  u'user': u'Morten.S'}],
	 6340L: [{'column': 'lens',
			  u'created_at': datetime.datetime(2021, 4, 23, 10, 7, 9),
			  u'entity_id': 6340L,
			  u'new_value': u'',
			  u'old_value': u'35 S14',
			  u'user': u'Niels'}],
	 6341L: [{'column': 'lens',
			  u'created_at': datetime.datetime(2021, 4, 22, 17, 4, 48),
			  u'entity_id': 6341L,
			  u'new_value': u'',
			  u'old_value': u'50 TM',
			  u'user': u'Niels'}],
	 6352L: [{'column': 'lens',
			  u'created_at': datetime.datetime(2021, 4, 22, 12, 25, 58),
			  u'entity_id': 6352L,
			  u'new_value': u'',
			  u'old_value': u'14 BG',
			  u'user': u'Unit'}],
	 6358L: [{'column': 'lens',
			  u'created_at': datetime.datetime(2021, 4, 20, 16, 11, 2),
			  u'entity_id': 6358L,
			  u'new_value': u'',
			  u'old_value': u'35 Q1',
			  u'user': u'Unit'}],
	 6361L: [{'column': 'lens',
			  u'created_at': datetime.datetime(2021, 5, 4, 11, 40, 29),
			  u'entity_id': 6361L,
			  u'new_value': u'',
			  u'old_value': u'35 Q2',
			  u'user': u'Morten.S'}],
	 6365L: [{'column': 'lens',
			  u'created_at': datetime.datetime(2021, 5, 4, 10, 23, 7),
			  u'entity_id': 6365L,
			  u'new_value': u'',
			  u'old_value': u'14 CM',
			  u'user': u'Morten.S'}],
	 6379L: [{'column': 'lens',
			  u'created_at': datetime.datetime(2021, 4, 23, 12, 12, 57),
			  u'entity_id': 6379L,
			  u'new_value': u'',
			  u'old_value': u'35 S14',
			  u'user': u'Niels'}],
	 6388L: [{'column': 'lens',
			  u'created_at': datetime.datetime(2021, 4, 23, 10, 48, 58),
			  u'entity_id': 6388L,
			  u'new_value': u'',
			  u'old_value': u'14 CM',
			  u'user': u'Unit'}],
	 6392L: [{'column': 'lens',
			  u'created_at': datetime.datetime(2021, 4, 27, 10, 56, 27),
			  u'entity_id': 6392L,
			  u'new_value': u'',
			  u'old_value': u'28 TM',
			  u'user': u'Unit'}],
	 6396L: [{'column': 'lens',
			  u'created_at': datetime.datetime(2021, 4, 22, 12, 54, 24),
			  u'entity_id': 6396L,
			  u'new_value': u'',
			  u'old_value': u'20 TM',
			  u'user': u'Morten.S'}],
	 6399L: [{'column': 'lens',
			  u'created_at': datetime.datetime(2021, 4, 19, 16, 56, 39),
			  u'entity_id': 6399L,
			  u'new_value': u'',
			  u'old_value': u'35 Q2',
			  u'user': u'Unit'}],
	 6400L: [{'column': 'lens',
			  u'created_at': datetime.datetime(2021, 4, 19, 14, 57, 42),
			  u'entity_id': 6400L,
			  u'new_value': u'',
			  u'old_value': u'24 Q',
			  u'user': u'Unit'}],
	 6407L: [{'column': 'lens',
			  u'created_at': datetime.datetime(2021, 5, 6, 14, 21, 36),
			  u'entity_id': 6407L,
			  u'new_value': u'',
			  u'old_value': u'18 LT',
			  u'user': u'Unit'}],
	 6461L: [{'column': 'lens',
			  u'created_at': datetime.datetime(2021, 4, 27, 11, 36, 31),
			  u'entity_id': 6461L,
			  u'new_value': u'',
			  u'old_value': u'14 CM',
			  u'user': u'Unit'}],
	 6466L: [{'column': 'lens',
			  u'created_at': datetime.datetime(2021, 5, 6, 11, 39, 2),
			  u'entity_id': 6466L,
			  u'new_value': u'',
			  u'old_value': u'35 Q2',
			  u'user': u'Unit'}],
	 6548L: [{'column': 'lens',
			  u'created_at': datetime.datetime(2021, 4, 29, 14, 54, 7),
			  u'entity_id': 6548L,
			  u'new_value': u'',
			  u'old_value': u'18 CM',
			  u'user': u'Morten.S'}],
	 6586L: [{'column': 'lens',
			  u'created_at': datetime.datetime(2021, 4, 26, 12, 7, 8),
			  u'entity_id': 6586L,
			  u'new_value': u'',
			  u'old_value': u'14 CM',
			  u'user': u'Unit'}],
	 6589L: [{'column': 'lens',
			  u'created_at': datetime.datetime(2021, 4, 21, 15, 14, 38),
			  u'entity_id': 6589L,
			  u'new_value': u'',
			  u'old_value': u'35 S14',
			  u'user': u'Unit'}],
	 6593L: [{'column': 'lens',
			  u'created_at': datetime.datetime(2021, 4, 29, 17, 4, 29),
			  u'entity_id': 6593L,
			  u'new_value': u'',
			  u'old_value': u'24 TM',
			  u'user': u'Unit'}],
	 6600L: [{'column': 'lens',
			  u'created_at': datetime.datetime(2021, 5, 6, 9, 36, 52),
			  u'entity_id': 6600L,
			  u'new_value': u'',
			  u'old_value': u'14 BG',
			  u'user': u'Unit'}],
	 6605L: [{'column': 'lens',
			  u'created_at': datetime.datetime(2021, 5, 12, 11, 38, 20),
			  u'entity_id': 6605L,
			  u'new_value': u'',
			  u'old_value': u'35 Q2',
			  u'user': u'Unit'}],
	 6607L: [{'column': 'lens',
			  u'created_at': datetime.datetime(2021, 5, 13, 10, 18, 34),
			  u'entity_id': 6607L,
			  u'new_value': u'',
			  u'old_value': u'14 CM',
			  u'user': u'Unit'}],
	 6608L: [{'column': 'lens',
			  u'created_at': datetime.datetime(2021, 5, 18, 14, 25, 19),
			  u'entity_id': 6608L,
			  u'new_value': u'',
			  u'old_value': u'14 CM',
			  u'user': u'Unknown User'}]}


	q018-0_s045-0 - 'lens' >> '14 CM'
	q026-0_s018-0 - 'lens' >> '28 TM'
	q026-0_s024-0 - 'lens' >> '28 TM'
	q026-0_s025-0 - 'lens' >> '28 TM'
	q031-0_s001-0 - 'lens' >> '35 S14'
	q037-0_s001-0 - 'lens' >> '18 LT'
	q037-0_s002-0 - 'lens' >> '24 LT'
	q042-0_s002-0 - 'lens' >> '18 NG'
	q042-0_s006-0b - 'lens' >> '24 TM'
	q042-0_s006-0 - 'lens' >> '28 CM'
	q042-0_s026-0 - 'lens' >> '28 TM'
	q042-0_s034-0 - 'lens' >> '24 TM'
	q042-0_s036-0 - 'lens' >> '35 S14'
	q042-0_s046-0 - 'lens' >> '14 BG'
	q042-0_s047-0 - 'lens' >> '55 TM'
	q042-0_s048-0 - 'lens' >> '28 TM'
	q042-0_s053-0 - 'lens' >> '28 TM'
	q043-0_s021-0 - 'lens' >> '28 TM'
	q044-0_s001-0 - 'lens' >> '18 NG'
	q044-0_s002-0 - 'lens' >> '18 BG'
	q044-0_s004-0 - 'lens' >> '24 CM'
	q044-0_s005-0 - 'lens' >> '28 TM'
	q047-0_s006-0 - 'lens' >> '28 TM'
	q049-0_s009-0 - 'lens' >> '18 LT'
	q054-0_s014-0 - 'lens' >> '55 TM'
	q071-0_s001-0 - 'lens' >> '14 CM'
	q072-0_s015-0 - 'lens' >> '14 CM'
	q074-0_s014-0 - 'lens' >> '14 CM'
	q074-0_s017-0 - 'lens' >> '35 S14'
	q074-0_s020-0 - 'lens' >> '14 BG'
	q076-0_s004-0 - 'lens' >> '20 TM'
	q076-0_s007-0 - 'lens' >> '24 Q'
	q078-0_s002-0 - 'lens' >> '20 TM'
	q078-0_s003-0 - 'lens' >> '35 S14'
	q079-0_s005-0 - 'lens' >> '35 S14'
	q079-0_s018-0 - 'lens' >> '14 CM'
	q080-0_s002-0 - 'lens' >> '28 CM'
	q080-0_s007-0 - 'lens' >> '14 CM'
	q080-0_s010-0 - 'lens' >> '24 Q'
	q083-0_s010-0 - 'lens' >> '24 Q'
	q037-0_s001-3 - 'lens' >> '28 TM'
	q053-0_s002-3 - 'lens' >> '14 BG'
	q018-0_s039-7 - 'lens' >> '14 CM'
	q069-0_s001-2 - 'lens' >> '18 NG'
	q069-0_s001-4 - 'lens' >> '35 S14'
	q071-0_s007-0 - 'lens' >> '14 CM'
	q073-0_s009-0 - 'lens' >> '35 S14'
	q073-0_s010-0 - 'lens' >> '50 TM'
	q074-0_s020-7 - 'lens' >> '14 BG'
	q075-0_s000-5 - 'lens' >> '35 Q1'
	q076-0_s005-3 - 'lens' >> '35 Q2'
	q076-0_s005-8 - 'lens' >> '14 CM'
	q078-0_s008-4 - 'lens' >> '35 S14'
	q079-0_s008-3 - 'lens' >> '14 CM'
	q080-0_s002-7 - 'lens' >> '28 TM'
	q083-0_s001-5 - 'lens' >> '20 TM'
	q086-0_s003-3 - 'lens' >> '35 Q2'
	q086-0_s003-5 - 'lens' >> '24 Q'
	q053-0_s000-6 - 'lens' >> '18 LT'
	q076-0_s004-7 - 'lens' >> '14 CM'
	q076-0_s008-7 - 'lens' >> '35 Q2'
	q079-0_s012-3 - 'lens' >> '18 CM'
	q080-0_s008-5 - 'lens' >> '14 CM'
	q069-0_s003-5b - 'lens' >> '35 S14'
	q055-0_s002-0b - 'lens' >> '14 BG'
	q080-0_s017-0b - 'lens' >> '35 Q2'
	slate_07325 - 'lens' >> '14 CM'
	q009-0_s001-0b - 'lens' >> '14 CM'
	Checked 216 slates
	Slate(code='q086-0_s003-5', id=6400)

	q086-0_s003-5 - 2021-04-19 15:52:35 - 2021-04-19 16:07:51
		lens: '24 Q' (Unit/2021-04-19 14:57:42)
	Restored data on slate q086-0_s003-5 for column lens
	Slate(code='q042-0_s034-0', id=6018)

	q042-0_s034-0 - 2021-04-29 15:20:46 - 2021-04-29 16:56:49
		lens: '24 TM' (Unit/2021-04-29 15:18:46)
	Restored data on slate q042-0_s034-0 for column lens
	Slate(code='q018-0_s045-0', id=5892)

	q018-0_s045-0 - 2021-05-18 10:26:49 - 2021-05-18 14:18:54
		lens: '14 CM' (Unit/2021-05-18 13:38:38)
	Restored data on slate q018-0_s045-0 for column lens
	Slate(code='q072-0_s015-0', id=6151)

	q072-0_s015-0 - 2021-05-10 11:43:24 - 2021-05-10 13:00:25
		lens: '14 CM' (Unit/2021-05-10 09:40:14)
	Restored data on slate q072-0_s015-0 for column lens
	Slate(code='q042-0_s046-0', id=6025)

	q042-0_s046-0 - 2021-05-07 11:00:46 - None
		lens: '14 BG' (Unit/2021-05-07 12:41:01)
	Restored data on slate q042-0_s046-0 for column lens
	Slate(code='q042-0_s047-0', id=6026)

	q042-0_s047-0 - 2021-05-05 10:16:58 - 2021-05-05 10:51:45
		lens: '55 TM' (Unit/2021-05-05 09:12:30)
	Restored data on slate q042-0_s047-0 for column lens
	Slate(code='q042-0_s048-0', id=6027)

	q042-0_s048-0 - 2021-05-04 13:49:30 - 2021-05-04 15:21:36
		lens: '28 TM' (Unit/2021-05-04 13:07:55)
	Restored data on slate q042-0_s048-0 for column lens
	Slate(code='q069-0_s001-2', id=6317)

	q069-0_s001-2 - 2021-04-26 12:36:07 - 2021-04-26 14:26:16
		lens: '18 NG' (Niels/2021-04-26 11:41:33)
	Restored data on slate q069-0_s001-2 for column lens
	Slate(code='q042-0_s053-0', id=6032)

	q042-0_s053-0 - 2021-05-04 09:10:30 - 2021-05-04 10:13:54
		lens: '28 TM' (Unit/2021-05-03 15:45:04)
	Restored data on slate q042-0_s053-0 for column lens
	Slate(code='q074-0_s017-0', id=6162)

	q074-0_s017-0 - 2021-04-22 14:07:21 - 2021-04-22 14:38:15
		lens: '35 S14' (Unit/2021-04-22 14:19:09)
	Restored data on slate q074-0_s017-0 for column lens
	Slate(code='q074-0_s020-0', id=6163)

	q074-0_s020-0 - 2021-04-26 15:11:09 - 2021-04-26 15:21:31
		lens: '14 BG' (Niels/2021-04-26 15:14:39)
	Restored data on slate q074-0_s020-0 for column lens
	Slate(code='q079-0_s012-3', id=6548)

	q079-0_s012-3 - 2021-04-29 15:37:48 - 2021-04-29 15:54:51
		lens: '18 CM' (Morten.S/2021-04-29 14:54:07)
	Restored data on slate q079-0_s012-3 for column lens
	Slate(code='q009-0_s001-0b', id=6607)

	q009-0_s001-0b - 2021-05-13 10:31:59 - 2021-05-13 12:28:43
		lens: '14 CM' (Unit/2021-05-13 10:18:34)
	Restored data on slate q009-0_s001-0b for column lens
	Slate(code='q042-0_s036-0', id=6020)

	q042-0_s036-0 - 2021-05-03 10:39:13 - 2021-05-03 10:57:03
		lens: '35 S14' (Unit/2021-05-03 10:00:35)
	Restored data on slate q042-0_s036-0 for column lens
	Slate(code='q043-0_s021-0', id=6042)

	q043-0_s021-0 - 2021-04-20 16:25:06 - 2021-04-20 16:33:02
		lens: '28 TM' (Niels/2021-04-20 15:35:06)
	Restored data on slate q043-0_s021-0 for column lens
	Slate(code='q076-0_s007-0', id=6172)

	q076-0_s007-0 - 2021-05-05 15:31:26 - 2021-05-05 16:57:23
		lens: '24 Q' (Morten.S/2021-05-06 09:06:46)
	Restored data on slate q076-0_s007-0 for column lens
	Slate(code='q076-0_s004-0', id=6170)

	q076-0_s004-0 - 2021-04-27 15:32:17 - None
		lens: '20 TM' (Unit/2021-04-28 10:15:25)
	Restored data on slate q076-0_s004-0 for column lens
	Slate(code='q044-0_s001-0', id=6046)

	q044-0_s001-0 - 2021-05-11 10:55:15 - 2021-05-11 11:29:59
		lens: '18 NG' (Unit/2021-05-11 10:36:12)
	Restored data on slate q044-0_s001-0 for column lens
	Slate(code='q044-0_s002-0', id=6047)

	q044-0_s002-0 - 2021-05-18 10:43:42 - 2021-05-18 10:57:00
		lens: '18 BG' (Unit/2021-05-18 09:27:43)
	Restored data on slate q044-0_s002-0 for column lens
	Slate(code='q053-0_s000-6', id=6407)

	q053-0_s000-6 - 2021-05-06 14:22:46 - 2021-05-06 14:44:15
		lens: '18 LT' (Unit/2021-05-06 14:21:36)
	Restored data on slate q053-0_s000-6 for column lens
	Slate(code='q044-0_s004-0', id=6049)

	q044-0_s004-0 - 2021-04-30 14:35:16 - 2021-04-30 15:22:28
		lens: '24 CM' (Unit/2021-04-30 15:10:43)
	Restored data on slate q044-0_s004-0 for column lens
	Slate(code='q044-0_s005-0', id=6050)

	q044-0_s005-0 - 2021-05-07 17:03:08 - 2021-05-07 17:09:27
		lens: '28 TM' (Unit/2021-05-07 15:53:20)
	Restored data on slate q044-0_s005-0 for column lens
	Slate(code='q078-0_s002-0', id=6179)

	q078-0_s002-0 - 2021-04-22 15:19:26 - 2021-04-22 15:26:54
		lens: '20 TM' (Unit/2021-04-22 15:03:54)
	Restored data on slate q078-0_s002-0 for column lens
	Slate(code='q078-0_s003-0', id=6180)

	q078-0_s003-0 - 2021-04-22 14:41:03 - 2021-04-22 14:44:17
		lens: '35 S14' (Unit/2021-04-22 14:40:22)
	Restored data on slate q078-0_s003-0 for column lens
	Slate(code='q026-0_s018-0', id=5931)

	q026-0_s018-0 - 2021-05-04 16:36:12 - 2021-05-05 09:33:53
		lens: '28 TM' (Unit/2021-05-04 17:07:18)
	Restored data on slate q026-0_s018-0 for column lens
	Slate(code='q079-0_s005-0', id=6189)

	q079-0_s005-0 - 2021-04-23 14:51:49 - 2021-04-23 14:55:29
		lens: '35 S14' (Niels/2021-04-23 14:39:54)
	Restored data on slate q079-0_s005-0 for column lens
	Slate(code='q069-0_s001-4', id=6318)

	q069-0_s001-4 - 2021-04-21 16:11:09 - 2021-04-21 16:46:11
		lens: '35 S14' (Unit/2021-04-21 16:44:20)
	Restored data on slate q069-0_s001-4 for column lens
	Slate(code='q026-0_s024-0', id=5935)

	q026-0_s024-0 - 2021-04-20 12:08:59 - None
		lens: '28 TM' (Niels/2021-04-20 12:06:45)
	Restored data on slate q026-0_s024-0 for column lens
	Slate(code='q026-0_s025-0', id=5936)

	q026-0_s025-0 - 2021-04-20 14:36:27 - 2021-04-20 14:43:08
		lens: '28 TM' (Niels/2021-04-20 14:32:07)
	Restored data on slate q026-0_s025-0 for column lens
	Slate(code='q076-0_s005-8', id=6365)

	q076-0_s005-8 - 2021-05-04 09:54:15 - 2021-05-04 10:23:54
		lens: '14 CM' (Morten.S/2021-05-04 10:23:07)
	Restored data on slate q076-0_s005-8 for column lens
	Slate(code='slate_07325', id=6608)

	slate_07325 - 2020-11-10 15:13:01 - None
		lens: '14 CM' (Unknown User/2021-05-18 14:25:19)
	Restored data on slate slate_07325 for column lens
	Slate(code='q053-0_s002-3', id=6302)

	q053-0_s002-3 - 2021-04-30 16:05:39 - 2021-04-30 16:35:11
		lens: '14 BG' (Unit/2021-04-30 16:24:41)
	Restored data on slate q053-0_s002-3 for column lens
	Slate(code='q047-0_s006-0', id=6071)

	q047-0_s006-0 - 2021-05-21 16:08:51 - 2021-05-21 16:29:45
		lens: '28 TM' (Unit/2021-05-21 16:27:07)
	Restored data on slate q047-0_s006-0 for column lens
	Slate(code='q080-0_s002-0', id=6201)

	q080-0_s002-0 - 2021-04-27 10:39:36 - 2021-04-27 10:46:46
		lens: '28 CM' (Unit/2021-04-27 10:44:30)
	Restored data on slate q080-0_s002-0 for column lens
	Slate(code='q080-0_s008-5', id=6586)

	q080-0_s008-5 - 2021-04-26 12:52:04 - 2021-04-26 13:16:49
		lens: '14 CM' (Unit/2021-04-26 12:07:08)
	Restored data on slate q080-0_s008-5 for column lens
	Slate(code='q049-0_s009-0', id=6084)

	q049-0_s009-0 - 2021-05-07 13:42:30 - 2021-05-07 14:08:56
		lens: '18 LT' (Unit/2021-05-07 11:25:24)
	Restored data on slate q049-0_s009-0 for column lens
	Slate(code='q071-0_s007-0', id=6333)

	q071-0_s007-0 - 2021-05-07 12:29:30 - 2021-05-07 12:36:26
		lens: '14 CM' (Morten.S/2021-05-07 11:37:33)
	Restored data on slate q071-0_s007-0 for column lens
	Slate(code='q080-0_s007-0', id=6206)

	q080-0_s007-0 - 2021-05-11 14:49:44 - 2021-05-11 15:01:52
		lens: '14 CM' (Unit/2021-05-11 14:53:33)
	Restored data on slate q080-0_s007-0 for column lens
	Slate(code='q042-0_s006-0b', id=6593)

	q042-0_s006-0b - 2021-04-29 17:30:25 - 2021-04-29 17:48:20
		lens: '24 TM' (Unit/2021-04-29 17:04:29)
	Restored data on slate q042-0_s006-0b for column lens
	Slate(code='q076-0_s008-7', id=6466)

	q076-0_s008-7 - 2021-05-06 12:19:29 - 2021-05-06 12:27:19
		lens: '35 Q2' (Unit/2021-05-06 11:39:02)
	Restored data on slate q076-0_s008-7 for column lens
	Slate(code='q037-0_s001-3', id=6283)

	q037-0_s001-3 - 2021-05-11 16:14:42 - 2021-05-11 16:17:43
		lens: '28 TM' (Unit/2021-05-11 11:40:42)
	Restored data on slate q037-0_s001-3 for column lens
	Slate(code='q031-0_s001-0', id=5956)

	q031-0_s001-0 - 2021-05-21 17:00:14 - 2021-05-21 18:00:08
		lens: '35 S14' (Unit/2021-05-21 16:39:56)
	Restored data on slate q031-0_s001-0 for column lens
	Slate(code='q073-0_s010-0', id=6341)

	q073-0_s010-0 - 2021-04-22 17:06:04 - 2021-04-22 17:09:06
		lens: '50 TM' (Niels/2021-04-22 17:04:48)
	Restored data on slate q073-0_s010-0 for column lens
	Slate(code='q018-0_s039-7', id=6305)

	q018-0_s039-7 - 2021-05-21 12:41:15 - 2021-05-21 13:17:14
		lens: '14 CM' (Unit/2021-05-21 12:57:37)
	Restored data on slate q018-0_s039-7 for column lens
	Slate(code='q055-0_s002-0b', id=6600)

	q055-0_s002-0b - 2021-05-06 09:50:28 - 2021-05-06 11:11:22
		lens: '14 BG' (Unit/2021-05-06 09:36:52)
	Restored data on slate q055-0_s002-0b for column lens
	Slate(code='q079-0_s018-0', id=6199)

	q079-0_s018-0 - 2021-04-29 13:44:15 - 2021-04-29 14:26:49
		lens: '14 CM' (Morten.S/2021-04-29 14:00:24)
	Restored data on slate q079-0_s018-0 for column lens
	Slate(code='q080-0_s017-0b', id=6605)

	q080-0_s017-0b - 2021-05-12 11:09:25 - 2021-05-12 11:44:49
		lens: '35 Q2' (Unit/2021-05-12 11:38:20)
	Restored data on slate q080-0_s017-0b for column lens
	Slate(code='q054-0_s014-0', id=6095)

	q054-0_s014-0 - 2021-04-19 18:28:03 - 2021-04-19 18:34:13
		lens: '55 TM' (Unit/2021-04-19 18:26:52)
	Restored data on slate q054-0_s014-0 for column lens
	Slate(code='q074-0_s020-7', id=6352)

	q074-0_s020-7 - 2021-04-22 12:13:41 - 2021-04-22 12:44:17
		lens: '14 BG' (Unit/2021-04-22 12:25:58)
	Restored data on slate q074-0_s020-7 for column lens
	Slate(code='q083-0_s010-0', id=6226)

	q083-0_s010-0 - 2021-04-22 16:39:10 - None
		lens: '24 Q' (Morten.S/2021-04-22 16:45:14)
	Restored data on slate q083-0_s010-0 for column lens
	Slate(code='q075-0_s000-5', id=6358)

	q075-0_s000-5 - 2021-04-20 15:40:33 - 2021-04-21 10:13:34
		lens: '35 Q1' (Unit/2021-04-20 16:11:02)
	Restored data on slate q075-0_s000-5 for column lens
	Slate(code='q076-0_s005-3', id=6361)

	q076-0_s005-3 - 2021-05-04 11:48:58 - 2021-05-04 11:58:12
		lens: '35 Q2' (Morten.S/2021-05-04 11:40:29)
	Restored data on slate q076-0_s005-3 for column lens
	Slate(code='q073-0_s009-0', id=6340)

	q073-0_s009-0 - 2021-04-23 10:17:28 - 2021-04-23 10:22:59
		lens: '35 S14' (Niels/2021-04-23 10:07:09)
	Restored data on slate q073-0_s009-0 for column lens
	Slate(code='q037-0_s001-0', id=5981)

	q037-0_s001-0 - 2021-05-05 12:20:54 - 2021-05-05 15:33:32
		lens: '18 LT' (Unit/2021-05-05 14:15:06)
	Restored data on slate q037-0_s001-0 for column lens
	Slate(code='q037-0_s002-0', id=5982)

	q037-0_s002-0 - 2021-05-13 11:06:50 - 2021-05-13 13:08:08
		lens: '24 LT' (Unit/2021-05-13 10:43:34)
	Restored data on slate q037-0_s002-0 for column lens
	Slate(code='q074-0_s014-0', id=6160)

	q074-0_s014-0 - 2021-05-03 16:40:20 - 2021-05-03 17:11:12
		lens: '14 CM' (Unit/2021-05-03 17:07:43)
	Restored data on slate q074-0_s014-0 for column lens
	Slate(code='q042-0_s002-0', id=5988)

	q042-0_s002-0 - 2021-04-28 13:22:57 - None
		lens: '18 NG' (Unit/2021-04-28 15:44:02)
	Restored data on slate q042-0_s002-0 for column lens
	Slate(code='q080-0_s010-0', id=6209)

	q080-0_s010-0 - 2021-04-26 14:29:19 - 2021-05-11 16:07:16
		lens: '24 Q' (Unit/2021-05-11 16:02:49)
	Restored data on slate q080-0_s010-0 for column lens
	Slate(code='q042-0_s006-0', id=5992)

	q042-0_s006-0 - 2021-04-29 09:35:59 - 2021-04-29 09:53:41
		lens: '28 CM' (Unit/2021-04-28 16:50:59)
	Restored data on slate q042-0_s006-0 for column lens
	Slate(code='q078-0_s008-4', id=6379)

	q078-0_s008-4 - 2021-04-23 12:31:53 - 2021-04-23 14:03:19
		lens: '35 S14' (Niels/2021-04-23 12:12:57)
	Restored data on slate q078-0_s008-4 for column lens
	Slate(code='q076-0_s004-7', id=6461)

	q076-0_s004-7 - 2021-04-27 14:04:11 - 2021-04-27 14:28:39
		lens: '14 CM' (Unit/2021-04-27 11:36:31)
	Restored data on slate q076-0_s004-7 for column lens
	Slate(code='q079-0_s008-3', id=6388)

	q079-0_s008-3 - 2021-04-29 12:07:22 - None
		lens: '14 CM' (Unit/2021-04-23 10:48:58)
	Restored data on slate q079-0_s008-3 for column lens
	Slate(code='q080-0_s002-7', id=6392)

	q080-0_s002-7 - 2021-04-27 11:29:56 - 2021-04-27 11:33:35
		lens: '28 TM' (Unit/2021-04-27 10:56:27)
	Restored data on slate q080-0_s002-7 for column lens
	Slate(code='q069-0_s003-5b', id=6589)

	q069-0_s003-5b - 2021-04-21 15:20:16 - 2021-04-21 15:34:15
		lens: '35 S14' (Unit/2021-04-21 15:14:38)
	Restored data on slate q069-0_s003-5b for column lens
	Slate(code='q071-0_s001-0', id=6138)

	q071-0_s001-0 - 2021-05-07 10:46:18 - 2021-05-07 11:29:41
		lens: '14 CM' (Morten.S/2021-05-07 09:54:59)
	Restored data on slate q071-0_s001-0 for column lens
	Slate(code='q042-0_s026-0', id=6011)

	q042-0_s026-0 - 2021-04-29 14:32:57 - 2021-04-29 14:43:07
		lens: '28 TM' (Unit/2021-04-29 13:29:49)
	Restored data on slate q042-0_s026-0 for column lens
	Slate(code='q083-0_s001-5', id=6396)

	q083-0_s001-5 - 2021-04-21 16:06:04 - 2021-04-22 12:58:04
		lens: '20 TM' (Morten.S/2021-04-22 12:54:24)
	Restored data on slate q083-0_s001-5 for column lens
	Slate(code='q086-0_s003-3', id=6399)

	q086-0_s003-3 - 2021-04-19 16:48:58 - 2021-04-20 08:56:36
		lens: '35 Q2' (Unit/2021-04-19 16:56:39)
	Restored data on slate q086-0_s003-3 for column lens

	"""

def result_lighting_camera():
	"""
	q002-0_s002-0 - 'lighting_camera' >> 'Morten'
	q018-0_s045-0 - 'lighting_camera' >> 'Morten'
	q024-0_s010-0 - 'lighting_camera' >> 'Niels'
	q024-0_s012-0 - 'lighting_camera' >> 'Niels'
	q026-0_s014-0 - 'lighting_camera' >> 'Niels'
	q026-0_s018-0 - 'lighting_camera' >> 'Niels'
	q026-0_s025-0 - 'lighting_camera' >> 'Niels'
	q031-0_s001-0 - 'lighting_camera' >> 'Lars'
	q037-0_s001-0 - 'lighting_camera' >> 'Niels'
	q037-0_s002-0 - 'lighting_camera' >> 'Niels'
	q042-0_s002-0 - 'lighting_camera' >> 'Niels'
	q042-0_s003-0 - 'lighting_camera' >> 'Niels'
	q042-0_s006-0b - 'lighting_camera' >> 'Niels'
	q042-0_s006-0 - 'lighting_camera' >> 'Niels'
	q042-0_s013-0 - 'lighting_camera' >> 'Niels'
	q042-0_s026-0 - 'lighting_camera' >> 'Niels'
	q042-0_s034-0 - 'lighting_camera' >> 'Niels'
	q042-0_s036-0 - 'lighting_camera' >> 'Niels'
	q042-0_s046-0 - 'lighting_camera' >> 'Niels'
	q042-0_s048-0 - 'lighting_camera' >> 'Niels'
	q042-0_s051-0 - 'lighting_camera' >> 'Niels'
	q042-0_s053-0 - 'lighting_camera' >> 'Niels'
	q043-0_s021-0 - 'lighting_camera' >> 'Niels'
	q044-0_s001-0 - 'lighting_camera' >> 'Niels'
	q044-0_s004-0 - 'lighting_camera' >> 'Niels'
	q044-0_s005-0 - 'lighting_camera' >> 'Niels'
	q044-0_s015-0 - 'lighting_camera' >> 'Niels'
	q047-0_s006-0 - 'lighting_camera' >> 'Lars'
	q049-0_s003-0 - 'lighting_camera' >> 'Niels'
	q049-0_s005-0 - 'lighting_camera' >> 'Niels'
	q049-0_s006-0 - 'lighting_camera' >> 'Niels'
	q049-0_s009-0 - 'lighting_camera' >> 'Niels'
	q053-0_s002-0 - 'lighting_camera' >> 'Niels'
	q054-0_s001-0 - 'lighting_camera' >> 'Niels'
	q054-0_s006-0 - 'lighting_camera' >> 'Niels'
	q054-0_s014-0 - 'lighting_camera' >> 'Niels'
	q055-0_s002-0 - 'lighting_camera' >> 'Niels'
	q066-0_s004-0 - 'lighting_camera' >> 'Morten'
	q066-0_s005-0 - 'lighting_camera' >> 'Morten'
	q069-0_s004-0 - 'lighting_camera' >> 'Niels'
	q070-0_s001-0 - 'lighting_camera' >> 'Niels'
	q071-0_s001-0 - 'lighting_camera' >> 'Morten'
	q072-0_s012-0 - 'lighting_camera' >> 'Morten'
	q072-0_s013-0 - 'lighting_camera' >> 'Morten'
	q072-0_s015-0 - 'lighting_camera' >> 'Morten'
	q072-0_s017-0 - 'lighting_camera' >> 'Morten'
	q072-0_s018-0 - 'lighting_camera' >> 'Morten'
	q072-0_s019-0 - 'lighting_camera' >> 'Morten'
	q074-0_s011-0 - 'lighting_camera' >> 'Niels'
	q074-0_s014-0 - 'lighting_camera' >> 'Morten'
	q074-0_s017-0 - 'lighting_camera' >> 'Niels'
	q074-0_s020-0 - 'lighting_camera' >> 'Niels'
	q076-0_s004-0 - 'lighting_camera' >> 'Niels'
	q076-0_s007-0 - 'lighting_camera' >> 'Morten'
	q076-0_s008-0 - 'lighting_camera' >> 'Morten'
	q078-0_s003-0 - 'lighting_camera' >> 'Niels'
	q079-0_s001-0 - 'lighting_camera' >> 'Morten'
	q079-0_s005-0 - 'lighting_camera' >> 'Niels'
	q079-0_s008-0 - 'lighting_camera' >> 'Morten'
	q079-0_s011-0 - 'lighting_camera' >> 'Niels'
	q079-0_s018-0 - 'lighting_camera' >> 'Morten'
	q080-0_s002-0 - 'lighting_camera' >> 'Niels'
	q080-0_s005-0 - 'lighting_camera' >> 'Morten'
	q080-0_s006-0 - 'lighting_camera' >> 'Morten'
	q080-0_s007-0 - 'lighting_camera' >> 'Morten'
	q080-0_s009-0 - 'lighting_camera' >> 'Morten'
	q080-0_s010-0 - 'lighting_camera' >> 'Morten'
	q080-0_s011-0 - 'lighting_camera' >> 'Morten'
	q080-0_s012-0 - 'lighting_camera' >> 'Morten'
	q080-0_s014-0 - 'lighting_camera' >> 'Morten'
	q080-0_s016-0 - 'lighting_camera' >> 'Morten'
	q083-0_s010-0 - 'lighting_camera' >> 'Morten'
	q083-0_s014-0 - 'lighting_camera' >> 'Morten'
	q083-0_s026-0 - 'lighting_camera' >> 'Morten'
	q037-0_s001-3 - 'lighting_camera' >> 'Niels'
	q037-0_s001-7 - 'lighting_camera' >> 'Niels'
	q053-0_s002-3 - 'lighting_camera' >> 'Niels'
	q018-0_s039-7 - 'lighting_camera' >> 'Morten'
	q069-0_s001-2 - 'lighting_camera' >> 'Niels'
	q069-0_s001-4 - 'lighting_camera' >> 'Niels'
	q071-0_s007-0 - 'lighting_camera' >> 'Morten'
	q071-0_s008-0 - 'lighting_camera' >> 'Morten'
	q073-0_s007-0 - 'lighting_camera' >> 'Morten'
	q073-0_s009-0 - 'lighting_camera' >> 'Niels'
	q073-0_s010-0 - 'lighting_camera' >> 'Niels'
	q074-0_s016-7 - 'lighting_camera' >> 'Niels'
	q074-0_s020-7 - 'lighting_camera' >> 'Niels'
	q075-0_s000-5 - 'lighting_camera' >> 'Morten'
	q076-0_s005-3 - 'lighting_camera' >> 'Morten'
	q076-0_s005-8 - 'lighting_camera' >> 'Morten'
	q077-0_s001-2 - 'lighting_camera' >> 'Morten'
	q077-0_s001-8 - 'lighting_camera' >> 'Morten'
	q078-0_s005-3 - 'lighting_camera' >> 'Niels'
	q078-0_s008-4 - 'lighting_camera' >> 'Niels'
	q078-0_s008-6 - 'lighting_camera' >> 'Morten'
	q079-0_s006-3 - 'lighting_camera' >> 'Niels'
	q079-0_s007-3 - 'lighting_camera' >> 'Niels'
	q079-0_s007-7 - 'lighting_camera' >> 'Niels'
	q079-0_s008-2 - 'lighting_camera' >> 'Niels'
	q079-0_s008-3 - 'lighting_camera' >> 'Morten'
	q080-0_s002-3 - 'lighting_camera' >> 'Niels'
	q080-0_s002-7 - 'lighting_camera' >> 'Niels'
	q080-0_s011-3 - 'lighting_camera' >> 'Morten'
	q080-0_s017-5 - 'lighting_camera' >> 'Morten'
	q083-0_s001-5 - 'lighting_camera' >> 'Morten'
	q086-0_s003-3 - 'lighting_camera' >> 'Morten'
	q086-0_s003-5 - 'lighting_camera' >> 'Morten'
	q049-0_s009-5 - 'lighting_camera' >> 'Niels'
	q072-0_s021-3 - 'lighting_camera' >> 'Morten'
	q053-0_s000-6 - 'lighting_camera' >> 'Niels'
	q074-0_s012-2 - 'lighting_camera' >> 'Niels'
	q076-0_s004-7 - 'lighting_camera' >> 'Morten'
	q076-0_s008-7 - 'lighting_camera' >> 'Morten'
	q080-0_s020-5 - 'lighting_camera' >> 'Morten'
	q079-0_s009-2 - 'lighting_camera' >> 'Morten'
	q079-0_s009-8 - 'lighting_camera' >> 'Morten'
	q079-0_s007-1 - 'lighting_camera' >> 'Niels'
	q079-0_s012-3 - 'lighting_camera' >> 'Morten'
	q080-0_s008-5 - 'lighting_camera' >> 'Morten'
	q069-0_s003-5b - 'lighting_camera' >> 'Niels'
	q055-0_s002-0b - 'lighting_camera' >> 'Niels'
	q054-0_s016-0b - 'lighting_camera' >> 'Niels'
	q080-0_s017-0b - 'lighting_camera' >> 'Morten'
	q009-0_s001-0b - 'lighting_camera' >> 'Morten'
"""
def resut_lens__new_wins():
	"""
	q009-0_s001-0 - lens: old_value='' >> new_value='14 CM'
	q024-0_s010-0 - lens: old_value='' >> new_value='24 LT'
	q024-0_s011-0 - lens: old_value='' >> new_value='14 BG'
	q024-0_s012-0 - lens: old_value='' >> new_value='14 BG'
	q037-0_s003-0 - lens: old_value='' >> new_value='28 TM'
	q042-0_s003-0 - lens: old_value='' >> new_value='35 TM'
	q042-0_s051-0 - lens: old_value='' >> new_value='35 TM'
	q080-0_s012-0b - lens: old_value='' >> new_value='35 Q2'
	q044-0_s015-0 - lens: old_value='' >> new_value='24 CM'
	q049-0_s001-0 - lens: old_value='' >> new_value='18 BG'
	q049-0_s003-0 - lens: old_value='' >> new_value='14 BG'
	q049-0_s004-0 - lens: old_value='' >> new_value='28 TM'
	q049-0_s006-0 - lens: old_value='' >> new_value='18 NG'
	q049-0_s007-0 - lens: old_value='' >> new_value='24 CM'
	q053-0_s001-0 - lens: old_value='' >> new_value='18 LT'
	q053-0_s002-0 - lens: old_value='' >> new_value='24 CM'
	q055-0_s003-0 - lens: old_value='' >> new_value='18 LT'
	q066-0_s004-0 - lens: old_value='' >> new_value='18 CM'
	q066-0_s005-0 - lens: old_value='' >> new_value='14 CM'
	q069-0_s005-0 - lens: old_value='' >> new_value='24 CM'
	q071-0_s003-0 - lens: old_value='' >> new_value='14 CM'
	q072-0_s007-0 - lens: old_value='' >> new_value='14 CM'
	q072-0_s008-0 - lens: old_value='' >> new_value='18 CM'
	q072-0_s011-0 - lens: old_value='' >> new_value='35 Q2'
	q072-0_s012-0 - lens: old_value='' >> new_value='35 Q2'
	q072-0_s013-0 - lens: old_value='' >> new_value='24 Q'
	q072-0_s016-0 - lens: old_value='' >> new_value='24 Q'
	q072-0_s017-0 - lens: old_value='' >> new_value='14 CM'
	q072-0_s018-0 - lens: old_value='' >> new_value='35 Q2'
	q072-0_s019-0 - lens: old_value='' >> new_value='35 Q2'
	q075-0_s001-0 - lens: old_value='' >> new_value='55 S25'
	q076-0_s008-0 - lens: old_value='' >> new_value='24 Q'
	q077-0_s001-0 - lens: old_value='' >> new_value='18 BG'
	q077-0_s002-0 - lens: old_value='' >> new_value='24 TM'
	q077-0_s004-0 - lens: old_value='' >> new_value='20 TM'
	q078-0_s005-0 - lens: old_value='' >> new_value='14 CM'
	q078-0_s006-0 - lens: old_value='' >> new_value='18 CM'
	q078-0_s008-0 - lens: old_value='' >> new_value='14 CM'
	q079-0_s001-0 - lens: old_value='' >> new_value='24 Q'
	q079-0_s008-0 - lens: old_value='' >> new_value='24 Q'
	q079-0_s011-0 - lens: old_value='' >> new_value='35 S14'
	q079-0_s012-0 - lens: old_value='' >> new_value='35 Q2'
	q080-0_s005-0 - lens: old_value='' >> new_value='35 Q2'
	q080-0_s006-0 - lens: old_value='' >> new_value='14 BG'
	q080-0_s008-0 - lens: old_value='' >> new_value='24 Q'
	q080-0_s009-0 - lens: old_value='' >> new_value='18 CM'
	q080-0_s011-0 - lens: old_value='' >> new_value='28 CM'
	q080-0_s012-0 - lens: old_value='' >> new_value='35 Q2'
	q080-0_s014-0 - lens: old_value='' >> new_value='18 CM'
	q080-0_s015-0 - lens: old_value='' >> new_value='35 Q2'
	q080-0_s016-0 - lens: old_value='' >> new_value='35 Q2'
	q083-0_s008-0 - lens: old_value='' >> new_value='24 Q'
	q083-0_s014-0 - lens: old_value='' >> new_value='24 Q'
	q083-0_s026-0 - lens: old_value='' >> new_value='24 Q'
	q086-0_s002-0 - lens: old_value='' >> new_value='18 CM'
	q089-0_s005-0 - lens: old_value='' >> new_value='35 Q2'
	q092-0_s003-0 - lens: old_value='' >> new_value='18 CM'
	q092-0_s035-0 - lens: old_value='' >> new_value='28 TM'
	q037-0_s000-5 - lens: old_value='' >> new_value='55 TM'
	q037-0_s001-5 - lens: old_value='' >> new_value='18 BG'
	q037-0_s002-3 - lens: old_value='' >> new_value='24 CM'
	q037-0_s002-7 - lens: old_value='' >> new_value='35 Q1'
	q053-0_s000-3 - lens: old_value='' >> new_value='55 TM'
	q049-0_s012-0 - lens: old_value='' >> new_value='35 S14'
	q071-0_s008-0 - lens: old_value='' >> new_value='24 Q'
	q073-0_s007-0 - lens: old_value='' >> new_value='14 CM'
	q074-0_s016-7 - lens: old_value='' >> new_value='28 TM'
	q074-0_s018-5 - lens: old_value='' >> new_value='24 Q'
	q074-0_s020-3 - lens: old_value='' >> new_value='14 BG'
	q076-0_s005-4 - lens: old_value='' >> new_value='35 Q2'
	q077-0_s000-2 - lens: old_value='' >> new_value='55 S25'
	q077-0_s000-4 - lens: old_value='' >> new_value='18 BG'
	q077-0_s000-6 - lens: old_value='' >> new_value='35 Q1'
	q077-0_s001-2 - lens: old_value='' >> new_value='35 Q1'
	q077-0_s001-7 - lens: old_value='' >> new_value='24 TM'
	q077-0_s001-8 - lens: old_value='' >> new_value='55 S25'
	q078-0_s005-3 - lens: old_value='' >> new_value='28 TM'
	q078-0_s005-7 - lens: old_value='' >> new_value='35 Q2'
	q078-0_s008-6 - lens: old_value='' >> new_value='18 CM'
	q079-0_s006-3 - lens: old_value='' >> new_value='35 S14'
	q079-0_s006-7 - lens: old_value='' >> new_value='24 Q'
	q079-0_s007-3 - lens: old_value='' >> new_value='35 S14'
	q079-0_s007-5 - lens: old_value='' >> new_value='24 Q'
	q079-0_s007-7 - lens: old_value='' >> new_value='35 S14'
	q080-0_s002-3 - lens: old_value='' >> new_value='28 CM'
	q080-0_s011-3 - lens: old_value='' >> new_value='24 Q'
	q083-0_s008-5 - lens: old_value='' >> new_value='18 CM'
	q083-0_s015-5 - lens: old_value='' >> new_value='35 Q2'
	q049-0_s009-5 - lens: old_value='' >> new_value='14 BG'
	q072-0_s021-3 - lens: old_value='' >> new_value='24 Q'
	q046-0_s001-5 - lens: old_value='' >> new_value='20 TM'
	q002-5_s010-0 - lens: old_value='' >> new_value='14 CM'
	q037-0_s000-8 - lens: old_value='' >> new_value='45 TM'
	q037-0_s003-5 - lens: old_value='' >> new_value='24 CM'
	q071-0_s000-3 - lens: old_value='' >> new_value='24 TM'
	q071-0_s000-5 - lens: old_value='' >> new_value='18 BG'
	q072-0_s020-7 - lens: old_value='' >> new_value='24 Q'
	q076-0_s004-9 - lens: old_value='' >> new_value='24 Q'
	q078-0_s008-9 - lens: old_value='' >> new_value='35 Q2'
	q079-0_s009-3 - lens: old_value='' >> new_value='35 Q2'
	q079-0_s009-4 - lens: old_value='' >> new_value='24 Q'
	q079-0_s009-8 - lens: old_value='' >> new_value='24 Q'
	q079-0_s007-1 - lens: old_value='' >> new_value='14 BG'
	q095-0_s006-0 - lens: old_value='' >> new_value='24 TM'
	q076-0_s004-7-B - lens: old_value='' >> new_value='14 CM'
	q054-0_s016-0b - lens: old_value='' >> new_value='20 TM'
	q080-0_s015-0b - lens: old_value='' >> new_value='35 Q2'
	Checked 131 slates
	Slate(code='q072-0_s007-0', id=6144)

	q072-0_s007-0 - 2021-05-10 15:31:22 - 2021-05-10 15:41:21
		lens: '14 CM' (Unit/2021-05-10 15:46:10)
	Restored data on slate q072-0_s007-0 for column lens
	Slate(code='q072-0_s008-0', id=6145)

	q072-0_s008-0 - 2021-05-11 10:17:48 - 2021-05-11 10:45:56
		lens: '18 CM' (Unit/2021-05-11 10:49:15)
	Restored data on slate q072-0_s008-0 for column lens
	Slate(code='q072-0_s011-0', id=6147)

	q072-0_s011-0 - 2021-05-11 11:02:16 - 2021-05-11 11:08:23
		lens: '35 Q2' (Unit/2021-05-11 11:06:50)
	Restored data on slate q072-0_s011-0 for column lens
	Slate(code='q072-0_s012-0', id=6148)

	q072-0_s012-0 - 2021-05-11 12:57:13 - 2021-05-11 13:05:59
		lens: '35 Q2' (Unit/2021-05-11 13:08:06)
	Restored data on slate q072-0_s012-0 for column lens
	Slate(code='q072-0_s013-0', id=6149)

	q072-0_s013-0 - 2021-05-11 11:42:20 - 2021-05-11 12:07:03
		lens: '24 Q' (Unit/2021-05-11 12:13:40)
	Restored data on slate q072-0_s013-0 for column lens
	Slate(code='q072-0_s016-0', id=6152)

	q072-0_s016-0 - 2021-05-10 14:34:02 - 2021-05-10 14:44:47
		lens: '24 Q' (Unit/2021-05-10 14:53:02)
	Restored data on slate q072-0_s016-0 for column lens
	Slate(code='q072-0_s017-0', id=6153)

	q072-0_s017-0 - 2021-05-10 13:54:05 - 2021-05-10 14:09:49
		lens: '14 CM' (Unit/2021-05-10 14:11:33)
	Restored data on slate q072-0_s017-0 for column lens
	Slate(code='q072-0_s018-0', id=6154)

	q072-0_s018-0 - 2021-05-11 12:45:41 - 2021-05-11 12:50:00
		lens: '35 Q2' (Unit/2021-05-11 12:52:04)
	Restored data on slate q072-0_s018-0 for column lens
	Slate(code='q072-0_s019-0', id=6155)

	q072-0_s019-0 - 2021-05-11 11:14:30 - 2021-05-11 11:23:35
		lens: '35 Q2' (Unit/2021-05-11 11:22:57)
	Restored data on slate q072-0_s019-0 for column lens
	Slate(code='q075-0_s001-0', id=6165)

	q075-0_s001-0 - 2021-04-21 11:38:46 - 2021-04-21 12:11:21
		lens: '55 S25' (Unit/2021-04-21 11:56:31)
	Restored data on slate q075-0_s001-0 for column lens
	Slate(code='q076-0_s008-0', id=6173)

	q076-0_s008-0 - 2021-05-06 11:14:17 - 2021-05-06 11:45:07
		lens: '24 Q' (Unit/2021-05-06 11:09:02)
	Restored data on slate q076-0_s008-0 for column lens
	Slate(code='q077-0_s001-0', id=6174)

	q077-0_s001-0 - 2021-04-22 11:44:40 - 2021-04-22 13:50:28
		lens: '18 BG' (Unit/2021-04-22 11:10:04)
	Restored data on slate q077-0_s001-0 for column lens
	Slate(code='q077-0_s002-0', id=6175)

	q077-0_s002-0 - 2021-04-21 15:07:57 - 2021-04-21 15:43:18
		lens: '24 TM' (Unit/2021-04-21 15:46:09)
	Restored data on slate q077-0_s002-0 for column lens
	Slate(code='q077-0_s004-0', id=6177)

	q077-0_s004-0 - 2021-04-19 16:56:37 - 2021-04-20 11:57:39
		lens: '20 TM' (Unit/2021-04-20 11:24:17)
	Restored data on slate q077-0_s004-0 for column lens
	Slate(code='q078-0_s005-0', id=6182)

	q078-0_s005-0 - 2021-04-27 16:17:22 - 2021-04-27 17:37:43
		lens: '14 CM' (Unit/2021-04-27 15:28:08)
	Restored data on slate q078-0_s005-0 for column lens
	Slate(code='q078-0_s006-0', id=6183)

	q078-0_s006-0 - 2021-04-30 13:26:27 - 2021-04-30 14:25:10
		lens: '18 CM' (Unit/2021-04-30 14:33:34)
	Restored data on slate q078-0_s006-0 for column lens
	Slate(code='q078-0_s008-0', id=6184)

	q078-0_s008-0 - 2021-04-30 10:48:46 - 2021-04-30 11:06:14
		lens: '14 CM' (Morten.S/2021-04-30 09:13:26)
	Restored data on slate q078-0_s008-0 for column lens
	Slate(code='q079-0_s001-0', id=6186)

	q079-0_s001-0 - 2021-05-06 13:23:27 - 2021-05-06 14:17:41
		lens: '24 Q' (Unit/2021-05-06 14:21:27)
	Restored data on slate q079-0_s001-0 for column lens
	Slate(code='q079-0_s008-0', id=6192)

	q079-0_s008-0 - 2021-05-03 11:35:29 - 2021-05-03 11:53:23
		lens: '24 Q' (Unit/2021-05-03 11:54:34)
	Restored data on slate q079-0_s008-0 for column lens
	Slate(code='q079-0_s011-0', id=6194)

	q079-0_s011-0 - 2021-04-24 12:06:46 - 2021-04-24 12:28:53
		lens: '35 S14' (Niels/2021-04-24 12:32:46)
	Restored data on slate q079-0_s011-0 for column lens
	Slate(code='q079-0_s012-0', id=6195)

	q079-0_s012-0 - 2021-05-03 13:07:59 - 2021-05-03 14:03:45
		lens: '35 Q2' (Unit/2021-05-03 14:05:47)
	Restored data on slate q079-0_s012-0 for column lens
	Slate(code='q080-0_s005-0', id=6204)

	q080-0_s005-0 - 2021-04-26 16:13:06 - 2021-04-26 16:27:27
		lens: '35 Q2' (Unit/2021-04-26 16:28:10)
	Restored data on slate q080-0_s005-0 for column lens
	Slate(code='q080-0_s006-0', id=6205)

	q080-0_s006-0 - 2021-04-28 14:55:27 - 2021-04-28 19:47:54
		lens: '14 BG' (Unit/2021-04-28 17:23:56)
	Restored data on slate q080-0_s006-0 for column lens
	Slate(code='q080-0_s008-0', id=6207)

	q080-0_s008-0 - 2021-05-06 15:49:43 - 2021-05-06 15:56:09
		lens: '24 Q' (Unit/2021-05-06 15:58:16)
	Restored data on slate q080-0_s008-0 for column lens
	Slate(code='q080-0_s009-0', id=6208)

	q080-0_s009-0 - 2021-04-26 11:44:07 - 2021-04-26 12:04:11
		lens: '18 CM' (Unit/2021-04-26 12:04:40)
	Restored data on slate q080-0_s009-0 for column lens
	Slate(code='q080-0_s011-0', id=6210)

	q080-0_s011-0 - 2021-04-24 16:31:35 - 2021-04-24 16:43:40
		lens: '28 CM' (Unit/2021-04-24 16:35:16)
	Restored data on slate q080-0_s011-0 for column lens
	Slate(code='q080-0_s012-0', id=6211)

	q080-0_s012-0 - 2021-04-26 15:28:30 - 2021-04-26 15:38:18
		lens: '35 Q2' (Unit/2021-04-26 15:40:53)
	Restored data on slate q080-0_s012-0 for column lens
	Slate(code='q080-0_s014-0', id=6213)

	q080-0_s014-0 - 2021-04-24 09:54:52 - 2021-04-24 10:13:27
		lens: '18 CM' (Unit/2021-04-23 17:13:00)
	Restored data on slate q080-0_s014-0 for column lens
	Slate(code='q080-0_s015-0', id=6214)

	q080-0_s015-0 - 2021-04-26 10:16:47 - 2021-04-26 10:22:27
		lens: '35 Q2' (Unit/2021-04-26 10:24:31)
	Restored data on slate q080-0_s015-0 for column lens
	Slate(code='q080-0_s016-0', id=6215)

	q080-0_s016-0 - 2021-04-24 13:48:12 - 2021-04-24 14:33:49
		lens: '35 Q2' (Unit/2021-04-24 14:53:20)
	Restored data on slate q080-0_s016-0 for column lens
	Slate(code='q083-0_s008-0', id=6224)

	q083-0_s008-0 - 2021-04-20 17:59:12 - 2021-04-20 19:32:54
		lens: '24 Q' (Unit/2021-04-21 10:16:12)
	Restored data on slate q083-0_s008-0 for column lens
	Slate(code='q083-0_s014-0', id=6230)

	q083-0_s014-0 - 2021-04-22 14:14:01 - 2021-04-22 14:43:44
		lens: '24 Q' (Morten.S/2021-04-22 14:31:32)
	Restored data on slate q083-0_s014-0 for column lens
	Slate(code='q083-0_s026-0', id=6233)

	q083-0_s026-0 - 2021-04-22 15:46:36 - 2021-04-22 16:12:12
		lens: '24 Q' (Morten.S/2021-04-22 16:13:44)
	Restored data on slate q083-0_s026-0 for column lens
	Slate(code='q086-0_s002-0', id=6235)

	q086-0_s002-0 - 2021-04-19 09:13:21 - 2021-04-19 12:00:52
		lens: '18 CM' (Unit/2021-04-20 09:19:03)
	Restored data on slate q086-0_s002-0 for column lens
	Slate(code='q089-0_s005-0', id=6241)

	q089-0_s005-0 - 2021-04-19 14:35:30 - 2021-04-19 14:52:47
		lens: '35 Q2' (Unit/2021-04-19 14:15:14)
	Restored data on slate q089-0_s005-0 for column lens
	Slate(code='q092-0_s003-0', id=6246)

	q092-0_s003-0 - None - None
		lens: '18 CM' (Unit/2021-05-20 16:08:13)
	Restored data on slate q092-0_s003-0 for column lens
	Slate(code='q092-0_s035-0', id=6252)

	q092-0_s035-0 - 2021-04-13 16:45:55 - 2021-04-13 17:02:49
		lens: '28 TM' (Lars/2021-05-23 09:33:22)
	Restored data on slate q092-0_s035-0 for column lens
	Slate(code='q095-0_s006-0', id=6590)

	q095-0_s006-0 - 2021-04-21 16:03:36 - 2021-04-21 16:40:21
		lens: '24 TM' (Unit/2021-04-21 16:45:26)
	Restored data on slate q095-0_s006-0 for column lens
	Slate(code='q076-0_s004-7-B', id=6591)

	q076-0_s004-7-B - 2021-04-27 14:50:35 - 2021-04-27 15:09:08
		lens: '14 CM' (Unit/2021-04-27 14:33:27)
	Restored data on slate q076-0_s004-7-B for column lens
	Slate(code='q037-0_s000-5', id=6281)

	q037-0_s000-5 - 2021-05-20 14:42:48 - 2021-05-20 15:21:00
		lens: '55 TM' (Lars/2021-05-20 16:47:08)
	Restored data on slate q037-0_s000-5 for column lens
	Slate(code='q037-0_s001-5', id=6284)

	q037-0_s001-5 - 2021-05-12 09:47:09 - 2021-05-12 11:43:20
		lens: '18 BG' (Unit/2021-05-12 11:45:32)
	Restored data on slate q037-0_s001-5 for column lens
	Slate(code='q037-0_s002-3', id=6286)

	q037-0_s002-3 - 2021-05-18 09:40:56 - 2021-05-18 10:09:12
		lens: '24 CM' (Unit/2021-05-18 10:29:57)
	Restored data on slate q037-0_s002-3 for column lens
	Slate(code='q037-0_s002-7', id=6288)

	q037-0_s002-7 - 2021-05-19 15:17:24 - 2021-05-19 16:47:39
		lens: '35 Q1' (Unit/2021-05-19 16:36:39)
	Restored data on slate q037-0_s002-7 for column lens
	Slate(code='q053-0_s000-3', id=6299)

	q053-0_s000-3 - 2021-05-12 15:30:21 - 2021-05-12 15:42:41
		lens: '55 TM' (Unit/2021-05-12 15:43:59)
	Restored data on slate q053-0_s000-3 for column lens
	Slate(code='q049-0_s012-0', id=6309)

	q049-0_s012-0 - 2021-05-12 14:26:12 - 2021-05-12 14:33:25
		lens: '35 S14' (Unit/2021-05-12 16:20:20)
	Restored data on slate q049-0_s012-0 for column lens
	Slate(code='q071-0_s008-0', id=6334)

	q071-0_s008-0 - 2021-05-07 14:45:20 - 2021-05-07 14:52:58
		lens: '24 Q' (Morten.S/2021-05-07 14:58:51)
	Restored data on slate q071-0_s008-0 for column lens
	Slate(code='q073-0_s007-0', id=6339)

	q073-0_s007-0 - 2021-04-27 11:12:45 - 2021-04-27 11:32:07
		lens: '14 CM' (Unit/2021-04-27 11:29:03)
	Restored data on slate q073-0_s007-0 for column lens
	Slate(code='q074-0_s016-7', id=6348)

	q074-0_s016-7 - 2021-04-23 15:30:30 - 2021-04-23 16:07:17
		lens: '28 TM' (Niels/2021-04-23 15:47:55)
	Restored data on slate q074-0_s016-7 for column lens
	Slate(code='q074-0_s018-5', id=6349)

	q074-0_s018-5 - 2021-05-04 15:22:26 - 2021-05-04 15:32:30
		lens: '24 Q' (Unit/2021-05-04 15:34:47)
	Restored data on slate q074-0_s018-5 for column lens
	Slate(code='q074-0_s020-3', id=6350)

	q074-0_s020-3 - 2021-04-23 11:58:46 - 2021-04-23 12:05:09
		lens: '14 BG' (Niels/2021-04-23 12:08:37)
	Restored data on slate q074-0_s020-3 for column lens
	Slate(code='q076-0_s005-4', id=6362)

	q076-0_s005-4 - 2021-05-04 12:40:34 - 2021-05-04 12:53:53
		lens: '35 Q2' (Unit/2021-05-04 12:06:37)
	Restored data on slate q076-0_s005-4 for column lens
	Slate(code='q077-0_s000-2', id=6367)

	q077-0_s000-2 - 2021-04-24 10:50:15 - 2021-04-24 11:18:36
		lens: '55 S25' (Unit/2021-04-24 11:20:19)
	Restored data on slate q077-0_s000-2 for column lens
	Slate(code='q077-0_s000-4', id=6368)

	q077-0_s000-4 - 2021-04-16 16:34:37 - 2021-04-19 10:38:56
		lens: '18 BG' (Unit/2021-04-20 12:38:28)
	Restored data on slate q077-0_s000-4 for column lens
	Slate(code='q077-0_s000-6', id=6369)

	q077-0_s000-6 - 2021-04-19 11:19:47 - 2021-04-19 11:49:58
		lens: '35 Q1' (Unit/2021-04-20 12:40:01)
	Restored data on slate q077-0_s000-6 for column lens
	Slate(code='q077-0_s001-2', id=6371)

	q077-0_s001-2 - 2021-04-22 16:14:12 - 2021-04-22 16:41:55
		lens: '35 Q1' (Unit/2021-04-22 16:37:38)
	Restored data on slate q077-0_s001-2 for column lens
	Slate(code='q077-0_s001-7', id=6375)

	q077-0_s001-7 - 2021-04-24 14:48:59 - 2021-04-24 15:02:38
		lens: '24 TM' (Unit/2021-04-24 15:08:13)
	Restored data on slate q077-0_s001-7 for column lens
	Slate(code='q077-0_s001-8', id=6376)

	q077-0_s001-8 - 2021-04-24 15:24:25 - 2021-04-24 15:32:02
		lens: '55 S25' (Unit/2021-04-24 15:26:17)
	Restored data on slate q077-0_s001-8 for column lens
	Slate(code='q078-0_s005-3', id=6377)

	q078-0_s005-3 - 2021-04-22 16:01:25 - 2021-04-22 16:02:51
		lens: '28 TM' (Lars/2021-05-23 11:52:04)
	Restored data on slate q078-0_s005-3 for column lens
	Slate(code='q078-0_s005-7', id=6378)

	q078-0_s005-7 - 2021-05-04 14:18:09 - 2021-05-04 14:40:49
		lens: '35 Q2' (Unit/2021-05-04 14:29:58)
	Restored data on slate q078-0_s005-7 for column lens
	Slate(code='q078-0_s008-6', id=6380)

	q078-0_s008-6 - 2021-04-30 11:58:47 - 2021-04-30 12:10:29
		lens: '18 CM' (Unit/2021-04-30 12:17:13)
	Restored data on slate q078-0_s008-6 for column lens
	Slate(code='q079-0_s006-3', id=6382)

	q079-0_s006-3 - 2021-04-23 16:31:06 - 2021-04-23 16:43:09
		lens: '35 S14' (Niels/2021-04-24 11:17:55)
	Restored data on slate q079-0_s006-3 for column lens
	Slate(code='q079-0_s006-7', id=6383)

	q079-0_s006-7 - 2021-04-29 17:28:24 - 2021-04-29 17:33:49
		lens: '24 Q' (Morten.S/2021-04-29 17:34:12)
	Restored data on slate q079-0_s006-7 for column lens
	Slate(code='q079-0_s007-3', id=6384)

	q079-0_s007-3 - 2021-04-24 11:01:13 - 2021-04-24 16:06:21
		lens: '35 S14' (Niels/2021-04-24 16:08:09)
	Restored data on slate q079-0_s007-3 for column lens
	Slate(code='q079-0_s007-5', id=6385)

	q079-0_s007-5 - 2021-05-06 17:07:29 - 2021-05-06 17:15:51
		lens: '24 Q' (Unit/2021-05-06 17:18:43)
	Restored data on slate q079-0_s007-5 for column lens
	Slate(code='q079-0_s007-7', id=6386)

	q079-0_s007-7 - 2021-04-24 11:21:51 - 2021-04-24 11:58:13
		lens: '35 S14' (Niels/2021-04-24 12:32:51)
	Restored data on slate q079-0_s007-7 for column lens
	Slate(code='q080-0_s002-3', id=6391)

	q080-0_s002-3 - 2021-04-27 09:10:43 - 2021-04-27 10:36:07
		lens: '28 CM' (Unit/2021-04-27 09:52:54)
	Restored data on slate q080-0_s002-3 for column lens
	Slate(code='q080-0_s011-3', id=6393)

	q080-0_s011-3 - 2021-05-06 16:29:34 - 2021-05-06 16:39:40
		lens: '24 Q' (Unit/2021-05-06 16:41:50)
	Restored data on slate q080-0_s011-3 for column lens
	Slate(code='q083-0_s008-5', id=6397)

	q083-0_s008-5 - 2021-04-20 12:17:49 - 2021-04-20 12:34:06
		lens: '18 CM' (Unit/2021-04-20 12:38:18)
	Restored data on slate q083-0_s008-5 for column lens
	Slate(code='q083-0_s015-5', id=6398)

	q083-0_s015-5 - 2021-04-22 15:25:29 - 2021-04-22 15:31:24
		lens: '35 Q2' (Morten.S/2021-04-22 15:32:22)
	Restored data on slate q083-0_s015-5 for column lens
	Slate(code='q009-0_s001-0', id=5889)

	q009-0_s001-0 - 2021-05-12 17:27:10 - 2021-05-13 10:03:05
		lens: '14 CM' (Martina/2021-05-19 16:15:15)
	Restored data on slate q009-0_s001-0 for column lens
	Slate(code='q049-0_s009-5', id=6402)

	q049-0_s009-5 - 2021-05-06 12:53:13 - 2021-05-07 09:18:25
		lens: '14 BG' (Lars/2021-05-24 12:29:08)
	Restored data on slate q049-0_s009-5 for column lens
	Slate(code='q072-0_s021-3', id=6403)

	q072-0_s021-3 - 2021-05-07 16:20:02 - 2021-05-07 16:34:39
		lens: '24 Q' (Morten.S/2021-05-07 16:35:43)
	Restored data on slate q072-0_s021-3 for column lens
	Slate(code='q046-0_s001-5', id=6406)

	q046-0_s001-5 - 2021-05-20 11:32:06 - 2021-05-20 12:54:12
		lens: '20 TM' (Unit/2021-05-20 12:51:02)
	Restored data on slate q046-0_s001-5 for column lens
	Slate(code='q002-5_s010-0', id=6413)

	q002-5_s010-0 - 2021-05-20 10:59:47 - 2021-05-20 14:21:29
		lens: '14 CM' (Unit/2021-05-20 14:13:47)
	Restored data on slate q002-5_s010-0 for column lens
	Slate(code='q024-0_s010-0', id=5921)

	q024-0_s010-0 - 2021-04-19 16:14:49 - None
		lens: '24 LT' (Jo/2021-04-20 12:45:51)
	Restored data on slate q024-0_s010-0 for column lens
	Slate(code='q024-0_s011-0', id=5922)

	q024-0_s011-0 - 2021-04-20 13:51:33 - 2021-04-20 14:25:43
		lens: '14 BG' (Unit/2021-04-20 14:36:07)
	Restored data on slate q024-0_s011-0 for column lens
	Slate(code='q024-0_s012-0', id=5923)

	q024-0_s012-0 - 2021-04-20 15:29:29 - 2021-04-21 15:56:09
		lens: '14 BG' (Unit/2021-04-20 15:44:02)
	Restored data on slate q024-0_s012-0 for column lens
	Slate(code='q037-0_s000-8', id=6438)

	q037-0_s000-8 - 2021-05-20 15:47:28 - 2021-05-20 16:43:31
		lens: '45 TM' (Unit/2021-05-20 16:07:30)
	Restored data on slate q037-0_s000-8 for column lens
	Slate(code='q037-0_s003-5', id=6440)

	q037-0_s003-5 - 2021-05-19 15:54:23 - 2021-05-19 16:32:33
		lens: '24 CM' (Unit/2021-05-19 16:35:03)
	Restored data on slate q037-0_s003-5 for column lens
	Slate(code='q071-0_s000-3', id=6453)

	q071-0_s000-3 - 2021-04-24 12:00:56 - 2021-04-24 12:26:41
		lens: '24 TM' (Unit/2021-04-24 12:06:54)
	Restored data on slate q071-0_s000-3 for column lens
	Slate(code='q071-0_s000-5', id=6454)

	q071-0_s000-5 - 2021-04-21 13:33:47 - 2021-04-21 13:46:14
		lens: '18 BG' (Unit/2021-04-21 13:47:43)
	Restored data on slate q071-0_s000-5 for column lens
	Slate(code='q072-0_s020-7', id=6458)

	q072-0_s020-7 - 2021-05-07 16:54:02 - 2021-05-07 17:01:13
		lens: '24 Q' (Morten.S/2021-05-07 17:04:02)
	Restored data on slate q072-0_s020-7 for column lens
	Slate(code='q076-0_s004-9', id=6462)

	q076-0_s004-9 - 2021-05-04 11:03:25 - 2021-05-04 11:29:24
		lens: '24 Q' (Morten.S/2021-05-04 10:34:37)
	Restored data on slate q076-0_s004-9 for column lens
	Slate(code='q078-0_s008-9', id=6467)

	q078-0_s008-9 - 2021-05-04 16:18:55 - 2021-05-04 16:23:47
		lens: '35 Q2' (Unit/2021-05-04 16:50:42)
	Restored data on slate q078-0_s008-9 for column lens
	Slate(code='q079-0_s009-3', id=6476)

	q079-0_s009-3 - 2021-05-03 12:28:59 - 2021-05-03 12:34:31
		lens: '35 Q2' (Unit/2021-05-03 12:22:53)
	Restored data on slate q079-0_s009-3 for column lens
	Slate(code='q079-0_s009-4', id=6477)

	q079-0_s009-4 - 2021-04-30 16:23:32 - 2021-04-30 16:26:58
		lens: '24 Q' (Unit/2021-04-30 16:28:55)
	Restored data on slate q079-0_s009-4 for column lens
	Slate(code='q079-0_s009-8', id=6480)

	q079-0_s009-8 - 2021-04-30 15:51:52 - 2021-04-30 16:09:48
		lens: '24 Q' (Unit/2021-04-30 16:15:39)
	Restored data on slate q079-0_s009-8 for column lens
	Slate(code='q037-0_s003-0', id=5983)

	q037-0_s003-0 - 2021-05-21 11:03:19 - 2021-05-21 12:31:50
		lens: '28 TM' (Lars/2021-05-21 12:18:07)
	Restored data on slate q037-0_s003-0 for column lens
	Slate(code='q042-0_s003-0', id=5989)

	q042-0_s003-0 - 2021-05-03 12:12:19 - 2021-05-03 12:30:59
		lens: '35 TM' (Unit/2021-05-03 12:31:41)
	Restored data on slate q042-0_s003-0 for column lens
	Slate(code='q042-0_s051-0', id=6030)

	q042-0_s051-0 - 2021-05-03 14:21:38 - 2021-05-03 15:04:05
		lens: '35 TM' (Unit/2021-05-03 15:07:40)
	Restored data on slate q042-0_s051-0 for column lens
	Slate(code='q079-0_s007-1', id=6547)

	q079-0_s007-1 - 2021-04-26 09:41:18 - 2021-04-26 10:41:39
		lens: '14 BG' (Niels/2021-04-26 10:47:59)
	Restored data on slate q079-0_s007-1 for column lens
	Slate(code='q044-0_s015-0', id=6058)

	q044-0_s015-0 - 2021-05-07 15:32:10 - 2021-05-07 15:49:25
		lens: '24 CM' (Unit/2021-05-07 15:50:37)
	Restored data on slate q044-0_s015-0 for column lens
	Slate(code='q049-0_s001-0', id=6076)

	q049-0_s001-0 - 2021-05-11 14:44:06 - 2021-05-11 15:50:37
		lens: '18 BG' (Unit/2021-05-11 15:45:29)
	Restored data on slate q049-0_s001-0 for column lens
	Slate(code='q049-0_s003-0', id=6078)

	q049-0_s003-0 - 2021-05-10 13:35:40 - 2021-05-10 15:50:13
		lens: '14 BG' (Unit/2021-05-11 10:28:15)
	Restored data on slate q049-0_s003-0 for column lens
	Slate(code='q049-0_s004-0', id=6079)

	q049-0_s004-0 - 2021-05-18 13:53:45 - 2021-05-18 14:31:47
		lens: '28 TM' (Lars/2021-05-19 18:36:16)
	Restored data on slate q049-0_s004-0 for column lens
	Slate(code='q049-0_s006-0', id=6081)

	q049-0_s006-0 - 2021-05-12 12:03:12 - 2021-05-12 13:43:04
		lens: '18 NG' (Unit/2021-05-12 13:45:11)
	Restored data on slate q049-0_s006-0 for column lens
	Slate(code='q049-0_s007-0', id=6082)

	q049-0_s007-0 - 2021-05-12 09:43:08 - 2021-05-12 11:01:47
		lens: '24 CM' (Unit/2021-05-12 11:04:56)
	Restored data on slate q049-0_s007-0 for column lens
	Slate(code='q053-0_s001-0', id=6087)

	q053-0_s001-0 - 2021-05-13 11:28:39 - 2021-05-13 12:46:49
		lens: '18 LT' (Unit/2021-05-13 12:45:33)
	Restored data on slate q053-0_s001-0 for column lens
	Slate(code='q053-0_s002-0', id=6088)

	q053-0_s002-0 - 2021-05-13 13:58:43 - 2021-05-13 14:40:06
		lens: '24 CM' (Lars/2021-05-23 17:57:28)
	Restored data on slate q053-0_s002-0 for column lens
	Slate(code='q054-0_s016-0b', id=6602)

	q054-0_s016-0b - 2021-05-11 10:23:34 - 2021-05-11 10:27:50
		lens: '20 TM' (Unit/2021-05-11 09:46:46)
	Restored data on slate q054-0_s016-0b for column lens
	Slate(code='q080-0_s012-0b', id=6603)

	q080-0_s012-0b - 2021-05-12 10:25:02 - 2021-05-12 10:31:15
		lens: '35 Q2' (Unit/2021-05-12 10:34:17)
	Restored data on slate q080-0_s012-0b for column lens
	Slate(code='q080-0_s015-0b', id=6604)

	q080-0_s015-0b - 2021-05-12 09:29:05 - 2021-05-12 09:37:17
		lens: '35 Q2' (Unit/2021-05-12 09:40:02)
	Restored data on slate q080-0_s015-0b for column lens
	Slate(code='q055-0_s003-0', id=6097)

	q055-0_s003-0 - 2021-05-06 16:16:52 - 2021-05-06 16:34:04
		lens: '18 LT' (Lars/2021-05-23 16:50:35)
	Restored data on slate q055-0_s003-0 for column lens
	Slate(code='q066-0_s004-0', id=6128)

	q066-0_s004-0 - 2021-05-18 16:01:11 - 2021-05-18 16:28:34
		lens: '18 CM' (Unit/2021-05-18 16:17:35)
	Restored data on slate q066-0_s004-0 for column lens
	Slate(code='q066-0_s005-0', id=6129)

	q066-0_s005-0 - 2021-05-19 11:03:45 - None
		lens: '14 CM' (Jo/2021-05-24 14:08:47)
	Restored data on slate q066-0_s005-0 for column lens
	Slate(code='q069-0_s005-0', id=6136)

	q069-0_s005-0 - 2021-04-21 12:07:34 - 2021-04-21 14:27:50
		lens: '24 CM' (Lars/2021-05-23 13:42:31)
	Restored data on slate q069-0_s005-0 for column lens
	Slate(code='q071-0_s003-0', id=6140)

	q071-0_s003-0 - 2021-05-07 14:05:30 - 2021-05-07 14:11:16
		lens: '14 CM' (Morten.S/2021-05-07 11:33:44)
	Restored data on slate q071-0_s003-0 for column lens

	"""

def restore_camera__new_wins():
	"""
	q009-0_s001-0 - camera: old_value='' >> new_value='37'
	q024-0_s011-0 - camera: old_value='' >> new_value='32'
	q030-0_s007-0 - camera: old_value='' >> new_value='35'
	q042-0_s026-0 - camera: old_value='' >> new_value='32'
	q044-0_s001-0 - camera: old_value='' >> new_value='31'
	q044-0_s002-0 - camera: old_value='' >> new_value='32'
	q080-0_s012-0b - camera: old_value='' >> new_value='36'
	q049-0_s001-0 - camera: old_value='' >> new_value='31'
	q049-0_s002-0 - camera: old_value='' >> new_value='31'
	q049-0_s004-0 - camera: old_value='' >> new_value='32'
	q049-0_s006-0 - camera: old_value='' >> new_value='32'
	q049-0_s007-0 - camera: old_value='' >> new_value='32'
	q053-0_s001-0 - camera: old_value='' >> new_value='31'
	q053-0_s002-0 - camera: old_value='' >> new_value='31'
	q056-0_s001-0 - camera: old_value='' >> new_value='31'
	q060-0_s001-0 - camera: old_value='' >> new_value='31'
	q066-0_s005-0 - camera: old_value='' >> new_value='37'
	q069-0_s005-0 - camera: old_value='' >> new_value='32'
	q071-0_s002-0 - camera: old_value='' >> new_value='31'
	q071-0_s003-0 - camera: old_value='' >> new_value='37'
	q071-0_s005-0 - camera: old_value='' >> new_value='37'
	q072-0_s007-0 - camera: old_value='' >> new_value='37'
	q072-0_s008-0 - camera: old_value='' >> new_value='37'
	q072-0_s011-0 - camera: old_value='' >> new_value='37'
	q072-0_s012-0 - camera: old_value='' >> new_value='31'
	q072-0_s016-0 - camera: old_value='' >> new_value='37'
	q075-0_s001-0 - camera: old_value='' >> new_value='35'
	q076-0_s008-0 - camera: old_value='' >> new_value='37'
	q077-0_s001-0 - camera: old_value='' >> new_value='35'
	q077-0_s002-0 - camera: old_value='' >> new_value='35'
	q077-0_s004-0 - camera: old_value='' >> new_value='35'
	q078-0_s005-0 - camera: old_value='' >> new_value='37'
	q078-0_s006-0 - camera: old_value='' >> new_value='37'
	q078-0_s008-0 - camera: old_value='' >> new_value='37'
	q079-0_s001-0 - camera: old_value='' >> new_value='37'
	q079-0_s011-0 - camera: old_value='' >> new_value='31'
	q079-0_s012-0 - camera: old_value='' >> new_value='37'
	q080-0_s006-0 - camera: old_value='' >> new_value='37'
	q080-0_s008-0 - camera: old_value='' >> new_value='37'
	q080-0_s014-0 - camera: old_value='' >> new_value='37'
	q080-0_s015-0 - camera: old_value='' >> new_value='37'
	q080-0_s016-0 - camera: old_value='' >> new_value='37'
	q080-0_s019-0 - camera: old_value='' >> new_value='37'
	q083-0_s008-0 - camera: old_value='' >> new_value='37'
	q086-0_s002-0 - camera: old_value='' >> new_value='37'
	q089-0_s005-0 - camera: old_value='' >> new_value='37'
	q092-0_s003-0 - camera: old_value='' >> new_value='31'
	q037-0_s000-5 - camera: old_value='' >> new_value='37'
	q037-0_s001-5 - camera: old_value='' >> new_value='31'
	q037-0_s002-3 - camera: old_value='' >> new_value='31'
	q037-0_s002-5 - camera: old_value='' >> new_value='32'
	q037-0_s002-7 - camera: old_value='' >> new_value='32'
	q053-0_s000-3 - camera: old_value='' >> new_value='31'
	q049-0_s012-0 - camera: old_value='' >> new_value='32'
	q007-0_s006-7 - camera: old_value='' >> new_value='31'
	q073-0_s007-0 - camera: old_value='' >> new_value='37'
	q074-0_s018-5 - camera: old_value='' >> new_value='37'
	q074-0_s020-3 - camera: old_value='' >> new_value='31'
	q076-0_s005-3 - camera: old_value='' >> new_value='37'
	q076-0_s005-4 - camera: old_value='' >> new_value='37'
	q077-0_s000-2 - camera: old_value='' >> new_value='35'
	q077-0_s000-4 - camera: old_value='' >> new_value='35'
	q077-0_s000-6 - camera: old_value='' >> new_value='35'
	q077-0_s001-7 - camera: old_value='' >> new_value='35'
	q078-0_s005-3 - camera: old_value='' >> new_value='31'
	q078-0_s005-7 - camera: old_value='' >> new_value='37'
	q079-0_s006-7 - camera: old_value='' >> new_value='37'
	q079-0_s007-3 - camera: old_value='' >> new_value='31'
	q079-0_s007-5 - camera: old_value='' >> new_value='37'
	q079-0_s007-7 - camera: old_value='' >> new_value='31'
	q083-0_s008-5 - camera: old_value='' >> new_value='37'
	q083-0_s015-5 - camera: old_value='' >> new_value='37'
	q046-0_s001-5 - camera: old_value='' >> new_value='37'
	q002-5_s010-0 - camera: old_value='' >> new_value='31'
	q037-0_s000-8 - camera: old_value='' >> new_value='37'
	q037-0_s003-5 - camera: old_value='' >> new_value='32'
	q071-0_s000-3 - camera: old_value='' >> new_value='35'
	q071-0_s000-5 - camera: old_value='' >> new_value='35'
	q071-0_s000-7 - camera: old_value='' >> new_value='35'
	q072-0_s020-7 - camera: old_value='' >> new_value='37'
	q076-0_s004-9 - camera: old_value='' >> new_value='37'
	q078-0_s008-9 - camera: old_value='' >> new_value='37'
	q080-0_s020-5 - camera: old_value='' >> new_value='37'
	q079-0_s009-3 - camera: old_value='' >> new_value='37'
	q079-0_s009-4 - camera: old_value='' >> new_value='37'
	q079-0_s009-5 - camera: old_value='' >> new_value='31'
	q079-0_s007-1 - camera: old_value='' >> new_value='31'
	q095-0_s006-0 - camera: old_value='' >> new_value='35'
	q042-0_s004-0 - camera: old_value='' >> new_value='32'
	q080-0_s015-0b - camera: old_value='' >> new_value='36'
	q060-0_s001-0b - camera: old_value='' >> new_value='31'
	Checked 107 slates
	Slate(code='q072-0_s007-0', id=6144)

	q072-0_s007-0 - 2021-05-10 15:31:22 - 2021-05-10 15:41:21
		camera: '37' (Unit/2021-05-10 14:51:45)
	Restored data on slate q072-0_s007-0 for column camera
	Slate(code='q072-0_s008-0', id=6145)

	q072-0_s008-0 - 2021-05-11 10:17:48 - 2021-05-11 10:45:56
		camera: '37' (Unit/2021-05-11 10:49:22)
	Restored data on slate q072-0_s008-0 for column camera
	Slate(code='q072-0_s011-0', id=6147)

	q072-0_s011-0 - 2021-05-11 11:02:16 - 2021-05-11 11:08:23
		camera: '37' (Unit/2021-05-11 10:51:50)
	Restored data on slate q072-0_s011-0 for column camera
	Slate(code='q072-0_s012-0', id=6148)

	q072-0_s012-0 - 2021-05-11 12:57:13 - 2021-05-11 13:05:59
		camera: '31' (Unit/2021-05-11 13:08:10)
	Restored data on slate q072-0_s012-0 for column camera
	Slate(code='q072-0_s016-0', id=6152)

	q072-0_s016-0 - 2021-05-10 14:34:02 - 2021-05-10 14:44:47
		camera: '37' (Unit/2021-05-10 12:04:35)
	Restored data on slate q072-0_s016-0 for column camera
	Slate(code='q075-0_s001-0', id=6165)

	q075-0_s001-0 - 2021-04-21 11:38:46 - 2021-04-21 12:11:21
		camera: '35' (Unit/2021-04-21 10:57:40)
	Restored data on slate q075-0_s001-0 for column camera
	Slate(code='q076-0_s008-0', id=6173)

	q076-0_s008-0 - 2021-05-06 11:14:17 - 2021-05-06 11:45:07
		camera: '37' (Unit/2021-05-06 11:09:07)
	Restored data on slate q076-0_s008-0 for column camera
	Slate(code='q077-0_s001-0', id=6174)

	q077-0_s001-0 - 2021-04-22 11:44:40 - 2021-04-22 13:50:28
		camera: '35' (Unit/2021-04-22 11:10:09)
	Restored data on slate q077-0_s001-0 for column camera
	Slate(code='q077-0_s002-0', id=6175)

	q077-0_s002-0 - 2021-04-21 15:07:57 - 2021-04-21 15:43:18
		camera: '35' (Unit/2021-04-21 15:46:12)
	Restored data on slate q077-0_s002-0 for column camera
	Slate(code='q077-0_s004-0', id=6177)

	q077-0_s004-0 - 2021-04-19 16:56:37 - 2021-04-20 11:57:39
		camera: '35' (Unit/2021-04-20 11:24:22)
	Restored data on slate q077-0_s004-0 for column camera
	Slate(code='q078-0_s005-0', id=6182)

	q078-0_s005-0 - 2021-04-27 16:17:22 - 2021-04-27 17:37:43
		camera: '37' (Unit/2021-04-27 15:28:13)
	Restored data on slate q078-0_s005-0 for column camera
	Slate(code='q078-0_s006-0', id=6183)

	q078-0_s006-0 - 2021-04-30 13:26:27 - 2021-04-30 14:25:10
		camera: '37' (Unit/2021-04-30 12:29:36)
	Restored data on slate q078-0_s006-0 for column camera
	Slate(code='q078-0_s008-0', id=6184)

	q078-0_s008-0 - 2021-04-30 10:48:46 - 2021-04-30 11:06:14
		camera: '37' (Unit/2021-04-23 15:20:05)
	Restored data on slate q078-0_s008-0 for column camera
	Slate(code='q079-0_s001-0', id=6186)

	q079-0_s001-0 - 2021-05-06 13:23:27 - 2021-05-06 14:17:41
		camera: '37' (Unit/2021-05-03 14:46:55)
	Restored data on slate q079-0_s001-0 for column camera
	Slate(code='q079-0_s011-0', id=6194)

	q079-0_s011-0 - 2021-04-24 12:06:46 - 2021-04-24 12:28:53
		camera: '31' (Niels/2021-04-24 12:32:37)
	Restored data on slate q079-0_s011-0 for column camera
	Slate(code='q079-0_s012-0', id=6195)

	q079-0_s012-0 - 2021-05-03 13:07:59 - 2021-05-03 14:03:45
		camera: '37' (Unit/2021-05-03 14:06:02)
	Restored data on slate q079-0_s012-0 for column camera
	Slate(code='q080-0_s006-0', id=6205)

	q080-0_s006-0 - 2021-04-28 14:55:27 - 2021-04-28 19:47:54
		camera: '37' (Unit/2021-04-28 17:24:01)
	Restored data on slate q080-0_s006-0 for column camera
	Slate(code='q080-0_s008-0', id=6207)

	q080-0_s008-0 - 2021-05-06 15:49:43 - 2021-05-06 15:56:09
		camera: '37' (Unit/2021-05-06 15:58:46)
	Restored data on slate q080-0_s008-0 for column camera
	Slate(code='q080-0_s014-0', id=6213)

	q080-0_s014-0 - 2021-04-24 09:54:52 - 2021-04-24 10:13:27
		camera: '37' (Unit/2021-04-23 16:13:46)
	Restored data on slate q080-0_s014-0 for column camera
	Slate(code='q080-0_s015-0', id=6214)

	q080-0_s015-0 - 2021-04-26 10:16:47 - 2021-04-26 10:22:27
		camera: '37' (Unit/2021-04-24 16:45:58)
	Restored data on slate q080-0_s015-0 for column camera
	Slate(code='q080-0_s016-0', id=6215)

	q080-0_s016-0 - 2021-04-24 13:48:12 - 2021-04-24 14:33:49
		camera: '37' (Unit/2021-04-24 14:53:31)
	Restored data on slate q080-0_s016-0 for column camera
	Slate(code='q080-0_s019-0', id=6218)

	q080-0_s019-0 - None - None
		camera: '37' (Unit/2021-04-24 14:50:23)
	Restored data on slate q080-0_s019-0 for column camera
	Slate(code='q083-0_s008-0', id=6224)

	q083-0_s008-0 - 2021-04-20 17:59:12 - 2021-04-20 19:32:54
		camera: '37' (Unit/2021-04-21 10:16:20)
	Restored data on slate q083-0_s008-0 for column camera
	Slate(code='q086-0_s002-0', id=6235)

	q086-0_s002-0 - 2021-04-19 09:13:21 - 2021-04-19 12:00:52
		camera: '37' (Unit/2021-04-20 09:19:09)
	Restored data on slate q086-0_s002-0 for column camera
	Slate(code='q089-0_s005-0', id=6241)

	q089-0_s005-0 - 2021-04-19 14:35:30 - 2021-04-19 14:52:47
		camera: '37' (Unit/2021-04-19 14:15:20)
	Restored data on slate q089-0_s005-0 for column camera
	Slate(code='q092-0_s003-0', id=6246)

	q092-0_s003-0 - None - None
		camera: '31' (Unit/2021-05-20 16:08:18)
	Restored data on slate q092-0_s003-0 for column camera
	Slate(code='q037-0_s000-5', id=6281)

	q037-0_s000-5 - 2021-05-20 14:42:48 - 2021-05-20 15:21:00
		camera: '37' (Lars/2021-05-20 16:46:32)
	Restored data on slate q037-0_s000-5 for column camera
	Slate(code='q037-0_s001-5', id=6284)

	q037-0_s001-5 - 2021-05-12 09:47:09 - 2021-05-12 11:43:20
		camera: '31' (Unit/2021-05-12 09:44:22)
	Restored data on slate q037-0_s001-5 for column camera
	Slate(code='q037-0_s002-3', id=6286)

	q037-0_s002-3 - 2021-05-18 09:40:56 - 2021-05-18 10:09:12
		camera: '31' (Unit/2021-05-18 10:30:02)
	Restored data on slate q037-0_s002-3 for column camera
	Slate(code='q037-0_s002-5', id=6287)

	q037-0_s002-5 - 2021-05-19 12:15:12 - 2021-05-19 14:04:29
		camera: '32' (Unit/2021-05-19 14:30:35)
	Restored data on slate q037-0_s002-5 for column camera
	Slate(code='q037-0_s002-7', id=6288)

	q037-0_s002-7 - 2021-05-19 15:17:24 - 2021-05-19 16:47:39
		camera: '32' (Unit/2021-05-19 16:36:50)
	Restored data on slate q037-0_s002-7 for column camera
	Slate(code='q053-0_s000-3', id=6299)

	q053-0_s000-3 - 2021-05-12 15:30:21 - 2021-05-12 15:42:41
		camera: '31' (Unit/2021-05-12 15:43:45)
	Restored data on slate q053-0_s000-3 for column camera
	Slate(code='q049-0_s012-0', id=6309)

	q049-0_s012-0 - 2021-05-12 14:26:12 - 2021-05-12 14:33:25
		camera: '32' (Unit/2021-05-12 16:20:25)
	Restored data on slate q049-0_s012-0 for column camera
	Slate(code='q007-0_s006-7', id=6316)

	q007-0_s006-7 - 2021-05-21 09:54:51 - 2021-05-21 10:20:18
		camera: '31' (Unit/2021-05-21 10:21:48)
	Restored data on slate q007-0_s006-7 for column camera
	Slate(code='q073-0_s007-0', id=6339)

	q073-0_s007-0 - 2021-04-27 11:12:45 - 2021-04-27 11:32:07
		camera: '37' (Unit/2021-04-27 11:29:08)
	Restored data on slate q073-0_s007-0 for column camera
	Slate(code='q074-0_s018-5', id=6349)

	q074-0_s018-5 - 2021-05-04 15:22:26 - 2021-05-04 15:32:30
		camera: '37' (Unit/2021-05-04 14:47:03)
	Restored data on slate q074-0_s018-5 for column camera
	Slate(code='q074-0_s020-3', id=6350)

	q074-0_s020-3 - 2021-04-23 11:58:46 - 2021-04-23 12:05:09
		camera: '31' (Lars/2021-05-23 12:02:04)
	Restored data on slate q074-0_s020-3 for column camera
	Slate(code='q076-0_s005-3', id=6361)

	q076-0_s005-3 - 2021-05-04 11:48:58 - 2021-05-04 11:58:12
		camera: '37' (Morten.S/2021-05-04 11:59:46)
	Restored data on slate q076-0_s005-3 for column camera
	Slate(code='q076-0_s005-4', id=6362)

	q076-0_s005-4 - 2021-05-04 12:40:34 - 2021-05-04 12:53:53
		camera: '37' (Unit/2021-05-04 12:06:42)
	Restored data on slate q076-0_s005-4 for column camera
	Slate(code='q077-0_s000-2', id=6367)

	q077-0_s000-2 - 2021-04-24 10:50:15 - 2021-04-24 11:18:36
		camera: '35' (Unit/2021-04-24 11:20:23)
	Restored data on slate q077-0_s000-2 for column camera
	Slate(code='q077-0_s000-4', id=6368)

	q077-0_s000-4 - 2021-04-16 16:34:37 - 2021-04-19 10:38:56
		camera: '35' (Unit/2021-04-20 12:38:32)
	Restored data on slate q077-0_s000-4 for column camera
	Slate(code='q077-0_s000-6', id=6369)

	q077-0_s000-6 - 2021-04-19 11:19:47 - 2021-04-19 11:49:58
		camera: '35' (Unit/2021-04-20 12:40:05)
	Restored data on slate q077-0_s000-6 for column camera
	Slate(code='q077-0_s001-7', id=6375)

	q077-0_s001-7 - 2021-04-24 14:48:59 - 2021-04-24 15:02:38
		camera: '35' (Unit/2021-04-24 15:08:18)
	Restored data on slate q077-0_s001-7 for column camera
	Slate(code='q078-0_s005-3', id=6377)

	q078-0_s005-3 - 2021-04-22 16:01:25 - 2021-04-22 16:02:51
		camera: '31' (Unit/2021-04-22 15:32:21)
	Restored data on slate q078-0_s005-3 for column camera
	Slate(code='q078-0_s005-7', id=6378)

	q078-0_s005-7 - 2021-05-04 14:18:09 - 2021-05-04 14:40:49
		camera: '37' (Unit/2021-05-04 14:30:04)
	Restored data on slate q078-0_s005-7 for column camera
	Slate(code='q060-0_s001-0b', id=6610)

	q060-0_s001-0b - 2021-05-19 14:16:02 - None
		camera: '31' (Unit/2021-05-20 09:13:59)
	Restored data on slate q060-0_s001-0b for column camera
	Slate(code='q079-0_s006-7', id=6383)

	q079-0_s006-7 - 2021-04-29 17:28:24 - 2021-04-29 17:33:49
		camera: '37' (Morten.S/2021-04-29 17:34:17)
	Restored data on slate q079-0_s006-7 for column camera
	Slate(code='q079-0_s007-3', id=6384)

	q079-0_s007-3 - 2021-04-24 11:01:13 - 2021-04-24 16:06:21
		camera: '31' (Niels/2021-04-24 16:08:15)
	Restored data on slate q079-0_s007-3 for column camera
	Slate(code='q079-0_s007-5', id=6385)

	q079-0_s007-5 - 2021-05-06 17:07:29 - 2021-05-06 17:15:51
		camera: '37' (Unit/2021-05-06 17:18:48)
	Restored data on slate q079-0_s007-5 for column camera
	Slate(code='q079-0_s007-7', id=6386)

	q079-0_s007-7 - 2021-04-24 11:21:51 - 2021-04-24 11:58:13
		camera: '31' (Niels/2021-04-24 12:32:42)
	Restored data on slate q079-0_s007-7 for column camera
	Slate(code='q083-0_s008-5', id=6397)

	q083-0_s008-5 - 2021-04-20 12:17:49 - 2021-04-20 12:34:06
		camera: '37' (Unit/2021-04-20 12:38:24)
	Restored data on slate q083-0_s008-5 for column camera
	Slate(code='q083-0_s015-5', id=6398)

	q083-0_s015-5 - 2021-04-22 15:25:29 - 2021-04-22 15:31:24
		camera: '37' (Morten.S/2021-04-22 14:49:11)
	Restored data on slate q083-0_s015-5 for column camera
	Slate(code='q009-0_s001-0', id=5889)

	q009-0_s001-0 - 2021-05-12 17:27:10 - 2021-05-13 10:03:05
		camera: '37' (Martina/2021-05-19 16:15:21)
	Restored data on slate q009-0_s001-0 for column camera
	Slate(code='q046-0_s001-5', id=6406)

	q046-0_s001-5 - 2021-05-20 11:32:06 - 2021-05-20 12:54:12
		camera: '37' (Unit/2021-05-20 12:50:50)
	Restored data on slate q046-0_s001-5 for column camera
	Slate(code='q002-5_s010-0', id=6413)

	q002-5_s010-0 - 2021-05-20 10:59:47 - 2021-05-20 14:21:29
		camera: '31' (Unit/2021-05-20 14:13:51)
	Restored data on slate q002-5_s010-0 for column camera
	Slate(code='q024-0_s011-0', id=5922)

	q024-0_s011-0 - 2021-04-20 13:51:33 - 2021-04-20 14:25:43
		camera: '32' (Unit/2021-04-20 14:36:11)
	Restored data on slate q024-0_s011-0 for column camera
	Slate(code='q037-0_s000-8', id=6438)

	q037-0_s000-8 - 2021-05-20 15:47:28 - 2021-05-20 16:43:31
		camera: '37' (Unit/2021-05-20 16:07:47)
	Restored data on slate q037-0_s000-8 for column camera
	Slate(code='q037-0_s003-5', id=6440)

	q037-0_s003-5 - 2021-05-19 15:54:23 - 2021-05-19 16:32:33
		camera: '32' (Unit/2021-05-19 15:47:03)
	Restored data on slate q037-0_s003-5 for column camera
	Slate(code='q071-0_s000-3', id=6453)

	q071-0_s000-3 - 2021-04-24 12:00:56 - 2021-04-24 12:26:41
		camera: '35' (Unit/2021-04-24 12:06:58)
	Restored data on slate q071-0_s000-3 for column camera
	Slate(code='q071-0_s000-5', id=6454)

	q071-0_s000-5 - 2021-04-21 13:33:47 - 2021-04-21 13:46:14
		camera: '35' (Unit/2021-04-21 13:47:46)
	Restored data on slate q071-0_s000-5 for column camera
	Slate(code='q071-0_s000-7', id=6455)

	q071-0_s000-7 - 2021-04-24 13:47:50 - 2021-04-24 14:00:00
		camera: '35' (Unit/2021-04-24 12:35:23)
	Restored data on slate q071-0_s000-7 for column camera
	Slate(code='q072-0_s020-7', id=6458)

	q072-0_s020-7 - 2021-05-07 16:54:02 - 2021-05-07 17:01:13
		camera: '37' (Morten.S/2021-05-07 16:37:38)
	Restored data on slate q072-0_s020-7 for column camera
	Slate(code='q076-0_s004-9', id=6462)

	q076-0_s004-9 - 2021-05-04 11:03:25 - 2021-05-04 11:29:24
		camera: '37' (Morten.S/2021-05-04 10:37:00)
	Restored data on slate q076-0_s004-9 for column camera
	Slate(code='q030-0_s007-0', id=5953)

	q030-0_s007-0 - 2021-04-27 09:21:13 - 2021-04-27 13:08:08
		camera: '35' (Unit/2021-04-27 13:00:47)
	Restored data on slate q030-0_s007-0 for column camera
	Slate(code='q078-0_s008-9', id=6467)

	q078-0_s008-9 - 2021-05-04 16:18:55 - 2021-05-04 16:23:47
		camera: '37' (Unit/2021-05-04 15:40:18)
	Restored data on slate q078-0_s008-9 for column camera
	Slate(code='q080-0_s020-5', id=6468)

	q080-0_s020-5 - 2021-04-24 11:09:29 - 2021-04-24 11:27:22
		camera: '37' (Jo/2021-05-24 16:13:31)
	Restored data on slate q080-0_s020-5 for column camera
	Slate(code='q079-0_s009-3', id=6476)

	q079-0_s009-3 - 2021-05-03 12:28:59 - 2021-05-03 12:34:31
		camera: '37' (Unit/2021-05-03 12:22:59)
	Restored data on slate q079-0_s009-3 for column camera
	Slate(code='q079-0_s009-4', id=6477)

	q079-0_s009-4 - 2021-04-30 16:23:32 - 2021-04-30 16:26:58
		camera: '37' (Unit/2021-04-30 16:29:00)
	Restored data on slate q079-0_s009-4 for column camera
	Slate(code='q079-0_s009-5', id=6478)

	q079-0_s009-5 - 2021-04-24 15:12:50 - None
		camera: '31' (Niels/2021-04-24 14:49:07)
	Restored data on slate q079-0_s009-5 for column camera
	Slate(code='q042-0_s026-0', id=6011)

	q042-0_s026-0 - 2021-04-29 14:32:57 - 2021-04-29 14:43:07
		camera: '32' (Unit/2021-04-29 13:30:01)
	Restored data on slate q042-0_s026-0 for column camera
	Slate(code='q079-0_s007-1', id=6547)

	q079-0_s007-1 - 2021-04-26 09:41:18 - 2021-04-26 10:41:39
		camera: '31' (Niels/2021-04-26 10:48:06)
	Restored data on slate q079-0_s007-1 for column camera
	Slate(code='q044-0_s001-0', id=6046)

	q044-0_s001-0 - 2021-05-11 10:55:15 - 2021-05-11 11:29:59
		camera: '31' (Unit/2021-05-11 11:02:43)
	Restored data on slate q044-0_s001-0 for column camera
	Slate(code='q044-0_s002-0', id=6047)

	q044-0_s002-0 - 2021-05-18 10:43:42 - 2021-05-18 10:57:00
		camera: '32' (Unit/2021-05-18 11:08:38)
	Restored data on slate q044-0_s002-0 for column camera
	Slate(code='q049-0_s001-0', id=6076)

	q049-0_s001-0 - 2021-05-11 14:44:06 - 2021-05-11 15:50:37
		camera: '31' (Unit/2021-05-11 13:59:16)
	Restored data on slate q049-0_s001-0 for column camera
	Slate(code='q049-0_s002-0', id=6077)

	q049-0_s002-0 - 2021-05-11 16:36:06 - 2021-05-11 16:57:35
		camera: '31' (Unit/2021-05-11 16:03:43)
	Restored data on slate q049-0_s002-0 for column camera
	Slate(code='q095-0_s006-0', id=6590)

	q095-0_s006-0 - 2021-04-21 16:03:36 - 2021-04-21 16:40:21
		camera: '35' (Unit/2021-04-21 15:55:20)
	Restored data on slate q095-0_s006-0 for column camera
	Slate(code='q049-0_s004-0', id=6079)

	q049-0_s004-0 - 2021-05-18 13:53:45 - 2021-05-18 14:31:47
		camera: '32' (Lars/2021-05-19 18:35:56)
	Restored data on slate q049-0_s004-0 for column camera
	Slate(code='q042-0_s004-0', id=6592)

	q042-0_s004-0 - 2021-04-29 12:39:19 - 2021-04-29 12:59:37
		camera: '32' (Lars/2021-04-29 12:55:59)
	Restored data on slate q042-0_s004-0 for column camera
	Slate(code='q049-0_s006-0', id=6081)

	q049-0_s006-0 - 2021-05-12 12:03:12 - 2021-05-12 13:43:04
		camera: '32' (Unit/2021-05-12 13:44:59)
	Restored data on slate q049-0_s006-0 for column camera
	Slate(code='q049-0_s007-0', id=6082)

	q049-0_s007-0 - 2021-05-12 09:43:08 - 2021-05-12 11:01:47
		camera: '32' (Unit/2021-05-12 09:28:02)
	Restored data on slate q049-0_s007-0 for column camera
	Slate(code='q053-0_s001-0', id=6087)

	q053-0_s001-0 - 2021-05-13 11:28:39 - 2021-05-13 12:46:49
		camera: '31' (Unit/2021-05-12 16:33:30)
	Restored data on slate q053-0_s001-0 for column camera
	Slate(code='q053-0_s002-0', id=6088)

	q053-0_s002-0 - 2021-05-13 13:58:43 - 2021-05-13 14:40:06
		camera: '31' (Unit/2021-05-13 13:54:57)
	Restored data on slate q053-0_s002-0 for column camera
	Slate(code='q080-0_s012-0b', id=6603)

	q080-0_s012-0b - 2021-05-12 10:25:02 - 2021-05-12 10:31:15
		camera: '36' (Unit/2021-05-12 10:34:27)
	Restored data on slate q080-0_s012-0b for column camera
	Slate(code='q080-0_s015-0b', id=6604)

	q080-0_s015-0b - 2021-05-12 09:29:05 - 2021-05-12 09:37:17
		camera: '36' (Unit/2021-05-12 09:40:11)
	Restored data on slate q080-0_s015-0b for column camera
	Slate(code='q056-0_s001-0', id=6098)

	q056-0_s001-0 - 2021-05-20 16:45:36 - 2021-05-20 16:50:53
		camera: '31' (Unit/2021-05-20 16:55:55)
	Restored data on slate q056-0_s001-0 for column camera
	Slate(code='q060-0_s001-0', id=6109)

	q060-0_s001-0 - 2021-05-19 10:01:15 - 2021-05-20 09:03:11
		camera: '31' (Unit/2021-05-20 09:10:20)
	Restored data on slate q060-0_s001-0 for column camera
	Slate(code='q066-0_s005-0', id=6129)

	q066-0_s005-0 - 2021-05-19 11:03:45 - None
		camera: '37' (Unit/2021-05-18 14:09:21)
	Restored data on slate q066-0_s005-0 for column camera
	Slate(code='q069-0_s005-0', id=6136)

	q069-0_s005-0 - 2021-04-21 12:07:34 - 2021-04-21 14:27:50
		camera: '32' (Lars/2021-05-23 13:42:21)
	Restored data on slate q069-0_s005-0 for column camera
	Slate(code='q071-0_s002-0', id=6139)

	q071-0_s002-0 - 2021-04-24 13:00:24 - 2021-04-24 13:47:21
		camera: '31' (Lars/2021-05-23 12:30:58)
	Restored data on slate q071-0_s002-0 for column camera
	Slate(code='q071-0_s003-0', id=6140)

	q071-0_s003-0 - 2021-05-07 14:05:30 - 2021-05-07 14:11:16
		camera: '37' (Morten.S/2021-05-07 11:33:49)
	Restored data on slate q071-0_s003-0 for column camera
	Slate(code='q071-0_s005-0', id=6142)

	q071-0_s005-0 - 2021-05-10 16:24:21 - 2021-05-10 16:34:21
		camera: '37' (Unit/2021-05-10 16:45:18)
	Restored data on slate q071-0_s005-0 for column camera
"""