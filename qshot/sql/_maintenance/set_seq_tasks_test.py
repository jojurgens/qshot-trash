import set_seq_tasks as set_seq_tasks1, set_seq_tasks2
if __name__=='__main__':
	tasks1  = set_seq_tasks1.find_tasks('odd', 'q001.0')
	result1 = set_seq_tasks1.do_the_shit(tasks1, commit=False, dry_run=True)

	tasks2  = set_seq_tasks2.find_tasks('odd', 'q001.0')
	result2 = set_seq_tasks2.do_the_shit(tasks2, commit=False, dry_run=True)

	assert result1['all_shot_statuses'] == result2['all_shot_statuses']

	changes1, changes2 = {},{}
	for step_entry in result1['_debug_data']:
		if step_entry['changes']:
			changes1[step_entry['step']] = step_entry['changes']
	for step_entry in result2['_debug_data']:
		if step_entry['changes']:
			changes2[step_entry['step']] = step_entry['changes']

	assert changes1 == changes2
