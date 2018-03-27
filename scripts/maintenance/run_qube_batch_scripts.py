import sys, time
import datetime as dt

if __name__=='__main__':
	import _init
	_init.init(print_=True, called_from=__file__)

import qshot.lib.error_handling as errhandl
import qshot.programs.qube.qube_cache as cache
import qshot.programs.qube.resolve2 as qresolve
import qshot.programs.qube.scripts.qube_set_memorylimit as set_memorylimit
print '-'*100

if __name__=='__main__':
	if len(sys.argv)==2:
		updated_after = int(sys.argv[1])
	else:
		updated_after = 10 # last 10 minutes

	while 1:
		tm = time.time()
		try:
			set_memorylimit.main()
		except Exception as err:
			print repr(err)
			errhandl.send_error_mail('Qube batchscript fail: qube_set_memorylimit')
		try:
			cache.main(updatedAfter=updated_after)
		except Exception as err:
			print repr(err)
			handling.send_error_mail('Qube batchscript fail: qube_cache')

		print('Synced with Qube in {0:.2f} seconds'.format(time.time()-tm))

		# Nice new bug!
		# _mysql_exceptions.OperationalError: (1205, 'Lock wait timeout exceeded; try restarting transaction')
		from qshot.sql.session import SESSION
		SESSION.commit()

		for func in (qresolve.set_project_id, qresolve.set_shot_id, qresolve.set_rendertype):
			try:
				func()
			except Exception as err:
				print repr(err)
				errhandl.send_error_mail('Qube batchscript fail')

		print('\n%s\n%s (%s)\n%s\nFinished in %s seconds. Sleeping for 30 seconds'
		      % ('='*50, sys.executable, __file__, dt.datetime.now().strftime('%A %d %b, %H:%M:%S'),
		         round(time.time()-tm, 2)))
		time.sleep(300)
		print
