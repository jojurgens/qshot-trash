import set_rendertask_status

TESTDATA = {
    'render': {
        (1, 'render'): [{'id': 1001, 'status': 'complete', 'complete': 10}],
        (2, 'render'): [{'id': 1002, 'status': 'pending',  'complete': 0}],
        (3, 'render'): [{'id': 1003, 'status': 'pending',  'complete': 5}],
    },
    'tasks': {
        (1, 'render'): {'id': 101, 'code': 't1', 'status': 'running'},
        (2, 'render'): {'id': 102, 'code': 't2', 'status': 'view'},
        (3, 'render'): {'id': 103, 'code': 't3', 'status': 'wtg'},
    },
    'result': {}
}

rstatus = set_rendertask_status.SetRenderStatus('', TESTDATA['render'], TESTDATA['tasks'])
rstatus.main(dry_run=True)

##for key, task in taskdict.items():
##	### find matching task
##	##key = ((job['shot_id'], 'preview')
##	##       if 'preview' in job['rendertype'] else (job['shot_id'], 'render'))
##	##task = taskdict.get(key)
##
##	jobs = renderjobs.get(key)
##	if jobs:
##		by_status = dict((j['status'],[]) for j in jobs)
##		for j in jobs:
##			by_status[j['status']].append(j)
##
##		#running = [j for j in jobs if j['status']=='running']
##		#pending = [j for j in jobs if j['status'] in ('blocked', 'pending')]
##		#complete = [j for j in jobs if j['status'] == 'complete']
##		del j, key
##
##		if by_status.get('running'):
##			# running
##			update_task('run', task, by_status['running'])
##		elif by_status.get('pending'):
##			if any([j['complete'] for j in by_status['pending']]):
##				# pending > started
##				update_task('started', task, by_status['pending'])
##			else:
##				# pending
##				update_task('pending', task, by_status['pending'])
##		elif by_status.get('complete'):
##			# complete > view
##			# ['wtg', 'rdy', 'urg', 'ip', 'smhld', 'view', 'rev', 'apr', 'rej', 'tchk', 'tfix', 'fin', 'omt']
##			if task['status'] in ['wtg', 'rdy', 'pend', 'started', 'run']:
##				update_task('view', task, by_status['complete'])
##		else:
##			update_task('fuck', task, jobs)
##		#elif task.status in ('pend')


renderjobs
shot_ids
