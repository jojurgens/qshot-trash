import os, sys, time, imp, datetime
print sys.executable
# ------------------------------------------------------------------------------
x = os.path.dirname(__file__)
while os.path.basename(x) != 'qshot':
	x = os.path.dirname(x)
imp.load_module('startup', *imp.find_module('startup', [x])).startup()

#print ' '.join(sys.argv)
print "User: '%s'\n%s\n" % (os.getenv('USER', os.getenv('USERNAME')), datetime.datetime.now().strftime('%A %d %b, %H:%M:%S'))
print 'sys.path: %s\n' % ','.join(sys.path)
# ------------------------------------------------------------------------------

import qshot.lib.error_reporting as reporting
import qshot.lib.error_handling as errhandl
import qshot.programs.qube.qube_cache as cache
import qube_set_memorylimit as mem
print '-'*100

if __name__=='__main__':
	while 1:
		tm = time.time()
		try:
			mem.main()
		except:
			errhandl.send_error_mail('Qube batchscript fail: qube_set_memorylimit')
		try:
			cache.main(updatedAfter=10)
		except:
			handling.send_error_mail('Qube batchscript fail: qube_cache')

		print 'Finished in %s seconds. Sleeping for a minute' % round(time.time()-tm, 2)
		time.sleep(60)
		print