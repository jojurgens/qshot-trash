from __future__ import absolute_import

if __name__=='__main__':
	import os,sys, imp
	x = os.path.dirname(__file__)
	while os.path.basename(x) != 'qshot':
		x = os.path.dirname(x)
	startup = imp.load_module('startup', *imp.find_module('startup', [x]))
	startup.startup()
	del(imp, startup)

	import qshot.qt._build_ui
	qshot.qt._build_ui.build(__file__)
else:
	from .submit_cache import submit_cache
	from .submit_cache_beta import submit_cache as submit_cache_beta