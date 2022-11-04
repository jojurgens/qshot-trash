"""
Various Qube commands, partly based on original Qube API code. These are
used by the Render Page. Some are deprecated.
"""
from __future__ import print_function

import time
import logging
import _qb as qb
import qshot.programs.qube.qube_cache as cache
import qshot.constants as c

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
	print('Refreshed %i jobs in %s seconds' % (len(jobids), round(time.time()-tm, 3)))

def _gui_command(what, jobids, widget):
	"""Called from QShot's Render page"""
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