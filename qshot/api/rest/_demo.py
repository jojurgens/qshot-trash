import os
DEBUG = True

##os.environ['QSHOT_MYSQL_URL'] = 'mysql://qshot_user:brusen-dyrket-Qvisten-99@10.1.0.42:3306/qshot4_dev'
os.environ['QSHOT_TEST_DB'] = '1'


if __name__=='__main__': # Python 3 can go to Hell
	import pprint, sys
	from qshot.qsix import reload
	from qshot.api import rest #import find, baked_query, find_user
	from qshot.api.rest import util
	reload(rest)
	ARGS1 = {
		"filters": [["projectname", "is", "kardemommeby"],
					["seqname", "is", "q510.0"]],
		"columns": ["id", "code", "seqname", "thumbnail"],
		"type": "shot",
		"debug": DEBUG
	}
	result1 = rest.find(ARGS1)
	util.prepare_results(result1)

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