if __name__=='__main__':
	import _init
	_init.init(print_=True, called_from=__file__)

from run_qube_batch_scripts import *

if __name__=='__main__':
	tm = time.time()
	cache.main(updatedAfter=((60*24)*7))
	try:
		cache.main(updatedAfter=((60*24)*7))
	except Exception as err:
		print repr(err)
		errhandl.send_error_mail('Qube batchscript fail: qube_cache')

	print ('\n%s\n%s (%s)\n%s\nFinished in %s seconds'
           % ('='*50, sys.executable, __file__, dt.datetime.now().strftime('%A %d %b, %H:%M:%S'),
              round(time.time()-tm, 2)))