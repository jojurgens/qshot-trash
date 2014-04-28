import os, sys

# ------------------------------------------------------------------------------
# set sys.path
import imp
x = os.path.dirname(__file__)
while os.path.basename(x) != 'qshot':
	x = os.path.dirname(x)
startup = imp.load_module('startup', *imp.find_module('startup', [x]))
startup.startup()
del(imp, startup)
# ------------------------------------------------------------------------------

import qshot.sql.model as m
from qshot.sql.session import SESSION
from qshot.sql.events import EventLog

##import time
##tm = time.time()
##versions = m.Version.find()
##shots = m.Shot.find()
##prinxt 'FOUND %i/%i FUCKERS in %s' % (len(versions), len(shots), time.time()-tm)


def test_events():
	#versions
	project = m.Project()
	project.code = 'project_%i' % id(project)

	seq1 = m.Sequence(project=project)
	seq1.code = 'seq_%i' % id(seq1)

	shot1 = m.Shot(project=project)
	shot1.code = 'shot1_%i' % id(shot1)
	shot1.sequence = seq1

	shot2 = m.Shot(project=project)
	shot2.code = 'shot2_%i' % id(shot2)
	seq1.shots.append(shot2)

	shot3 = m.Shot(project=project, sequence=seq1)
	shot3.code = 'shot3_%i' % id(shot3)

	SESSION.add_all([project,seq1,shot1,shot2,shot3])

	###seq.children.app
	##
	##xVERSIONS = [m.Version(code='a', path='a'),m.Version(code='b', path='b'),
	##             m.Version(code='c', path='c'),m.Version(code='d', path='d')]
	##shot.versions = xVERSIONS
	SESSION.commit()
	##123

	events_seq = EventLog.query()\
		.filter(EventLog.description.like('%%linked%%%s%%'%seq1.code)).all()
	assert len(events_seq)==6

	shot3.sequence = None

	versions = []
	for i in range(2):
		v = m.Version(path_base='v%03d'%i)
		v.code = 'version_%i' % id(v)
		versions.append(v)
	shot1.versions = versions

	SESSION.commit()
	shot1.versions = versions[:1]
	SESSION.commit()
	123
	##SHOT = m.Shot.find(m.Shot.id==shot.id)[0]
	##VERSIONS = SHOT.versions
	##SHOT.versions = VERSIONS[:2]
	##SESSION.commit()

if __name__=='__main__':
	test_events()
