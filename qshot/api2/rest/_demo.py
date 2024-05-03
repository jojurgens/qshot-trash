import os
DEBUG = True


if __name__=='__main__': # Python 3 can go to Hell
	import pprint, sys
	from qshot.qsix import reload
	if 'api2' in __file__:
		from qshot.api2 import rest 
		from qshot.api2.rest import util
	else:
a		from qshot.api import rest # api2 ok
		from qshot.api.rest import util # api2 ok
		
	reload(rest)
	jsondata = rest.entity_dump('kutoppen3', 'Sequence')
	ARGS1 = {
		"filters": [["projectname", "is", "kardemommeby"],
					["seqname", "is", "q510.0"]],
		"columns": ["id", "code", "seqname", "thumbnail"],
		"type": "Shot",
		"debug": DEBUG
	}
	result1 = rest.find(ARGS1)
	util.prepare_results(result1)

	ARGS2 = {
		'type': "asset",
		'filters': {'projectname': 'kardemommeby', 'code': 'kasper'}
	}
	result2 = rest.find(ARGS2)

	user = rest.find_user('jo.jurgens')

	ARGS3 = {
		"name": "get_user_task_count_by_step",
		"project_id": 1007,
		"entity_type": "Sequence"
	}
	user_task_count_by_step = rest.baked_query(ARGS3)
	user_task_count_by_step
