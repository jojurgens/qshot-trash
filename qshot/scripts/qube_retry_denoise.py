import sys, time
import datetime as dt

try:
	import qb
except:
	sys.path.insert(0, r'C:\qvisten_pipeline\python\qube_api')
	import qb
import qb.query

def JobRetryTasksInState(selectedJobids, stateFilters):
	# checks
	if len(selectedJobids) == 0:
		print("ERROR: No jobids specified for retry.  Skipping.")
		return

	# -- Set Wait cursor --
	##wx.SetCursor( wx.StockCursor(wx.CURSOR_ARROWWAIT) )

	jobsAffected = []
	jobidsAffected = []
	for jobid in sorted(selectedJobids):
		# Update tasks (so have latest info to work with for filters)
		##print('    debug: Retrieving latest info for jobid %s' % (str(jobid)))
		job = qb.jobinfo(['agenda', 'subjobs'], {'id': jobid})[0]

		# filter tasks by state
		jobTaskIds   = []
		# see if task state is in "stateFilters"
		tasks = job.get('agenda', [])
		for task in tasks:
			if task['status'] in stateFilters:
				jobTaskIds.append('%s:%s' % (jobid, task['name']))

		if len(jobTaskIds):
			jobidsAffected.append(jobid)

		print('    debug: Filtered taskids %s' % (str(jobTaskIds)))
		print('    debug: Filtered jobids  %s' % (str(jobidsAffected))) # TODO: Use generator instead


		# Perform action on tasks
		if len(jobTaskIds) == 0:
			print("ERROR: No tasks to retry that match the states %s." % stateFilters)
		else:
			#=========================
			# retry the work
			#=========================
			print( "Retrying tasks: %s" % jobTaskIds)
			taskIdArgs = tuple(jobTaskIds)
			retriedTasks = qb.retrywork( *taskIdArgs )
			# Check results
			if len(retriedTasks) != len(jobTaskIds):
				missingslist = list( set(jobTaskIds)-set(retriedTasks) )
				print("warning: Failed to retry the following tasks: %s" % (missingslist))

			# Have to manually unblock or retry subjobs so that it will do the work
			# (otherwise they will remain stopped) Determine all subjobs affected --
			# use non-running subjobs to match up to the number of failed frames

			instanceRetryCount = len(retriedTasks)

			#=========================
			# try unblocking instances first
			#=========================
			subjobIds = ["%i.%i" % (job['id'], i['id']) for i in job.get('subjobs', []) if i['status'] == 'blocked'][:instanceRetryCount]
			if len(subjobIds) > 0:
				subjobIdArgs = tuple(subjobIds)
				print( "Unblocking %s subjobs (necessary to retry tasks): %s" % (len(subjobIds), subjobIds) )
				unblockedSubjobs = qb.unblock( *subjobIdArgs )
				print("    debug: Results of unblocking subjobs: %s" % (unblockedSubjobs))

				# decrement the number of instances to retry by the number of unblocked instances
				instanceRetryCount -= len(unblockedSubjobs)

				if len(unblockedSubjobs):
					jobsAffected.append(jobid)

			#=========================
			# retry additional instances if necessary
			#=========================
			if instanceRetryCount > 0:
				subjobIds = ["%i.%i" % (job['id'], i['id']) for i in job.get('subjobs', []) if i['status'] in ['complete','failed','killed']][:instanceRetryCount]
				# Convert to tuple and perform action
				if len(subjobIds) > 0:
					subjobIdArgs = tuple(subjobIds)
					print( "Retrying %s subjobs (necessary to retry tasks): %s" % (len(subjobIds), subjobIds) )
					retriedSubjobs = qb.retry( *subjobIdArgs )
					print("    debug: Results of retrying subjobs: %s" % (retriedSubjobs))
					if len(subjobIds) != len(retriedSubjobs):
						missingslist = list( set(subjobIds)-set(retriedSubjobs) )
						print("warning: Failed to retry the following subjobs: %s" % (missingslist))

					if len(retriedSubjobs):
						jobsAffected.append(jobid)

	# Refresh cache
	##if len(jobsAffected) > 0:
	##	request = qbCache.QbServerRequest(action='jobinfo', value=jobsAffected, method='reload')
	##	qbCache.QbServerRequestQueue.put( request )

	# -- Restore cursor --
	##wx.SetCursor( wx.StockCursor(wx.CURSOR_DEFAULT) )


if __name__=='__main__':
	# Get ids from qb.query for jobs updated last 1 hour (or any other value)
	tm = time.time()
	updatedAfter = dt.datetime.now() - dt.timedelta(hours=24)
	jobids = qb.query.jobinfo(updatedAfter=updatedAfter, status=['failed','running'])
	for j in jobids:
		if 'denoise' in j['name']:
			print j['status'], j['name']
	jobids = [x['id'] for x in jobids if 'denoise' in x['name']]


	JobRetryTasksInState(jobids, ['failed', 'killed', 'badlogin'])