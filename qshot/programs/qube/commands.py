import time
try:
	import qb
except:
	sys.path.insert(0, r'C:\qvisten_pipeline\python\qube_api')
	import qb
from qshot import Path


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


def JobBlockPassiveCB(selectedJobids):
	"""S:\pipeline\qube\simplecmds\menu_jobs.py"""
	# Execute
	##logging.debug( "Blocking jobs %s" % selectedJobids )
	jobidArgs = tuple(selectedJobids)

	resultingJobs = []
	blocked = []
	# get an updated view of the agenda for the selected jobs
	infoList = qb.jobinfo(id=jobidArgs, agenda=True)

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
from qshot import constants as c
import qshot.programs.qube.qube_cache2 as cache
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
