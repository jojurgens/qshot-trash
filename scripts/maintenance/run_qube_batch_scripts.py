import sys, time
import datetime as dt

if __name__=='__main__':
	import _init
	_init.init(print_=True, called_from=__file__)

	# Do this first in case user called with argument `-h`
	import qshot.programs.qube.util as qutil
	parser, UPDATED_AFTER = qutil.date_args(default_minutes=None,
	                                        extra_args = [('--repeat', {'default': ''}),
	                                                      (('--set_memorylimit', {'default': '1'}))
	                                                      ])

	parser.add_argument("--repeat", default='')
	parser.add_argument("--set_memorylimit", default='1')
	ARGS = parser.parse_args()

import qshot.lib.error_reporting as errhandl
import qshot.programs.qube.qube_cache as cache
import qshot.programs.qube.resolve as qresolve
import qshot.programs.qube.scripts.cache_check_deleted as cache_check_deleted
import qshot.programs.qube.scripts.qube_set_memorylimit as set_memorylimit
print '-'*100

	i = 0
	while 1:
		i += 1
		tm = time.time()
		if i % 3==0:
			# Set memory limit on jobs (every 15 minutes)
			try:
				set_memorylimit.main()
			except Exception as err:
				print repr(err)
				errhandl.send_error_mail('Qube batchscript fail: qube_set_memorylimit')

		# Update jobs and statuses
		try:
			cache.main(updatedAfter=updated_after)
		except Exception as err:
			print repr(err)
			try:
				errhandl.send_error_mail('Qube batchscript fail: qube_cache')
			except Exception as err:
				print "ERROR MESSAGE HAD AN ERROR", repr(err)

		print('Synced with Qube in {0:.2f} seconds'.format(time.time()-tm))

		# Nice new bug!
		# _mysql_exceptions.OperationalError: (1205, 'Lock wait timeout exceeded; try restarting transaction')
		from qshot.sql.session import SESSION
		SESSION.commit()

		# Set project, shot etc on renderjob records
		for func in (qresolve.set_project_id, qresolve.set_shot_id, qresolve.set_rendertype):
			try:
				print '\nExecute', func
				func()
			except Exception as err:
				print repr(err)
				try:
					errhandl.send_error_mail('Qube batchscript fail')
				except Exception as err:
					print "ERROR MESSAGE HAD AN ERROR", repr(err)

		# Deal with old deleted jobs (every 20 minute)
		if i % 4 == 0:
			cache_check_deleted.check_deleted()

		print('\n%s\n%s (%s)\n%s\nFinished in %s seconds. Sleeping for 30 seconds'
		      % ('='*50, sys.executable, __file__, dt.datetime.now().strftime('%A %d %b, %H:%M:%S'),
		         round(time.time()-tm, 2)))
		print 'Sleeping for 5 minutes'
		time.sleep(300)
		print

if __name__=='__main__':
	if not UPDATED_AFTER:
		UPDATED_AFTER = cache.get_syncpoint()['updated_at']

	print('Scanning jobs updated since %s' % UPDATED_AFTER)
	if ARGS.repeat:
		print('Job will rerun every %i minutes' % repeat)

	run(UPDATED_AFTER,
	    repeat = int(ARGS.repeat) if ARGS.repeat else None,
	    set_memorylimit = ARGS.set_memorylimit=='1')