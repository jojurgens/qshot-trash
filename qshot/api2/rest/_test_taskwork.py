import os
DEBUG = True

os.environ['QSHOT_TEST_DB'] = '1'


if __name__=='__main__': # Python 3 can go to Hell
	import pprint, sys
	from qshot.qsix import reload
	from qshot.api import rest #import find, baked_query, find_user
	from qshot.api.rest import util
	reload(rest)
	body = {
		"what": "hours",
		"value": 22.0,
		"taskgroup": 1927,
		"date": "2023-05-22",
		"user": {
			"entity_type": "User",
			"code": "Jo_Jurgens",
			"id": 15,
			"name": "Jo Jurgens",
			"login": "jo.jurgens",
			"shortname": "Jo",
			"fm": 375
		},
		"task": {
			"entity_type": "Task",
			"code": "children_rig",
			"id": 296172
		}
	}
	from qshot.apps.qclock.api import write
	result = write.save_taskworks(**body)

	result1 = rest.find(ARGS1)
	util.prepare_results(result)

	ARGS2 = {
		'type': "asset",
		'filters': {'projectname': 'kardemommeby', 'code': 'kasper'}
	}
	result2 = rest.find(ARGS2)

	rest.find_user('jo.jurgens')

	ARG2 = {
		"name": "get_user_task_count_by_step",
		"project_id": 1007,
		"entity_type": "Sequence"
	}
	rest.baked_query(ARG2)