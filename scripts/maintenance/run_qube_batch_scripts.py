from __future__ import print_function
import sys, time
import datetime as dt

if __name__=='__main__':
	import _init
	_init.init(print_=True, called_from=__file__)


import qshot
import qshot.startup as qsstartup
from qshot.sql.session import SESSION
import qshot.lib.error_reporting as errhandl
import qshot.programs.qube.qube_cache as cache
import qshot.programs.qube._qube_bootstrap as _qube_bootstrap
import qshot.programs.qube.qube_db as qdb
import qshot.programs.qube.resolve as qresolve
import qshot.programs.qube.util as qutil
import qshot.programs.qube.scripts.set_rendertask_status as set_rendertask_status
import qshot.programs.qube.scripts.cache_check_deleted as cache_check_deleted
import qshot.programs.qube.scripts.set_memory_restrictions as set_memory_restrictions
import connect_version_renderjob


def _handle_error(message, exception):
	print('%s - %s' % (message, exception))
	try:
		errhandl.send_error_mail(message)
	except Exception as err:
		print("ERROR MESSAGE HAD AN ERROR %s" % repr(err))

def run():
	tm = time.time()
	UPDATED_AFTER = _qube_bootstrap.fuck_this_shit('qshot_qube_batch-1.0', False)

	# Update job cache and Renderjobs table
	try:
		cache.run(updatedAfter=UPDATED_AFTER-dt.timedelta(minutes=2))
		print('Synced with Qube in {0:.2f} seconds'.format(time.time()-tm))
	except Exception as err:
		_handle_error('Qube batchscript fail: qube_cache', err)


	# Set relations between versions and renderjobs
	try:
		connect_version_renderjob.run()
	except Exception as err:
		_handle_error('Qube batchscript fail: qube_cache', err)

	# Nice new bug!
	# _mysql_exceptions.OperationalError: (1205, 'Lock wait timeout exceeded; try restarting transaction')
	SESSION.commit()

	# Set project, shot etc on renderjob records
	for func in (qresolve.set_project_id, qresolve.set_shot_id, qresolve.set_rendertype):
		try:
			print('\nExecute %s' % func)
			func()
		except Exception as err:
			_handle_error('Qube batchscript fail: qube_resolve', err)

	# Let's see if the GODDAMN task script works!
	try:
		set_rendertask_status.run()
	except Exception as err:
		_handle_error('Qube batchscript fail: set_rendertask_status', err)

	print('\n%s\n%s (%s)\n%s\nFinished in %s seconds.'
          % ('='*50, sys.executable, __file__, dt.datetime.now().strftime('%A %d %b, %H:%M:%S'),
             round(time.time()-tm, 2)))

if __name__=='__main__':
	while 1:
		run()
		time.sleep(60)