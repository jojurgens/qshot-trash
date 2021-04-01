from __future__ import print_function
import os, sys

##def log(level, message):
##	if level <= LOG_LEVEL:
##		f_code = sys._getframe(1).f_code
##		linenum = str(f_code.co_firstlineno).rjust(2)
##		print('[qshot.nuke] - __init__.py %s: %s' % (linenum, message))
##
##
##print '-'*80
##print 'USER:', os.environ.get('USER', os.environ.get('USERNAME'))
##for k in sorted(os.environ.keys()):
##	if k.startswith('NUKE'):
##		print '%s: %s' % (k, os.environ[k])
##print '-'*80

from hacks import create_output_dir
print('[nuke startup] - Imported qshot.nuke from', os.path.dirname(__file__))