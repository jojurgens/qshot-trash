from __future__ import print_function as _pr
if __name__=='__main__':
	import os, sys, imp; x = os.path.dirname(__file__)
	while os.path.basename(x) != 'qshot': x = os.path.dirname(x)
	imp.load_module('startup', *imp.find_module('startup', [x])).startup()
	del(x,imp)

from qshot import api
import qshot.api.slate as api_slate
from qshot.sql.model import Slate, Shot, Task, Take
import qshot.sql.events
import qshot.sql.helpers as sqh

DRY_RUN = 'dev' in __file__.lower()
DRY_RUN = False

def find_misnamed_takes(projectname):
	slates = Slate.find(Slate.projectname==projectname,
						#Slate.takes.any(),
						joined_load=['takes'])
	for sl in slates:
		for t in sl.takes:
			if sl.code not in t.code:
				print('%s (%s)' % (t.code, sl.code))

if __name__=='__main__':
	find_misnamed_takes('kardemommeby')