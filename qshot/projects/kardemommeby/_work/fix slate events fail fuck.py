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

DRY_RUN = True

slatecols = (
	'lens',
	'lighting_camera',
	'camera_assistant',
	'rotate',
	'camera',
	'focus_dist',
	'aperture',
)

def PRINT(x):
	try:
		print(x)
	except:
		pass

def round1():
	PRINT('round1')
	slates = _sq_exe("SELECT * FROM Slate"
					 " WHERE takecount > 0"
					 " AND (lens='' OR lighting_camera='' OR camera_assistant=''"
	                 "      OR camera='' OR aperture='')"
	                 " AND retired=0")

	fails = {}
	for slate in slates:
		#query = "SELECT entity_name, attri FROM EventLog WHERE entity_type='Slate' AND attribute_name='%s'"
		#slates = _sq_exe(query)
		#for sl in slate:
		#PRINT(u'{code} ({name}) ({status})'.format(**slate))
		for col in slatecols:
			if not slate[col]:
				query = ("SELECT entity_id, old_value, new_value, user, created_at FROM EventLog"
						 " WHERE entity_type='Slate'"
						 " AND User=!'qshot'"
						 " AND attribute_name='%s'"
						 " AND entity_id=%i") % (col, slate['id'])
				events = _sq_exe(query, scoped_session=True)
				if events:
					if events[-1]['new_value'] in (None, '') and events[-1]['old_value'] not in (None, ''):
						slate_id = events[-1]['entity_id']
						fails.setdefault(slate_id, [])# {'slate': slate, 'fails': []})
						events[-1]['column'] = col
						fails[slate_id].append(events[-1])
						#PRINT(u'%s (%s) - %s = %s' % (slate['code'], slate['name'], col, events[-1]['old_value']))
	PRINT('Checked %i slates' % len(slates))

	for slate_id, fuck in fails.items():
		slate = api.resolve('Slate', slate_id, precommit=False)
		PRINT(slate)
		PRINT(u'\n{code} - {shoot_start} - {shoot_end}'.format(**slate.DATA))
		for event in fuck:
			PRINT(u"    {column}: '{old_value}' ({user}/{created_at})".format(**event))
			if not DRY_RUN:
				for entry in fuck:
					slate[event['column']] = event['old_value']
		activity_data = {
			'name': 'Restore missing Slate data',
			'code': 'restore_slatedata',
			'group': 'restore_slatedata',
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


def round2():
	PRINT('round2')
	slates = _sq_exe("SELECT * FROM Slate"
					 " WHERE takecount > 0"
						" AND User=!'qshot'"
					 " AND (lens='' OR lighting_camera='' OR camera_assistant=''"
	                 "      OR camera='' OR aperture='')"
	                 " AND retired=0")

	fails = {}
	for slate in slates:
		#query = "SELECT entity_name, attri FROM EventLog WHERE entity_type='Slate' AND attribute_name='%s'"
		#slates = _sq_exe(query)
		#for sl in slate:
		#PRINT(u'{code} ({name}) ({status})'.format(**slate))
		for col in slatecols:
			if not slate[col]:
				query = ("SELECT entity_id, old_value, new_value, user, created_at FROM EventLog"
						 " WHERE entity_type='Slate'"
						 " AND User=!'qshot'"
						 " AND attribute_name='%s'"
						 " AND entity_id=%i") % (col, slate['id'])
				events = _sq_exe(query, scoped_session=True)
				if events:
##					if events[-1]['new_value'] in (None, '') and events[-1]['old_value'] not in (None, ''):
##						slate_id = events[-1]['entity_id']
##						fails.setdefault(slate_id, [])# {'slate': slate, 'fails': []})
##						events[-1]['column'] = col
##						fails[slate_id].append(events[-1])
##						PRINT(u'%s (%s) - %s = %s' % (slate['code'], slate['name'], col, events[-1]['old_value']))
					if events[-1]['old_value'] in (None, '') and events[-1]['new_value'] not in (None, '', 'Knut', 'Baard'):
						slate_id = events[-1]['entity_id']
						fails.setdefault(slate_id, [])# {'slate': slate, 'fails': []})
						events[-1]['column'] = col
						fails[slate_id].append(events[-1])
						#PRINT(u'%s (%s) - %s = %s' % (slate['code'], slate['name'], col, events[-1]['old_value']))

	PRINT('Checked %i slates' % len(slates))
	for slate_id, fuck in fails.items():
		slate = api.resolve('Slate', slate_id, precommit=False)
		PRINT(slate)
		PRINT(u'\n{code} - {shoot_start} - {shoot_end}'.format(**slate.DATA))
		for event in fuck:
			PRINT(u"    {column}: '{new_value}' ({user}/{created_at})".format(**event))
			if not DRY_RUN:
				for entry in fuck:
					slate[event['column']] = event['new_value']
		activity_data = {
			'name': 'Restore missing Slate data',
			'code': 'restore_slatedata',
			'group': 'restore_slatedata',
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
	round2()