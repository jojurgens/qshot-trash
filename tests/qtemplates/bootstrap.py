# Bootstrap pyblish, qshot and site-packages paths for testing
import sys
if sys.version_info.major==2:
	raise Exception('Tests can only run in Python 3')

paths = [
	r'C:\Python37\Lib\site-packages',
	r'S:\pipeline\qscripts\vendor\python'
]

for i, path in enumerate(paths):
	sys.path.insert(i+1, path)

import os, sys
os.environ['RUNNING_UNITTEST'] = '1'

def syspath_hacks():
	"""
	A few hacks to make it possible to test standalone qtemplates AND
	qtemplates without any further code changes
	"""
	startdir = os.path.dirname(__file__)
	if not startdir or ('/' not in startdir and '\\' not in startdir):
		##print('* __file__', __file__)
		##print('* curdir:', os.curdir)
		startdir = os.path.abspath('.')
		##print('startdir2', startdir)
	else:
		startdir = os.path.dirname(startdir)
		##print('startdir:', startdir)

	startdir = os.path.dirname(startdir)
	if 'qshot' in startdir:
		qtemplates_path = os.path.normpath(startdir + '/qshot/lib')
		if startdir not in sys.path:
			sys.path.insert(1, startdir)
		if qtemplates_path not in sys.path:
			sys.path.insert(1, qtemplates_path)
