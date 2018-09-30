"""
Various Qube commands, partly based on original Qube API code. These are
used by the Render Page. Some are deprecated.
"""

import time
import logging
from fnmatch import fnmatch

import _qb as qb
from qshot import Path
import qshot.api as api
import qube_db


def JobUnblockCB(selectedJobids):
	"""S:\pipeline\qube\simplecmds\menu_jobs.py"""
	# Execute
	#logging.debug( "Unblocking jobs %s" % selectedJobids )
	jobidArgs = tuple(selectedJobids)
	resultingJobs = qb.unblockwork( *jobidArgs )
	resultingJobs2 = qb.unblock( *jobidArgs )

	# unblocking a job with qb.unblock() doesn't force a re-evaluation, so shove it instead
	# http://jira.pipelinefx.com:8080/browse/QUBE-77
	time.sleep(1)
	qb.shove( *jobidArgs )

	# Convert to a unique list of jobs since job.subjob array is returned
	#resultingJobs = list(set([int(float(i)) for i in resultingJobs]))  # convert from string ###.# to int
	#checkResultsAndRefresh('unblock', selectedJobids, resultingJobs)
	return resultingJobs + resultingJobs2


def qube_gui_command(operation, arg, jobids):
	"""Deprecated"""
	print( "qshot/qube_gui_command: %s %s, %s" \
	              % (operation, arg, jobids))

	tm = time.time()
	jobs = qb.jobinfo(id=jobids)
	print 'qb.jobinfo:',round(time.time()-tm, 3)

	if operation=='set_status':
		set_task_status(arg, jobs)
	elif operation=='create_note':
		load_notes(jobs)
	elif operation=='search_versions':
		search_versions(jobs)
	else:
		raise qshot.exc.ArgumentError('Unknown operation: %s' % operation)


def search_versions(jobs):
	import qshot.entities.version.scan_folders_command_4 as scan
	shots = {}
	# "C:/python27/python.exe" C:/qvisten_pipeline/qshot/qshot/entities/version/scan_folders_command_4.py elias anim,layout,render,light,water,cache_anim,vfx,comp,block q001.0_s001.0,q002.0_s001.0,q002.0_s002.0
	# mysql_hostname: qman.qvisten.no:3306 - user: Qshot_root, db:qshot4

	for job in jobs:
		projectname, shotname, step = entities_from_jobname(job)

		key = (projectname, step)
		shots.setdefault(key, [])
		shots[key].append(shotname)

	for (projectname, step), shots in shots.items():
		scan.go_baby(projectname, step, shots)


def set_task_status(status, jobs):

	for job in jobs:
		timing = qube_db.time_to_datetime(job)
		projectname, shotname, step = entities_from_jobname(job)

		##print
		##print 'projectname:', projectname
		##print 'shotname:   ', shotname
		##print 'step:       ', projectname

		shot = api.find_one('Shot', code=shotname, projectname=projectname)
		isinstance(shot, api.ShotEntity)
		##print 'Found %s' % shot

		task = [t for t in shot.tasks if t.step==step][0]
		isinstance(task, api.TaskEntity)
		##print 'Found %s' % task

		if arg==task.status:
			print 'No changes to apply on %s' % task.code
			continue

		import qshot.config_tasks as config_tasks
		new_status,x,y = config_tasks.get_status_name_icon_weight(arg)
		if not task.status:
			old_status = '<None>'
		else:
			old_status,x,y = config_tasks.get_status_name_icon_weight(task.status)
		message = ("\nQube job '%s' (%i)\nSubmitted: %s, Completed: %s\n\nDo you want to change the task\n'%s' in '%s'\n"
		           "from '%s' to '%s'? (Last changed %s)") \
		    % (job['name'], job['id'],
		       timing['timestart'],
		       timing['timecomplete'],
		       task.code, projectname, old_status, new_status,
		       task.status_changed)

		print '-'*100
		print
		if len(jobids)>1:
			ask = raw_input('Press X and Enter to skip, or Enter to apply:\n' + message + '\n')
			if ask.lower()=='x':
				continue
		else:
			raw_input('Press Enter to apply:\n' + message + '\n')

		task.setattr('status', arg)
		activity = {'group':'qube_set_status',
		            'projectname': projectname,
		            'text': message.replace('\n',' ').split('want to ')[1],
		            'project_id': shot.project_id,
		            'task_id': task.id,
		            'shot_id': shot.id}
		task.commit(batch_update_activity=activity)

	raw_input('Done. Press Enter to close this window')

def entities_from_jobname(job):
	name = job['name']
	if name.startswith('[qvisten] '):
		name = name.replace('[qvisten] ','')
	projectname  = name.split(':')[0]

	if ': q' in name:
		shotname = 'q'+name.split(': q')[1][:12]
	elif 'Houdini_sim q' in name:
		shotname = 'q'+name.split('Houdini_sim q')[1][:12]
	elif ': cache ' in name:
		#shotname = 'q'+name.split(': cache ')[1]
		raw_input('Cannot set statuses on cache tasks')
		return
	else:
		raw_input('Cannot figure out what shot this is')
		return

	if '(ass' in name or '(arnold' in name or '(redshift' in name:
		step = 'render'
	elif fnmatch(name, 'cache*anim'):
		step = 'cache_anim'
	elif 'houdini' in name.lower():
		step = 'water'
	elif 'cleanup' in name:
		step = 'cleanup'
	elif 'comp' in name:
		step = 'comp'
	else:
		raw_input('Cannot figure out what task step this is')
		return
	return projectname, shotname, step

def JobBlockPassiveCB(selectedJobids):
	"""S:\pipeline\qube\simplecmds\menu_jobs.py"""
	# Execute
	##logging.debug( "Blocking jobs %s" % selectedJobids )
	jobidArgs = tuple(selectedJobids)

	resultingJobs = []
	blocked = []
	# get an updated view of the agenda for the selected jobs
	infoList = qb.jobinfo2(id=jobidArgs, agenda=True)

	if infoList:
		# convert it to a dict for quicker lookup - avoid having to scan the list multiple times
		info = dict( [(x['id'], x) for x in infoList] )

		for jobid in jobidArgs:
			# simply block non-agenda-based jobs
			if info[jobid]['todo'] == 0:
				if qb.block(jobid):
					resultingJobs.append(jobid)
			else:
				# block all pending work in the job
				pendingWork = ['%s:%s' %(jobid, x['name']) for x in info[jobid]['agenda'] if x['status'] == 'pending']
				if pendingWork:
					blocked.extend(pendingWork)
					blockedWork = qb.blockwork( *pendingWork )
				##if not(pendingWork and blockedWork):
				##    logging.warning('No pending work found, unable to block job: %s' % jobid)
				resultingJobs.append(jobid)

			##checkResultsAndRefresh('block', selectedJobids, resultingJobs)

		##else:
		##    logging.error('Supervisor returned no information about job ids: %s' % ', '.join([str(x) for x in jobidArgs]))
		return resultingJobs, blocked

def refresh_cache(jobids):
	tm = time.time()
	cache.main(jobids)
	print 'Refreshed %i jobs in %s seconds' % (len(jobids), round(time.time()-tm, 3))

import qshot.programs.qube.qube_cache as cache
def _gui_command(what, jobids, widget):
	#print what, jobids
	#for job in jobids:
	result = {'success': False,
	          'message': 'Nothing happened'}

##	if what=='refresh':
##		refresh_cache(jobids)
##		result = {'success': True}

	if what==c.qube_kill:
		work = qb.kill(*jobids)
		if work:
			refresh_cache(jobids)
			result = {'success': True, 'work': work, 'jobs': jobids,
			          'message': 'Killed jobs'}

	if what==c.qube_block_purge:
		work = qb.block(*jobids)
		if work:
			refresh_cache(jobids)
			result = {'success': True, 'work': work, 'jobs': jobids,
			          'message': 'Blocked jobs'}

	if what==c.qube_unblock:
		resultingJobs = JobUnblockCB(jobids)
		refresh_cache(jobids)
		result['jobs'] = resultingJobs
		if resultingJobs:
			result.update({'success': True,
		                   'message': 'Unblocked jobs'})

	if what==c.qube_block_finish:
		resultingJobs, blocked = JobBlockPassiveCB(jobids)
		refresh_cache(jobids)
		result = {'jobs': resultingJobs,
	              'blocked': blocked}
		if not blocked:
			result.update({'success': False,
		                   'message': 'Nothing happened'})
		else:
			result.update({'success': True,
		                   'message': 'Blocked %i render tasks' % len(blocked)})
	return result

# deprecated - function currently resides in render_reader
##def open_outputdir(ids):
##	exists = []
##	missing = []
##	jobs = qb.jobinfo(id=ids[:10], fields=['agenda'])
##	for job in jobs:
##		try:
##			filepath = Path(job['agenda'][0]['resultpackage']['outputPaths']).parent
##		except:
##			continue
##		if filepath.exists():
##			filepath.startfile()
##			exists.append(filepath)
##		else:
##			missing.append(filepath)
##	return exists, missing

# deprecated - function currently resides in render_reader
##def play(ids):
##	exists = []
##	missing = []
##	jobs = qb.jobinfo(id=ids[:10], fields=['agenda'])
##	for job in jobs:
##		try:
##			filepath = Path(job['agenda'][0]['resultpackage']['outputPaths'])
##		except:
##			continue
##		if filepath.exists():
##			exists.append(filepath.splitnum('#',join=True))
##		else:
##			missing.append(filepath)
##
##	if exists:
##		cmd = r'C:\qvisten_pipeline\programfiles\rv\bin\rv.exe %s' % ' '.join(exists)
##		import subprocess
##		subprocess.Popen(cmd)
##	return exists, missing
