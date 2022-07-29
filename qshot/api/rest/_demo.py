DEBUG = True


if __name__=='__main__': # Python 3 can go to Hell
	import pprint, sys
	from qshot.api.rest import find, baked_query, find_user
	ARGS1 = {
		"filters": [["projectname", "is", "kardemommeby"],
					["seqname", "is", "q510.0"]],
		"columns": ["id", "code", "seqname", "thumbnail"],
		"type": "shot",
		"debug": DEBUG
	}
	result1 = find(ARGS1)

	ARGS2 = {
		'type': "asset",
		'filters': {'projectname': 'kardemommeby', 'code': 'kasper'}
	}
	result2 = find(ARGS2)

	find_user('jo.jurgens')

	ARG2 = {
		"name": "get_user_task_count_by_step",
		"project_id": 1007,
		"entity_type": "Sequence"
	}
	baked_query(ARG2)