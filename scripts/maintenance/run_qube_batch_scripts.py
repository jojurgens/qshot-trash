import os, sys, time, imp
import datetime as dt

print ('\n%s - %s\nUser: %s, %s\n\n'
       % (sys.executable, __file__,
          os.getenv('USERNAME', os.getenv('USER')),
          dt.datetime.now().strftime('%A %d %b, %H:%M:%S')))

def add_to_syspath(print_=False):
	from os.path import dirname
	import imp;
	qshotdir = dirname(dirname(dirname(__file__)))+'/qshot'
	module = imp.load_module('startup', *imp.find_module('startup', [qshotdir]))
	module.startup()
	return module

if __name__=='__main__':
	add_to_syspath()

import qshot.lib.error_reporting as reporting
import qshot.lib.error_handling as errhandl
import qshot.programs.qube.qube_cache as cache
import qshot.programs.qube.scripts.qube_set_memorylimit as mem
print '-'*100

if __name__=='__main__':
	while 1:
		mem.main()
		tm = time.time()
		try:
			mem.main()
		except Exception as err:
			print repr(err)
			errhandl.send_error_mail('Qube batchscript fail: qube_set_memorylimit')
		try:
			cache.main(updatedAfter=10)
		except Exception as err:
			print repr(err)
			handling.send_error_mail('Qube batchscript fail: qube_cache')

		print ('\n%s\n%s (%s)\n%s\nFinished in %s seconds. Sleeping for 30 seconds'
	           % ('='*50, sys.executable, __file__, dt.datetime.now().strftime('%A %d %b, %H:%M:%S'),
	              round(time.time()-tm, 2)))
		time.sleep(30)
		print
