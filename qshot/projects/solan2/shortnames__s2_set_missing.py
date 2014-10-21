# ------------------------------------------------------------------------------
# set sys.path
import os,sys,imp
x = os.path.dirname(__file__)
while os.path.basename(x) != 'qshot':
	x = os.path.dirname(x)
imp.load_module('startup', *imp.find_module('startup', [x])).startup()
# ------------------------------------------------------------------------------



import qshot.sql.events
#qshot.sql.events.NO_EVENTS2 = True
from qshot.sql.model import Shot

s2_names = [x[0] for x in
            Shot.query(Shot.shortname).filter(Shot.projectname=='solan2').all()]
s3_names = [x[0] for x in
            Shot.query(Shot.shortname).filter(Shot.projectname=='solan2_animatic35').all()]
used_names = s2_names + s3_names


# dark/light
COLORS = ['red','blue','green','pink','orange','brown',
          'turquoise', 'fuchsia']
LETTERS = list('abcdefghijknoprtuvxyz')

import math
def floor10(x):
	return int(math.floor(x / 10.0)) * 10

shortcodes = []
i = 0
for x in LETTERS:
	for y in range(0,100):
		entry = '%s%02d' % (x,y)
		if entry not in used_names:
			shortcodes.append(entry)


shots =  Shot.find(Shot.projectname=='solan2')

for s in shots:
	if not s.shortname:
		s.shortname = shortcodes.pop(0)
		print s.code, s.shortname
Shot.commit()

#shots_by_seq =

s
