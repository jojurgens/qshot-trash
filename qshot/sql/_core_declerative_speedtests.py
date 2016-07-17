'''
EventLog raw execute tests

# ------------------------------------------------------------------------------
# set sys.path
import os,sys,imp
x = os.path.dirname(__file__)
while os.path.basename(x) != 'qshot':
	x = os.path.dirname(x)
startup = imp.load_module('sta rtup', *imp.find_module('startup', [x]))
startup.startup()
del(imp, startup)
# ------------------------------------------------------------------------------

from qshot.sql.model import Shot
import uuid
shots = Shot.find(Shot.projectname=='solan')[:100]
for s in shots:
	s.description = str(uuid.uuid1())
Shot.commit()

"""
RAW INSERT 0.023
RAW INSERT 0.025

COMMIT 0.039
COMMIT 0.031
"""
'''


import time
from qshot.sql.model import Shot
import sqlalchemy.engine as engine
import qshot.sql.events as events
events.NO_EVENTS2 = 1
import uuid

##
##for i in range(1000):
####	if i % 100 == 0:
####		print 'flush'
####		Shot.session.flush()
##	shot = Shot('test%04d' % i)
##	shot.add_to_session()

import uuid
kuk = '38938; '+str(uuid.uuid1())
shots = Shot.find_by(projectname='solan2')[:9999]
tm = time.time()
for shot in shots:
	shot.description = kuk
Shot.commit()
print 'decl', round(time.time()-tm, 4)
assert all([s.description==kuk for s in shots])

# ------------------------------------------------------------------------------

shots = Shot.find_by(projectname='solan2')[:9999]
tm = time.time()
kuk = '3424352; '+str(uuid.uuid1())
UPDATE = Shot.__table__.update
EXECUTE = Shot.session._ENGINE
EXECUTE = EXECUTE.execute

for shot in shots:
	u = UPDATE().where(Shot.id==shot.id)\
	    .values(description=kuk)
	EXECUTE(u)
print 'core', round(time.time()-tm, 4)

Shot.commit()
shots = Shot.find_by(projectname='solan2')[:9999]
assert all([s.description==kuk for s in shots])
##print [s.description for s in shots]

# ------------------------------------------------------------------------------
import uuid
tm = time.time()
kuk = '+98988; '+str(uuid.uuid1())
import datetime as dt
now = dt.datetime.now()
statements = []
for shot in shots:
	statements.append(("UPDATE Shot SET "
	                   "description='%s', "
	                   "updated_at='2015-01-11 17:13:08.403000' "
	                   "WHERE id=%i;") % (kuk, shot.id))
import qshot.sql.helpers as sqh
sqh.execute(''.join(statements))

print 'raw ', round(time.time()-tm, 4)

# ------------------------------------------------------------------------------

Shot.commit()
shots = Shot.find_by(projectname='solan2')[:9999]
print shots[0].description
assert all([s.description==kuk for s in shots]), (s.description, kuk)
##tm = time.time()
##engine = Shot.session._ENGINE
##engine.execute(
##        Shot.__table__.insert(),
##        [{"code":'test2%04d' % i} for i in range(1000)]
##    )
##print round(time.time()-tm, 4)
##


