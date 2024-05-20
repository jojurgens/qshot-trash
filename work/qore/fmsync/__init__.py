##from __future__ import absolute_import, print_function
##import os, sys, imp
##
##if __name__ == '__main__':
##	_here = os.path.dirname(__file__)
##	if _here == '': _here = os.getcwd()
##	import imp as _imp; _x = os.path.dirname(_here)
##	while os.path.basename(_x) != 'qshot': _x = os.path.dirname(_x)
##	_imp.load_module('startup', *_imp.find_module('startup', [_x])).startup()
##	del _here, _x, _imp
##
##import sync_projects
##import fm_sync
##
##if __name__ == '__main__':
##	fm_sync.DRY_RUN = False
##	sync_projects.DRY_RUN = False
##
##	print('Sync Computers')
##	fm_sync.main(computers=False)
##	print('='*100)
##
##	print('Sync Users')
##	fm_sync.main(users=False)
##	print('='*100)
##
##	print('Sync Projects')
##	sync_projects.main()
##
