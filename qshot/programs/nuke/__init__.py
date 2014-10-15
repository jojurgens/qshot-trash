import os, sys

if not any([r'qvisten_pipeline\rv' in p for p in sys.path]):
	sys.path.insert(0, r'C:\qvisten_pipeline\rv\qvisten')
	sys.path.insert(0, r'C:\qvisten_pipeline\rv\qvisten\pyqt_maya')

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