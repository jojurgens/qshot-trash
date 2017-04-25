try:
	import qb
except:
	sys.path.insert(0, r'C:\qvisten_pipeline\python\qube_api')
	import qb


def JobBlockPassiveCB(selectedJobids):
	"""S:\pipeline\qube\simplecmds\menu_jobs.py"""
	# Execute
	##logging.debug( "Blocking jobs %s" % selectedJobids )
	jobidArgs = tuple(selectedJobids)

	resultingJobs = []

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
					blockedWork = qb.blockwork( *pendingWork )
				##if not(pendingWork and blockedWork):
				##    logging.warning('No pending work found, unable to block job: %s' % jobid)
				resultingJobs.append(jobid)

			##checkResultsAndRefresh('block', selectedJobids, resultingJobs)

		##else:
		##    logging.error('Supervisor returned no information about job ids: %s' % ', '.join([str(x) for x in jobidArgs]))

import qshot.programs.qube.qube_cache2 as cache
def _gui_command(what, jobids):
	print what, jobids
	for job in jobids:
		if what=='kill':
			qb.kill(job)
			cache.main(jobids)