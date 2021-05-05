from __future__ import absolute_import
import os, sys, imp
from os.path import dirname

def add_to_syspath(print_=False):
	import imp;
	qshotdir = dirname(dirname(dirname(__file__)))+'/qshot'
	module = imp.load_module('startup', *imp.find_module('startup', [qshotdir]))
	module.startup()
	return module

if __name__=='__main__':
	add_to_syspath()