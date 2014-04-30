import os

print '-'*80
print 'USER:', os.environ.get('USER', os.environ.get('USERNAME'))
for k in sorted(os.environ.keys()):
	if k.startswith('NUKE'):
		print '%s: %s' % (k, os.environ[k])
print '-'*80

import main as main
from main import *

import qread
import hacks

print '[nuke startup] - Imported qnuke from', os.path.dirname(__file__)