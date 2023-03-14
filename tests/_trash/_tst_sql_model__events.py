# -*- coding: utf-8-*-

from __future__ import print_function
import os, sys, time
from fnmatch import fnmatch
import unittest
os.environ['RUNNING_UNITTEST'] = 'True'

import qshot
# BUG: Cant get this to work with SqLite - just get
# InvalidRequestError("This session is in 'committed' state; no further SQL can
# be emitted within this transaction."") all the time
# So these tests need to be run wit MySql
#dbconf = qshot.database_config().init(sqlite=True, sqlite_events=True)

import qshot.sql.model as m
from qshot.sql.session import SESSION
from qshot.sql.events import EventLog
from qshot.lib.qdebug.helpers import assert_raises, run_test

if not qshot.database_config().test_db:
	qshot.RAISE_HELL('These test can only be run with the test database')

class test_Model_Events(unittest.TestCase):

	def test_Model_Events(self):
		def _find_events(typ, **kwargs):
			q = EventLog.query().filter(EventLog.entity_type==typ)
			for k , v in kwargs.items():
				col = getattr(EventLog, k)
				q = q.filter(col==v)
			m.sqh.print_query(q)
			return q.all()

		x = 'unittest_%s' % time.time()
		#versions
		project = m.Project(code=x)
		project.add_to_session()
		events = _find_events('Project')
		assert len(_find_events(x)) == 0

		#project.code = x
		project.commit()

		events = _find_events('Project', entity_id=project.id, attribute_name='code')
		assert fnmatch(events[0].description == \
		            ("{user} changed 'code' on Project 'None' from None to '{code}'"\
		             .format(user=qshot.LoggedInUser.shortname,
		                     code=x)))

		events = EventLog.query()\
				   .filter(EventLog.description.like(u'%%%s%%' % description)).all()
		assert len(events) == 1
		assert "changed 'code' on Project 'None' from None to '%s'" % x in events[0].description
		project.commit()
		events = _find_events(x)

		assert len(events) == 2, 'len: %i' % len(events)
		assert "created Project '%s'" % x in events[1].description
##		assert "changed 'id' on Project '%s' from None to %i" \
##			   % (x, project.id) in events[2].description
		project.retired = True
		project.commit()
		events = _find_events(project.code)
		assert "changed 'retired' on Project '%s' from None to True" % x in events[2].description

		# remove
		project.session.delete(project)
		project.commit()

		for e in EventLog.query().filter(EventLog.entity_type=='Project',
			                             EventLog.entity_id==project.id).all():
			EventLog.session.delete(e)
		EventLog.session.commit()


	def test_o2m_events(self):

		def _find_events(entity_type, id, description=True):
			events = EventLog.query()\
				   .filter(EventLog.entity_type==entity_type, EventLog.entity_id==id)
			if description:
				return [e.description for e in events.all()]
			return events.all()

		x = '-unittest_%s' % time.time()
		project = m.Project(code='p'+x)
		project.add_to_session()

		seq = m.Sequence(code='q'+x, project=project)
		scene = m.Scene(code='c'+x, project=project, sequence=seq)

		shot1 = m.Shot(code='s1'+x, project=project, sequence=seq, scene=scene)

		shot2 = m.Shot(code='s2'+x)
		shot2.project = project
		shot2.sequence = seq
		shot2.scene = scene

		shot3 = m.Shot(code='s3'+x)
		project.shots.append(shot3)
		seq.shots.append(shot3)
		scene.shots.append(shot3)

		project.commit()

		assert project.sequences == [seq]
		assert project.scenes == [scene]
		assert project.shots == [shot1, shot2, shot3]
		assert seq.scenes == [scene]
		assert seq.shots == [shot1, shot2, shot3]

		assert seq.projectname == 'p'+x
		assert scene.projectname == 'p'+x
		assert scene.seqname == 'q'+x
		assert shot1.projectname == 'p'+x
		assert shot1.seqname == 'q'+x
		assert shot1.scenename == 'c'+x

		events_project = _find_events('Project', id=project.id)
		events_seq = _find_events('Sequence', id=seq.id)
		events_scene = _find_events('Scene', scene.id)
		events_shot1 = _find_events('Shot', shot1.id)
		events_shot2 = _find_events('Shot', shot2.id)
		events_shot3 = _find_events('Shot', shot3.id)

		# todo: proper assertions
		assert len(events_project) == 2
		assert len(events_seq) == 7
		assert len(events_scene) == 9
		assert len(events_shot1) == 10
		assert len(events_shot2) == 10
		assert len(events_shot3) == 10
		events_project

		all_events = EventLog.query().filter(
			m.or_(m.and_(EventLog.entity_type=='Project', EventLog.entity_id==project.id),
			      m.and_(EventLog.entity_type=='Sequence', EventLog.entity_id==seq.id),
			      m.and_(EventLog.entity_type=='Scene', EventLog.entity_id==scene.id),
			      m.and_(EventLog.entity_type=='Shot', EventLog.entity_id.in_([shot1.id, shot2.id, shot3.id])),

			      ))
		for e in all_events.all():
			EventLog.session.delete(e)
		EventLog.session.commit()
		assert all_events.all() == []

		# --------------------------------------------------------------------------

		# REMOVE SCENE FROM SHOT
		shot1.scene = None
		shot1.commit()
		events_scene = _find_events('Scene', scene.id)
		events_shot = _find_events('Shot', shot1.id)

		assert shot1.scene is None
		assert scene.shots == [shot2, shot3]

		assert len(events_scene) == 1

		assert fnmatch.fnmatch(events_scene[0],
			        u"* unlinked Scene(code='%s', id=%i).shots from Shot(code='%s', id=%i).scene"\
			        % (scene.code, scene.id, shot1.code, shot1.id))

		assert len(events_shot)==3

		assert fnmatch.fnmatch(events_shot[0],
			        u"* unlinked Shot(code='%s', id=%i).scene from Scene(code='%s', id=%i).shots"
			        % (shot1.code, shot1.id, scene.code, scene.id))
		assert "changed 'scenename'" in events_shot[1]
		assert fnmatch.fnmatch(events_shot[1],
			    u"* changed 'scenename' on Shot*%s' from '%s' to None"
			    % (shot1.code, scene.code))
		assert fnmatch.fnmatch(events_shot[2],
			    u"* changed 'scene_id' on Shot*%s' from %i to None"
			    % (shot1.code, scene.id))


		# THE REST OF THIS TEST IS JUST QUICK AND DIRTY
		# remove 2
		scene.shots.pop(0)
		scene.commit()
		assert scene.shots == [shot3]
		assert shot2.scene is None

		# NOT SURE IF THIS GENERATES EVENT, BUT IT NEVER HAPPENS ANYWAY
		shot3.session.delete(shot3)
		shot1.commit()


		assert project.shots == [shot1, shot2]
		assert seq.shots == [shot1, shot2]
		shot1.sequence = None
		shot1.project = None
		shot1.commit()
		assert shot1.project is None
		# NOOOOOOO assert shot1.projectname is None
		assert shot1.sequence is None
		assert shot1.seqname is None

		assert project.shots == [shot2]
		assert seq.shots == [shot2]
		project.shots

	def test_set_none(self):
		scene = m.Scene('unittest_scene')
		shot = m.Shot('unittest_shot', scene=scene)
		scene.commit()
		assert shot.scene is scene

		shot.scene = None
		events = EventLog.query().filter(
			EventLog.entity_type=='Shot',
			EventLog.entity_id==shot.id).all()
		for e in events:
			print(e.description)
		shot.commit()
		shot.scene = None
		shot.commit()
		events2 = EventLog.query().filter(
			EventLog.entity_type=='Shot',
			EventLog.entity_id==shot.id).all()

		assert len(events) == len(events2)
		assert shot.scene is None
		scene



def run():
	run_test(test_Model_Events)

if __name__=='__main__':
	run()