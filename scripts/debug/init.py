import os, sys, imp
def add_to_syspath(print_=False):
	import imp; x = os.path.dirname(__file__)
	while os.path.basename(x) != 'qshot':
		x = os.path.dirname(x)
	module = imp.load_module('startup', *imp.find_module('startup', [x]))
	module.startup()
	return module

if __name__=='__main__':
	add_to_syspath()