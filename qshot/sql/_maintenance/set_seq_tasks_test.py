import set_seq_tasks as set_seq_tasks1, set_seq_tasks2
if __name__=='__main__':
	tasks1  = set_seq_tasks1.find_tasks('odd', 'q001.0')
	result1 = set_seq_tasks1.do_the_shit(tasks1, commit=False, dry_run=True)

	tasks2  = set_seq_tasks2.find_tasks('odd', 'q001.0')
	result2 = set_seq_tasks2.do_the_shit(tasks2, commit=False, dry_run=True)

	assert result1['all_shot_statuses'] == result2['all_shot_statuses']