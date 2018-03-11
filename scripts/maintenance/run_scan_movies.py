import os, time

if __name__=='__main__':
	import _init
	_init.init(print_=True, called_from=__file__)

import scan_movies

if __name__=='__main__':

	while 1:
		os.system(scan_movies.__file__.replace('.pyc','.py'))
		time.sleep(30*66)
