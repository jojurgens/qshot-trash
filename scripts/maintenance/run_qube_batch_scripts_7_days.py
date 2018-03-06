def add_to_syspath(print_=False):
	from os.path import dirname
	import imp;
	qshotdir = dirname(dirname(dirname(__file__)))+'/qshot'
	module = imp.load_module('startup', *imp.find_module('startup', [qshotdir]))
	module.startup()
	return module

if __name__=='__main__':
	add_to_syspath()

from run_qube_batch_scripts import *

if __name__=='__main__':
	tm = time.time()
	try:
		cache.main(updatedAfter=((60*24)*7))
	except Exception as err:
		print repr(err)
		handling.send_error_mail('Qube batchscript fail: qube_cache')

	print ('\n%s\n%s (%s)\n%s\nFinished in %s seconds'
           % ('='*50, sys.executable, __file__, dt.datetime.now().strftime('%A %d %b, %H:%M:%S'),
              round(time.time()-tm, 2)))