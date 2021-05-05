import os, sys
root = r'c:\qvisten_pipeline\QSHOT_DEPLOY-DEV\qshot-dev'

if __name__=='__main__':
	from  init import add_to_syspath
	add_to_syspath()

import qshot
from qshot import Path
from fnmatch import fnmatch

ROOT = r'C:\qvisten_pipeline\QSHOT_DEPLOY-DEV\packages' # qshot.PACKAGE_ROOT


def missing_prfunc_has_brackets_and_spaces(files):
	for f in files:
		if f.endswith('.py'):
			#if any([x in tokens for x in IGNORE]):
			#	continue
			text = f.read()
			if 'from __future__ import print_function' not in text:
				both = [False, False]
				for line in f.lines():
					if not line.strip().startswith('#'):
						if 'print ' in line:
							both[0] = True
						elif 'print(' in line or 'print (' in line:
							both[1] = True
					if both==[True, True]:
						print(f.bslash)
						break

IGNORE = ('splashscreens','work','trash', '_deprecated',
          'trash','docs','external','ui','nuke','qube',
          'spiceworks','projects','simpleGrid','demos',
          'docs_api','tank','sm','style', 'ms_project_sync',
          '_maintenance', 'maya', 'dragon', '_fake_pymel')
IGNORE = ['sqlalchemy', 'qload', 'maya', 'work', 'trash', 'spyderlib-py26',]

def find_printfix(files):
	for f in files:
		if f.endswith('.py'):
			tokens = f.splitall()
			if any([x in tokens for x in IGNORE]):
				continue
			text = f.read()
			if 'from __future__ import print_function' not in text:
				if 'print' in text:
					print(f.bslash)

def missing_prfunc_has_brackets(files):
	for f in files:
		if f.endswith('.py'):
			tokens = f.splitall()
			if any([x in tokens for x in IGNORE]):
				continue
			text = f.read()
			if 'from __future__ import print_function' not in text:
				for line in f.lines():
					if not line.strip().startswith('#') and 'print(' in line:# or 'print ' in line):
						print(f.bslash)
						break


def missing_prfunc_has_spaces(files):
	for f in files:
		if f.endswith('.py'):
			tokens = f.splitall()
			if any([x in tokens for x in IGNORE]):
				continue
			text = f.read()
			if 'from __future__ import print_function' not in text:
				for line in f.lines():
					if not line.strip().startswith('#') and ('print ' in line):# or 'print ' in line):
						print(f.bslash)
						break



if __name__=='__main__':
	files = Path(ROOT).walk(pattern=['*.py'], dirs=False)
	#missing_prfunc_has_brackets_and_spaces(files)
	#missing_prfunc_has_brackets(files)
##	missing_prfunc_has_spaces(files)
	find_printfix(files)
