from __future__ import absolute_import
import os, sys, imp
from os.path import dirname

def add_to_syspath(print_=False):
	import imp;
	qshotdir = dirname(dirname(dirname(__file__)))+'/qshot'
	module = imp.load_module('startup', *imp.find_module('startup', [qshotdir]))
	module.startup()
	return module

def get_pycs():
	"""
	Find all py files that have a corresponding pyc file. This lets us
	limit what iles are converted to exactly the files that are needed to run
	a certain script
	"""
	from qshot import Path, PACKAGE_ROOT
	pycs = Path(PACKAGE_ROOT).walk(pattern='*.pyc', dirs=False)
	files = []
	for f in pycs:
		files.append(f.replace('.pyc','.py').str)
	return files