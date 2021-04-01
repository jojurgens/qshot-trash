from __future__ import print_function
import sys
import os, sys, imp, time
import datetime as dt

def init(print_=True, called_from=''):
	from os.path import dirname
	qshotdir = dirname(dirname(dirname(__file__)))+'/qshot'
	module = imp.load_module('startup', *imp.find_module('startup', [qshotdir]))
	module.startup()
	if print_:
		print('\n%s - %s\nUser: %s, %s\n\n'
			   % (sys.executable, called_from or __file__,
			      os.getenv('USERNAME', os.getenv('USER')),
			      dt.datetime.now().strftime('%A %d %b, %H:%M:%S')))
	return module