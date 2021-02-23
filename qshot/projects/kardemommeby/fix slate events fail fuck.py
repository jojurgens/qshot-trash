# -*- coding: utf-8 -*-
from qshot import api
from qshot.sql.model import TABLES, Activity
from qshot.sql.events import EventLog
from qshot.sql.helpers import print_query, _sq_exe

from qshot import LoggedInUser
LoggedInUser.set_user('qshot')
	
DRY_RUN = False

slatecols = (
	'lighting_camera',
	'camera_assistant',
##	'rotate',
	'camera',
	'lens',
##	'focus_dist',
	'aperture',
)
slates = _sq_exe("SELECT * FROM Slate"
				 " WHERE status NOT IN ('wtg', 'omt', 'rej', 'new', '', 'purge')"
				 " AND lens='' AND retired=0")

fails = {}
for slate in slates:
	#query = "SELECT entity_name, attri FROM EventLog WHERE entity_type='Slate' AND attribute_name='%s'"
	#slates = _sq_exe(query)
	#for sl in slate:
	print('{code} ({name})'.format(**slate))
	for col in slatecols:
		if not slate[col]:
			query = ("SELECT entity_id, old_value, new_value, user, created_at FROM EventLog"
					 " WHERE entity_type='Slate'"
					 " AND attribute_name='%s'"
					 " AND entity_id=%i") % (col, slate['id'])
			events = _sq_exe(query, scoped_session=True)
			if events:
				if events[-1]['new_value'] in (None, '') and events[-1]['old_value'] not in (None, ''):
					slate_id = events[-1]['entity_id']
					fails.setdefault(slate_id, [])# {'slate': slate, 'fails': []})
					events[-1]['column'] = col
					fails[slate_id].append(events[-1])
					print('%s (%s) - %s = %s' % (slate['code'], slate['name'], col, events[-1]['old_value']))
					
for slate_id, fuck in fails.items():
	slate = api.resolve('Slate', slate_id, precommit=False)
	print(slate)
	print('\n{code} - {shoot_start} - {shoot_end}'.format(**slate.DATA)) 
	for event in fuck:
		print(u"    {column}: '{old_value}' ({user}/{created_at})".format(**event))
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
	print(activity_data['text'])
	if not DRY_RUN:
		ac = Activity(**activity_data)
		ac.add_to_session()

if not DRY_RUN:
	Activity.commit()
# 2021-02-23
"""
q026-0_s017-0 - None - None
    lighting_camera: 'Niels' (Unknown User/2021-02-23 15:53:05)
    camera_assistant: 'Lars' (Unknown User/2021-02-23 15:53:05)
    aperture: '0' (Unknown User/2021-02-23 15:53:05)
Restored data on slate q026-0_s017-0 for columns lighting_camera, camera_assistant, aperture
Slate(code='q043-0_s004-0', id=2736)

q043-0_s004-0 - 2021-02-18 11:27:04 - None
    lighting_camera: 'Niels' (Unit/2021-02-18 10:51:51)
    camera_assistant: 'Lars' (Unit/2021-02-18 10:51:51)
    camera: '35' (Unit/2021-02-18 10:51:51)
    lens: '20 TM' (Unit/2021-02-18 10:51:51)
    aperture: '11' (Unit/2021-02-18 10:51:51)
Restored data on slate q043-0_s004-0 for columns lighting_camera, camera_assistant, camera, lens, aperture
Slate(code='q043-0_s026-5', id=3203)

q043-0_s026-5 - None - None
    lighting_camera: 'Niels' (Unknown User/2021-02-23 12:11:10)
    camera_assistant: 'Lars' (Unknown User/2021-02-23 12:11:10)
    camera: '35' (Unknown User/2021-02-23 12:11:10)
Restored data on slate q043-0_s026-5 for columns lighting_camera, camera_assistant, camera
Slate(code='q007-5_s001-9', id=3172)

q007-5_s001-9 - 2021-02-17 11:46:55 - 2021-02-17 15:03:59
    lighting_camera: 'Morten' (Unit/2021-02-17 11:42:56)
    camera_assistant: 'Hilde-Marie' (Unit/2021-02-17 11:42:56)
    camera: '36' (Unit/2021-02-17 11:42:56)
    lens: '18 CM' (Unit/2021-02-17 11:42:56)
Restored data on slate q007-5_s001-9 for columns lighting_camera, camera_assistant, camera, lens
Slate(code='q004-0_s000-3', id=2533)

q004-0_s000-3 - None - None
    lighting_camera: 'Morten' (Unit/2021-02-23 09:04:51)
    camera: '36' (Unit/2021-02-23 09:04:51)
    lens: '24 Q' (Unit/2021-02-23 09:04:51)
    aperture: '11' (Unit/2021-02-23 10:04:09)
Restored data on slate q004-0_s000-3 for columns lighting_camera, camera, lens, aperture
Slate(code='q050-0_s032-0', id=1862)

q050-0_s032-0 - 2021-02-18 13:56:42 - None
    lighting_camera: 'Morten' (Unit/2021-02-18 15:00:40)
    camera_assistant: 'Hilde-Marie' (Unit/2021-02-18 15:00:40)
    camera: '37' (Unit/2021-02-18 15:00:40)
    lens: '55 TM' (Unit/2021-02-18 15:00:40)
Restored data on slate q050-0_s032-0 for columns lighting_camera, camera_assistant, camera, lens
Slate(code='q066-0_s001-0', id=2120)

q066-0_s001-0 - None - None
    lighting_camera: 'Morten' (Unit/2021-02-23 16:20:47)
    camera_assistant: 'Hilde-Marie' (Unit/2021-02-23 16:20:47)
    camera: '37' (Unit/2021-02-23 16:20:47)
    lens: '24 TM' (Unit/2021-02-23 16:20:47)
    aperture: '11' (Unit/2021-02-23 16:20:47)
Restored data on slate q066-0_s001-0 for columns lighting_camera, camera_assistant, camera, lens, aperture
Slate(code='q027-0_s027-0', id=2634)

q027-0_s027-0 - None - None
    lighting_camera: 'Niels' (Unit/2021-02-19 15:45:57)
    camera_assistant: 'Lars' (Unit/2021-02-19 15:45:57)
    camera: '35' (Unit/2021-02-19 15:45:57)
    lens: '18NG' (Unit/2021-02-19 15:45:57)
Restored data on slate q027-0_s027-0 for columns lighting_camera, camera_assistant, camera, lens
Slate(code='q040-0_s008-0', id=2669)

q040-0_s008-0 - 2021-02-18 14:57:57 - None
    lighting_camera: 'Niels' (Unit/2021-02-18 14:46:38)
    camera_assistant: 'Lars' (Unit/2021-02-18 14:46:38)
    camera: '35' (Unit/2021-02-18 14:46:38)
    lens: '28 CM' (Unit/2021-02-18 14:46:38)
    aperture: '5.6' (Unit/2021-02-18 14:46:38)
Restored data on slate q040-0_s008-0 for columns lighting_camera, camera_assistant, camera, lens, aperture
Slate(code='q045-0_s002-0', id=2781)

q045-0_s002-0 - 2021-02-17 15:21:10 - 2021-02-17 15:54:25
    lighting_camera: 'Niels' (Unknown User/2021-02-17 14:59:06)
    camera_assistant: 'Lars' (Unknown User/2021-02-17 14:59:06)
    camera: '35' (Unknown User/2021-02-17 14:59:06)
    lens: '18NGR' (Unknown User/2021-02-17 14:59:06)
    aperture: '11' (Unknown User/2021-02-17 14:59:06)
Restored data on slate q045-0_s002-0 for columns lighting_camera, camera_assistant, camera, lens, aperture
Slate(code='q040-0_s011-0', id=2672)

q040-0_s011-0 - None - None
    lighting_camera: 'Niels' (Unit/2021-02-19 10:57:54)
    camera_assistant: 'Lars' (Unit/2021-02-19 10:57:54)
    camera: '35' (Unit/2021-02-19 10:57:54)
    lens: '14 mm' (Unit/2021-02-19 13:29:09)
Restored data on slate q040-0_s011-0 for columns lighting_camera, camera_assistant, camera, lens
Slate(code='q007-7_s002-0', id=1297)

q007-7_s002-0 - None - None
    lighting_camera: 'Morten' (Unit/2021-02-23 14:24:18)
    camera: '36' (Unit/2021-02-23 14:24:18)
    aperture: '11' (Unit/2021-02-23 14:24:18)
Restored data on slate q007-7_s002-0 for columns lighting_camera, camera, aperture
Slate(code='q043-0_s009-0', id=2740)

q043-0_s009-0 - 2021-02-18 14:01:35 - None
    lighting_camera: 'Niels' (Unit/2021-02-18 13:53:53)
    camera_assistant: 'Lars' (Unit/2021-02-18 13:53:53)
    camera: '35' (Unit/2021-02-18 13:53:53)
    lens: '28 TM' (Unit/2021-02-18 13:53:53)
Restored data on slate q043-0_s009-0 for columns lighting_camera, camera_assistant, camera, lens
Slate(code='q061-0_s003-0', id=1973)

q061-0_s003-0 - None - None
    lighting_camera: 'Morten' (Unit/2021-02-22 12:45:22)
    camera_assistant: 'Hilde-Marie' (Unit/2021-02-22 12:45:22)
    camera: '32' (Unit/2021-02-22 12:45:22)
    lens: '24TM' (Unit/2021-02-22 12:45:22)
Restored data on slate q061-0_s003-0 for columns lighting_camera, camera_assistant, camera, lens
Slate(code='q040-0_s008-5', id=2982)

q040-0_s008-5 - 2021-02-18 16:23:40 - None
    lighting_camera: 'Niels' (Unit/2021-02-18 15:59:54)
    camera_assistant: 'Lars' (Unit/2021-02-18 15:59:54)
    camera: '35' (Unit/2021-02-18 15:59:54)
    lens: '28 TM' (Unit/2021-02-18 15:59:54)
    aperture: '5.6' (Unit/2021-02-18 20:38:23)
Restored data on slate q040-0_s008-5 for columns lighting_camera, camera_assistant, camera, lens, aperture
Slate(code='q043-0_s014-0', id=2745)

q043-0_s014-0 - None - None
    lighting_camera: 'Niels' (Unit/2021-02-22 13:48:46)
    camera_assistant: 'Lars' (Unit/2021-02-22 13:48:46)
    camera: '35' (Unit/2021-02-22 13:48:46)
    lens: '28 CM' (Unit/2021-02-22 13:48:46)
    aperture: '11' (Unit/2021-02-22 13:48:46)
Restored data on slate q043-0_s014-0 for columns lighting_camera, camera_assistant, camera, lens, aperture
Slate(code='q043-0_s013-0', id=2744)

q043-0_s013-0 - None - None
    lighting_camera: 'Niels' (Unit/2021-02-22 09:13:27)
    camera_assistant: 'Lars' (Unit/2021-02-22 09:13:27)
    camera: '35' (Unit/2021-02-22 09:13:27)
    lens: '24 CM' (Unit/2021-02-22 09:13:27)
Restored data on slate q043-0_s013-0 for columns lighting_camera, camera_assistant, camera, lens
Slate(code='q027-0_s021-0', id=2628)

q027-0_s021-0 - None - None
    lighting_camera: 'Niels' (Unit/2021-02-19 13:22:15)
    camera_assistant: 'Lars' (Unit/2021-02-19 13:22:15)
    camera: '35' (Unit/2021-02-19 13:22:15)
    lens: '14 mm' (Unit/2021-02-19 13:22:15)
    aperture: '11' (Unit/2021-02-19 13:22:15)
Restored data on slate q027-0_s021-0 for columns lighting_camera, camera_assistant, camera, lens, aperture
Slate(code='q027-0_s011-0', id=2619)

q027-0_s011-0 - 2021-02-16 14:37:25 - None
    lighting_camera: 'Niels' (Unit/2021-02-16 14:29:22)
    camera_assistant: 'Lars' (Unit/2021-02-16 14:29:22)
    lens: '28 TM' (Unit/2021-02-16 14:29:22)
    aperture: '13' (Unit/2021-02-16 14:29:22)
Restored data on slate q027-0_s011-0 for columns lighting_camera, camera_assistant, lens, aperture
Slate(code='q027-0_s013-0', id=2621)

q027-0_s013-0 - 2021-02-16 15:08:33 - None
    lighting_camera: 'Niels' (Unit/2021-02-16 15:04:03)
    camera_assistant: 'Lars' (Unit/2021-02-16 15:04:03)
    camera: '35' (Unit/2021-02-16 15:04:03)
    lens: '28 CM' (Unit/2021-02-16 15:04:03)
    aperture: '13' (Unit/2021-02-16 15:04:03)
Restored data on slate q027-0_s013-0 for columns lighting_camera, camera_assistant, camera, lens, aperture
"""
						
# 2021-02-15
"""
Slate(code='q2040s0010tes', id=2560)

q2040s0010tes - None - None
    aperture: '0' > '' (Unit/2020-12-15 19:33:23)
Restored data on slate q2040s0010tes for column aperture
Slate(code='q007-5_s002-7', id=1283)

q007-5_s002-7 - 2021-02-05 10:15:06 - 2021-02-05 10:38:09
    lighting_camera: 'Morten' > '' (Unit/2021-02-05 10:17:36)
    camera: '36' > '' (Unit/2021-02-05 10:17:36)
    lens: '18 CM' > '' (Unit/2021-02-05 10:17:36)
Restored data on slate q007-5_s002-7 for columns lighting_camera, camera, lens
Slate(code='q018-0_s019-0', id=1415)

q018-0_s019-0 - 2021-02-02 14:33:00 - 2021-02-02 14:53:04
    lighting_camera: 'Morten' > '' (Unit/2021-02-02 14:12:14)
    camera_assistant: 'Hilde-Marie' > '' (Unit/2021-02-02 14:12:14)
    lens: '18 CM' > '' (Unit/2021-02-02 14:12:14)
Restored data on slate q018-0_s019-0 for columns lighting_camera, camera_assistant, lens
Slate(code='q018-0_s023-0', id=1419)

q018-0_s023-0 - 2021-01-29 14:07:10 - 2021-01-29 14:31:34
    lighting_camera: 'Morten' > '' (Unit/2021-01-29 13:59:49)
    camera_assistant: 'Hilde-Marie' > '' (Unit/2021-01-29 13:59:49)
    camera: '36' > '' (Unit/2021-01-29 13:59:49)
    lens: '18CM' > '' (Unit/2021-01-29 13:59:49)
    aperture: '11' > '' (Unit/2021-01-29 13:59:49)
Restored data on slate q018-0_s023-0 for columns lighting_camera, camera_assistant, camera, lens, aperture
Slate(code='q018-0_s016-0', id=3090)

q018-0_s016-0 - 2021-02-03 10:49:09 - 2021-02-03 11:02:47
    lighting_camera: 'Morten' > '' (Unit/2021-02-03 10:24:02)
    camera: '36' > '' (Unit/2021-02-03 10:24:02)
    lens: '24 Q' > '' (Unit/2021-02-03 10:24:02)
    aperture: '11' > '' (Unit/2021-02-03 10:24:02)
Restored data on slate q018-0_s016-0 for columns lighting_camera, camera, lens, aperture
Slate(code='q018-0_s013-0', id=1411)

q018-0_s013-0 - 2021-02-03 12:05:18 - 2021-02-03 13:04:48
    lighting_camera: 'Morten' > '' (Qshot/2021-02-03 14:12:46)
    lens: '24 Q' > '' (Qshot/2021-02-03 14:12:46)
Restored data on slate q018-0_s013-0 for columns lighting_camera, lens
Slate(code='q002-0_s004-3', id=2580)

q002-0_s004-3 - 2021-02-15 11:16:37 - 2021-02-15 12:05:58
    lighting_camera: 'Morten' > '' (Unit/2021-02-15 10:03:22)
    camera: '36' > '' (Unit/2021-02-15 10:03:22)
    lens: '18CM' > '' (Unit/2021-02-15 10:03:22)
Restored data on slate q002-0_s004-3 for columns lighting_camera, camera, lens
Slate(code='q018-0_s032-0', id=1432)

q018-0_s032-0 - 2021-02-02 13:39:06 - 2021-02-02 13:46:20
    lighting_camera: 'Morten' > '' (Unit/2021-02-02 13:07:45)
    camera: '36' > '' (Unit/2021-02-02 13:07:45)
    lens: '18 CM' > '' (Unit/2021-02-02 13:07:45)
Restored data on slate q018-0_s032-0 for columns lighting_camera, camera, lens
Slate(code='q018-0_s035-0', id=1435)

q018-0_s035-0 - 2021-02-02 11:27:46 - 2021-02-02 11:35:02
    lighting_camera: 'Morten' > '' (Unit/2021-02-02 11:00:10)
    camera_assistant: 'Hilde-Marie' > '' (Unit/2021-02-02 11:00:10)
    camera: '36' > '' (Unit/2021-02-02 11:00:10)
    lens: '24 Q' > '' (Unit/2021-02-02 11:00:10)
Restored data on slate q018-0_s035-0 for columns lighting_camera, camera_assistant, camera, lens
Slate(code='q018-0_s038-0', id=1439)

q018-0_s038-0 - None - None
    aperture: '0' > '' (Unit/2021-01-29 14:07:49)
Restored data on slate q018-0_s038-0 for column aperture
Slate(code='q018-0_s015-0', id=3091)

q018-0_s015-0 - 2021-02-03 14:18:41 - 2021-02-03 16:16:05
    lighting_camera: 'Morten' > '' (Unit/2021-02-03 16:14:07)
    camera: '32' > '' (Unit/2021-02-03 16:14:07)
    lens: '35 Q2' > '' (Unit/2021-02-03 16:14:07)
    aperture: '11' > '' (Unit/2021-02-03 16:14:07)
Restored data on slate q018-0_s015-0 for columns lighting_camera, camera, lens, aperture
Slate(code='q042-0_s040-0', id=2715)

q042-0_s040-0 - 2021-02-11 15:51:26 - 2021-02-11 16:42:48
    lighting_camera: 'Niels' > '' (Unit/2021-02-11 14:27:24)
    camera_assistant: 'Lars' > '' (Unit/2021-02-11 14:27:24)
    camera: '31' > '' (Unit/2021-02-11 14:27:24)
    aperture: '11' > '' (Unit/2021-02-11 14:27:24)
Restored data on slate q042-0_s040-0 for columns lighting_camera, camera_assistant, camera, aperture
Slate(code='slate_1501', id=2602)

slate_1501 - 2021-01-18 12:07:39 - 2021-01-18 12:36:33
    lighting_camera: 'Morten' > '' (Unit/2021-01-18 10:07:46)
    camera_assistant: 'Hilde-Marie' > '' (Unit/2021-01-18 10:07:46)
    camera: '33' > '' (Unit/2021-02-15 15:45:27)
    lens: '35 Q2' > '' (Unit/2021-02-15 15:45:27)
    aperture: '11' > '' (Unit/2021-02-15 15:45:27)
Restored data on slate slate_1501 for columns lighting_camera, camera_assistant, camera, lens, aperture
Slate(code='q004-0_s007-7', id=2603)

q004-0_s007-7 - None - None
    lighting_camera: 'Morten' > '' (Unit/2021-02-15 15:47:33)
    camera: '36' > '' (Unit/2021-02-15 15:47:33)
    lens: '14 CM' > '' (Unit/2021-02-15 15:47:33)
    aperture: '11' > '' (Unit/2021-02-15 15:47:33)
Restored data on slate q004-0_s007-7 for columns lighting_camera, camera, lens, aperture
Slate(code='slate_1404', id=2491)

slate_1404 - 1980-01-02 01:00:00 - 2021-02-03 15:48:09
    aperture: '0' > '' (Qshot/2021-01-14 14:23:14)
Restored data on slate slate_1404 for column aperture
Slate(code='slate_q056.0_s008.0', id=2493)

slate_q056.0_s008.0 - None - None
    lighting_camera: 'Morten' > '' (Unit/2020-12-15 20:29:40)
    camera: '33' > '' (Qshot/2020-12-15 18:18:14)
    lens: '14 CM' > '' (Qshot/2020-12-15 18:18:14)
    aperture: '0' > '' (Unit/2020-12-15 20:29:40)
Restored data on slate slate_q056.0_s008.0 for columns lighting_camera, camera, lens, aperture
Slate(code='q027-0_s014-0', id=2622)

q027-0_s014-0 - 2021-02-12 16:40:47 - 2021-02-12 17:29:01
    lighting_camera: 'Niels' > '' (Unit/2021-02-12 15:57:34)
    camera_assistant: 'Lars' > '' (Unit/2021-02-12 15:57:34)
    camera: '35' > '' (Unit/2021-02-12 15:57:34)
    lens: '24 CM' > '' (Unit/2021-02-12 15:57:34)
    aperture: '11' > '' (Unit/2021-02-12 15:57:34)
Restored data on slate q027-0_s014-0 for columns lighting_camera, camera_assistant, camera, lens, aperture
Slate(code='q009-0_s008-0', id=1344)

q009-0_s008-0 - 2021-02-04 12:33:13 - 2021-02-04 12:40:49
    lighting_camera: 'Morten' > '' (Unit/2021-02-04 12:15:24)
    camera: '36' > '' (Unit/2021-02-04 12:15:24)
    lens: '35 Q2' > '' (Unit/2021-02-04 12:15:24)
Restored data on slate q009-0_s008-0 for columns lighting_camera, camera, lens
Slate(code='q043-0_s023-0', id=2754)

q043-0_s023-0 - 2021-02-12 13:06:02 - 2021-02-12 15:04:52
    lighting_camera: 'Niels' > '' (Unit/2021-02-12 12:36:40)
    camera_assistant: 'Lars' > '' (Unit/2021-02-12 12:36:40)
    camera: '35' > '' (Unit/2021-02-12 12:36:40)
    lens: '20 TM' > '' (Unit/2021-02-12 12:36:40)
    aperture: '11' > '' (Unit/2021-02-12 12:36:40)
Restored data on slate q043-0_s023-0 for columns lighting_camera, camera_assistant, camera, lens, aperture
Slate(code='q002-5_s002-0', id=2507)

q002-5_s002-0 - 2021-02-09 14:17:37 - 2021-02-09 14:57:21
    lighting_camera: 'Morten' > '' (Unit/2021-02-09 14:52:26)
    camera: '36' > '' (Unit/2021-02-09 14:52:26)
    lens: '24 Q' > '' (Qshot/2021-02-09 14:52:43)
Restored data on slate q002-5_s002-0 for columns lighting_camera, camera, lens
Slate(code='q009-0_s021-0', id=1356)

q009-0_s021-0 - None - None
    lighting_camera: 'Morten' > '' (Unit/2021-02-02 11:42:21)
    camera: '36' > '' (Unit/2021-02-02 11:42:21)
Restored data on slate q009-0_s021-0 for columns lighting_camera, camera
Slate(code='q002-5_s001-0', id=2506)

q002-5_s001-0 - 2021-02-10 18:02:03 - 2021-02-11 16:24:52
    lighting_camera: 'Morten' > '' (Unit/2021-02-11 09:57:28)
    camera: '36' > '' (Unit/2021-02-11 09:57:28)
    lens: '18 CM' > '' (Unit/2021-02-11 09:57:28)
    aperture: '11' > '' (Unit/2021-02-11 14:23:36)
Restored data on slate q002-5_s001-0 for columns lighting_camera, camera, lens, aperture
Slate(code='q066-0_s001-7', id=2123)

q066-0_s001-7 - 2021-01-27 16:55:15 - 2021-01-27 17:03:50
    lighting_camera: 'Morten' > '' (Unit/2021-01-27 16:33:30)
    camera_assistant: 'Hilde-Marie' > '' (Unit/2021-01-27 16:33:30)
    camera: '36' > '' (Unit/2021-01-27 16:33:30)
    lens: '35 Q2' > '' (Unit/2021-01-27 16:33:30)
Restored data on slate q066-0_s001-7 for columns lighting_camera, camera_assistant, camera, lens
Slate(code='q066-0_s002-0', id=2124)

q066-0_s002-0 - 2021-01-27 15:57:29 - 2021-01-27 16:35:49
    lighting_camera: 'Morten' > '' (Unit/2021-01-27 13:37:53)
    camera_assistant: 'Hilde-Marie' > '' (Unit/2021-01-27 13:37:53)
    camera: '36' > '' (Unit/2021-01-27 13:37:53)
    lens: '18 CM' > '' (Unit/2021-01-27 13:37:53)
    aperture: '11' > '' (Unit/2021-01-27 16:34:55)
Restored data on slate q066-0_s002-0 for columns lighting_camera, camera_assistant, camera, lens, aperture
Slate(code='q002-5_s004-0', id=2509)

q002-5_s004-0 - 2021-02-12 10:25:49 - 2021-02-12 10:43:03
    lighting_camera: 'Morten' > '' (Unit/2021-02-12 10:30:26)
    camera: '36' > '' (Unit/2021-02-12 10:30:26)
    lens: '24 Q' > '' (Unit/2021-02-12 10:30:26)
Restored data on slate q002-5_s004-0 for columns lighting_camera, camera, lens
Slate(code='q002-5_s006-0', id=2511)

q002-5_s006-0 - 2021-02-12 15:54:22 - 2021-02-12 16:12:30
    lighting_camera: 'Morten' > '' (Unit/2021-02-12 14:13:47)
    camera: '36' > '' (Unit/2021-02-12 14:13:47)
    lens: '35 Q2' > '' (Unit/2021-02-12 14:13:47)
Restored data on slate q002-5_s006-0 for columns lighting_camera, camera, lens
Slate(code='q002-5_s007-0', id=2512)

q002-5_s007-0 - 2021-02-12 13:37:20 - 2021-02-12 14:08:43
    lighting_camera: 'Morten' > '' (Unit/2021-02-12 12:34:23)
    camera: '36' > '' (Unit/2021-02-12 12:34:23)
    lens: '35 Q2' > '' (Unit/2021-02-12 13:57:55)
Restored data on slate q002-5_s007-0 for columns lighting_camera, camera, lens
Slate(code='q009-0_s016-5', id=2519)

q009-0_s016-5 - 2021-01-29 10:34:12 - 2021-01-29 12:12:29
    lighting_camera: 'Morten' > '' (Unit/2021-01-29 09:28:13)
    camera_assistant: 'Hilde-Marie' > '' (Unit/2021-01-29 09:28:13)
    camera: '32' > '' (Unit/2021-01-29 12:10:37)
    lens: '24TM' > '' (Unit/2021-01-29 12:10:37)
    aperture: '11' > '' (Unit/2021-01-29 12:10:37)
Restored data on slate q009-0_s016-5 for columns lighting_camera, camera_assistant, camera, lens, aperture
Slate(code='q034-0_s014-0', id=2648)

q034-0_s014-0 - 2021-02-03 14:49:06 - 2021-02-04 09:21:14
    camera: '35' > '' (Unit/2021-02-04 09:06:41)
    lens: '18 LT' > '' (Unit/2021-02-04 09:06:41)
Restored data on slate q034-0_s014-0 for columns camera, lens
Slate(code='q034-0_s016-0', id=2650)

q034-0_s016-0 - None - None
    aperture: '0' > '' (Qshot/2021-02-04 10:47:43)
Restored data on slate q034-0_s016-0 for column aperture
Slate(code='q002-0_s004-0', id=2578)

q002-0_s004-0 - 2021-01-28 13:30:49 - 2021-01-28 13:46:17
    lighting_camera: 'Morten' > '' (Unit/2021-01-28 11:57:16)
    camera_assistant: 'Hilde-Marie' > '' (Unit/2021-01-28 11:57:16)
    camera: '36' > '' (Unit/2021-01-28 11:57:16)
    lens: '35 Q2' > '' (Unit/2021-01-28 11:57:16)
Restored data on slate q002-0_s004-0 for columns lighting_camera, camera_assistant, camera, lens
Slate(code='q003-0_s004-7', id=3055)

q003-0_s004-7 - 2021-02-08 15:30:38 - 2021-02-08 15:49:05
    lighting_camera: 'Morten' > '' (Unit/2021-02-08 14:28:06)
    camera: '36' > '' (Unit/2021-02-08 14:28:06)
    lens: '24 Q' > '' (Unit/2021-02-08 14:28:06)
    aperture: '11' > '' (Qshot/2021-02-08 15:52:42)
Restored data on slate q003-0_s004-7 for columns lighting_camera, camera, lens, aperture
Slate(code='q002-0_s004-5', id=2579)

q002-0_s004-5 - None - None
    lighting_camera: 'Morten' > '' (Unit/2021-02-12 16:19:36)
    camera: '36' > '' (Qshot/2021-02-12 16:07:43)
    aperture: '11' > '' (Qshot/2021-02-12 16:07:43)
Restored data on slate q002-0_s004-5 for columns lighting_camera, camera, aperture
Slate(code='q004-0_s000-5', id=3070)

q004-0_s000-5 - 2021-01-29 10:08:58 - 2021-01-29 10:26:34
    lighting_camera: 'Morten' > '' (Unit/2021-01-29 10:25:15)
    camera: '33' > '' (Unit/2021-01-29 10:25:15)
    lens: '14 CM' > '' (Unit/2021-01-29 10:25:15)
    aperture: '11' > '' (Unit/2021-01-29 10:25:15)
Restored data on slate q004-0_s000-5 for columns lighting_camera, camera, lens, aperture
Slate(code='q007-5_s001-0', id=1278)

q007-5_s001-0 - None - None
    lighting_camera: 'Morten' > '' (Unit/2021-02-15 15:57:43)
    camera: '36' > '' (Unit/2021-02-15 15:57:43)
Restored data on slate q007-5_s001-0 for columns lighting_camera, camera

"""
# adsfadf

"""
q2040s0010tes - None - None
    aperture: '0' > '' (Unit/2020-12-15 19:33:23)

slate_0088 - 2021-01-14 12:39:14 - 2021-01-15 09:37:33
    lighting_camera: 'Morten' > '' (Unit/2021-01-14 14:31:55)
    camera_assistant: 'Hilde-Marie' > '' (Unit/2021-01-14 14:31:55)
    camera: '35' > '' (Unit/2021-01-14 14:31:55)
    lens: '18 CM' > '' (Unit/2021-01-14 14:31:55)
    aperture: '11' > '' (Qshot/2021-01-15 10:13:05)

slate_0089 - 2021-01-15 16:06:43 - 2021-01-15 16:32:09
    lighting_camera: 'Morten' > '' (Unit/2021-01-15 14:00:06)
    camera_assistant: 'Hilde-Marie' > '' (Unit/2021-01-15 14:00:06)
    camera: '36' > '' (Unit/2021-01-15 14:00:06)
    aperture: '11' > '' (Unit/2021-01-15 14:00:06)

slate_0186 - 2021-01-12 13:58:44 - 2021-01-12 14:17:20
    lighting_camera: 'Morten' > '' (Unit/2021-01-12 12:18:41)
    camera_assistant: 'Hilde-Marie' > '' (Unit/2021-01-12 12:18:41)
    camera: '33' > '' (Unit/2021-01-12 12:18:41)
    lens: '35 Q2' > '' (Unit/2021-01-12 12:18:41)

slate_0155 - 2021-01-12 14:41:59 - 2021-01-12 14:53:29
    lighting_camera: 'Morten' > '' (Unit/2021-01-12 14:25:21)
    camera_assistant: 'Hilde-Marie' > '' (Unit/2021-01-12 14:25:21)
    camera: '33' > '' (Unit/2021-01-12 14:25:21)
    lens: '35 Q2' > '' (Unit/2021-01-12 14:25:21)

slate_1442 - None - None
    lighting_camera: 'Morten' > '' (Jo/2021-01-19 11:45:42)
    camera_assistant: 'Hilde-Marie' > '' (Jo/2021-01-19 11:45:42)
    camera: '33' > '' (Jo/2021-01-19 11:45:42)
    lens: '35 Q2' > '' (Jo/2021-01-19 11:45:42)
    aperture: '0' > '' (Qshot/2021-01-21 10:08:10)

q0560s0110 - 2020-12-17 15:30:52 - 2020-12-17 15:44:45
    lighting_camera: 'Morten' > '' (Unit/2020-12-17 15:13:06)
    camera: '33' > '' (Unit/2020-12-17 15:13:06)
    lens: '35 Q2' > '' (Unit/2020-12-17 15:13:06)

slate_0190 - 2021-01-12 11:08:28 - 2021-01-12 11:41:23
    lighting_camera: 'Morten' > '' (Unit/2021-01-12 11:00:12)
    camera_assistant: 'Hilde-Marie' > '' (Unit/2021-01-12 11:00:12)
    camera: '33' > '' (Unit/2021-01-12 11:00:12)
    lens: '24 Q' > '' (Unit/2021-01-12 11:00:12)

slate_0191 - 2021-01-15 14:39:30 - 2021-01-15 15:14:26
    lighting_camera: 'Morten' > '' (Unit/2021-01-15 13:45:38)
    camera_assistant: 'Hilde-Marie' > '' (Unit/2021-01-15 13:45:38)
    camera: '33' > '' (Unit/2021-01-15 13:45:38)
    lens: '35 Q2' > '' (Unit/2021-01-15 13:45:38)

slate_0193 - 2021-01-12 16:03:37 - 2021-01-12 16:42:11
    lighting_camera: 'Morten' > '' (Unit/2021-01-12 14:59:31)
    camera_assistant: 'Hilde-Marie' > '' (Unit/2021-01-12 14:59:31)
    camera: '33' > '' (Unit/2021-01-12 14:59:31)
    lens: '35 Q2' > '' (Qshot/2021-01-12 16:21:36)
    aperture: '11' > '' (Qshot/2021-01-12 16:21:36)

slate_1786 - 2021-01-06 10:29:40 - 2021-01-06 10:57:36
    lighting_camera: 'Morten' > '' (Unit/2021-01-06 10:52:45)
    camera_assistant: 'Hilde-Marie' > '' (Unit/2021-01-06 10:52:45)
    camera: '36' > '' (Unit/2021-01-06 10:52:45)
    lens: '24 TM' > '' (Unit/2021-01-06 10:52:45)
    aperture: '11' > '' (Unit/2021-01-06 10:52:45)

q004-0_s007-0 - None - None
    lighting_camera: 'Morten' > '' (Unit/2021-01-22 16:21:54)
    camera_assistant: 'Hilde-Marie' > '' (Unit/2021-01-22 16:21:54)
    camera: '33' > '' (Unit/2021-01-22 16:21:54)
    lens: '18 CM' > '' (Unit/2021-01-22 16:21:54)
    aperture: '11' > '' (Unit/2021-01-22 16:21:54)

slate_0850 - 2021-01-05 16:54:14 - 2021-01-05 17:11:42
    lighting_camera: 'Morten' > '' (Unit/2021-01-05 16:57:33)
    camera: '33' > '' (Unit/2021-01-05 16:57:33)
    lens: '24 Q' > '' (Unit/2021-01-05 16:57:33)

slate_1808 - 2021-01-05 16:37:09 - 2021-01-06 09:39:27
    lighting_camera: 'Morten' > '' (Unit/2021-01-06 09:30:56)
    camera_assistant: 'Hilde-Marie' > '' (Unit/2021-01-06 09:30:56)
    camera: '36' > '' (Angel/2021-01-06 09:23:09)
    lens: '24 TM' > '' (Angel/2021-01-06 09:23:09)
    aperture: '0' > '' (Unit/2021-01-06 09:30:56)

slate_0255 - 2021-01-14 16:37:51 - 2021-01-15 17:00:30
    lighting_camera: 'Morten' > '' (Unit/2021-01-15 15:46:57)
    camera_assistant: 'Hilde-Marie' > '' (Unit/2021-01-15 15:46:57)
    camera: '33' > '' (Unit/2021-01-15 15:46:57)
    lens: '24 Q' > '' (Unit/2021-01-15 15:46:57)

slate_0858 - 2021-01-05 13:23:49 - 2021-01-05 13:56:32
    lighting_camera: 'Morten' > '' (Unit/2021-01-05 11:04:28)
    camera: '33' > '' (Unit/2021-01-05 11:04:28)
    lens: '18 CM' > '' (Unit/2021-01-05 11:04:28)

q004-0_s006-0 - None - None
    lighting_camera: 'Morten' > '' (Unit/2021-01-22 15:31:48)
    camera_assistant: 'Hilde-Marie' > '' (Unit/2021-01-22 15:31:48)
    camera: '33' > '' (Unit/2021-01-22 15:31:48)
    lens: '35 Q2' > '' (Unit/2021-01-22 15:31:48)

slate_1741 - 2021-01-19 10:46:27 - 2021-01-19 10:58:45
    lighting_camera: 'Morten' > '' (Jo/2021-01-19 12:51:43)
    camera_assistant: 'Hilde-Marie' > '' (Jo/2021-01-19 12:51:43)
    camera: '36' > '' (Jo/2021-01-19 12:51:43)
    lens: '35 CM' > '' (Jo/2021-01-19 12:51:43)
    aperture: '11' > '' (Jo/2021-01-19 12:51:43)

slate_1404 - 1980-01-02 01:00:00 - 2020-12-15 20:10:04
    aperture: '0' > '' (Qshot/2021-01-14 14:23:14)

slate_q056.0_s008.0 - None - None
    lighting_camera: 'Morten' > '' (Unit/2020-12-15 20:29:40)
    camera: '33' > '' (Qshot/2020-12-15 18:18:14)
    lens: '14 CM' > '' (Qshot/2020-12-15 18:18:14)
    aperture: '0' > '' (Unit/2020-12-15 20:29:40)

slate_1789 - 2021-01-04 13:43:21 - 2021-01-04 13:48:13
    lens: '24 TM' > '' (Angel/2021-01-04 13:50:15)
"""