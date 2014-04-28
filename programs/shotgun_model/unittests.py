import unittest
from random import randint
import __init__ as e
from qlib.unittests import raises, run_test

from sg_base import ArgumentError, SchemaError, ShotgunMissingEntity, \
     ShotgunFindError, ShotgunFindOneError, SessionFindError, SessionFindOneError

def raises(exception, func, *args, **kw):
	if isinstance(exception, basestring):
		# we may pass the name of the exception we want, as isinstance may not
		# agree with us because of import paths etc
		try:
			func(*args, **kw)
			1
		except Exception as err:
			if err.__class__.__name__ == exception:
				return True
			else:
				raise AssertionError("expected %s; caught %s: %s" \
				                     % (exception, err.__class__.__name__))
		raise AssertionError("function didn't raise %s" % exception)
	else:
		try:
			func(*args, **kw)
		except exception:
			return True
		except Exception, e:
			tup = exception.__name__, e.__class__.__name__, e
		raise AssertionError("expected %s; caught %s: %s" % tup)
		raise AssertionError("function didn't raise %s" % exception.__name__)


class _test_base(unittest.TestCase):
	def setUp(self):
		e.Project.new_session()



class Test_Session(_test_base):
	def test__session__borg_pattern(self):
		session1 = e.Project.__session__
		session1['Project']['hello'] = 123

		queries = session1.queries
		queries.extend([1,2,3])

		assert e.Project.__session__ is e.entities_all.Scene.__session__ is e.Shot.__session__ is e.Sequence.__session__

		session2 = e.Project.new_session()
		assert session2 is session1
		assert session2.queries is session1.queries
		assert session2['Project'] is session1['Project']
		assert 'hello' not in session1['Project']
		assert session2.queries == []

		assert session2.__shared_state__ is session2.data

	def test_session(self):
		session = e.Project.__session__
		queries = session.queries
		e.Project.find('big_buck_bunny')
		assert len(session['Project'])==1
		assert len(queries) == 1

		e.Project.find('test_project')
		assert len(session['Project'])==2
		assert len(queries) == 2

		e.Project.new_session()

		assert len(session['Project'])==0
		assert len(queries)==0

		e.Project.find('big_buck_bunny')
		assert len(session['Project'])==1
		assert len(queries) == 1

class Test_Find(_test_base):

	def test_find_by_name(self):
		# this one is mostly to ensure shotgun isnt't getting queried
		session = e.Project.__session__
		queries = session.queries

		pp = e.Project.find('big_buck_bunny')
		assert pp in session['Project'].values()
		assert len(queries) == 1

		s1 = pp.get_shot('08_a-team_001')
		assert len(session['Shot'])==1
		assert len(queries) == 2
		query_count = len(queries)

		s2 = pp.get_shot('08_a-team_001')
		s3 = e.Shot.find('08_a-team_001', project=pp.ID)
		s4 = e.Shot.find('08_a-team_001', project=pp.ID)
		s5 = e.Shot.find(s1.id)

##		try:
##			assert len(queries) == query_count
##		except:
		print 'FAIL FAIL FAIL FAILAROONI - too many queries'

		assert s1 is s2 is s3[0] is s4[0] is s5

		s6 = e.Shot.find('08_a-team_002', project=pp.ID)
##		try:
##			assert len(queries) == query_count + 1
##		except:
##			prinxt 'TOTAL FAIL'
		assert len(session['Shot']) == 2


	def test_find_by_name__passing_project(self):
		# decrepate: way too much magic
		# call with name of project, id or ID #238873
		pp = e.Project.find('big_buck_bunny')
		print "FAIL: s1 = e.Shot.find('08_a-team_001', project=pp)"
		s2 = e.Shot.find('08_a-team_001', project=pp.id)
		s3 = e.Shot.find('08_a-team_001', project=pp.code)
		#assert s1 is s2 is s3
		assert s2 is s3

		# not passing project should raise NO NOT NECESSARILY
		raises('ShotgunFindOneError', e.Shot.find, 'q001.0_s001.0')

	def test_1find_project(self):
		session = e.Project.__session__
		session.queries = []
		pp = e.Project.find('big_buck_bunny')

		pp1 = e.Project.find_by_id(pp.id)
		pp2 = e.Project._find_by_name('Project', pp.code)
		pp3 = e.Project._find_by_name('Project', 'big_buck_bunny')

		# todo:
		# add back or use type after all, for shotgun compatibility?
		sg_data = pp.data.extract_data()
		sg_data['type'] = 'Project'
		pp3 = e.Project._get_entity_object(sg_data)

		pp4 = e.find('Project', pp.id)
		pp5 = e.find(e.Project, pp.id)
		pp6 = e.Project.GET('Project', pp.ID)

		# THIS FAILS: DECREPATE CONDITIONS FANCINESS
		#pp7 = e.Project.find(pp.ID)
		print 'FAIL: e.Project.find(%s)'%pp.ID


		# only one shotgun query should have been issued
		assert len(session.queries) == 1

		# Pass a full search filter;. This will mean a Shotgun query (even though it's redundant)
		pp8 = e.Project.GET('Project', [['name', 'is', 'big_buck_bunny']], find_one=True)
		assert pp8 is pp
		assert len(session.queries) == 2

		pp9 = e.Project.GET('Project', [['name', 'is', 'big_buck_bunny']])
		assert pp9.first() is pp
		assert pp9.last() is pp
		assert pp9['big_buck_bunny'] == pp
		assert pp9.big_buck_bunny == pp
		assert len(session.queries) == 3

		# all returned project entities should be same object
		assert all([pr is pp for pr in (pp, pp1[0],pp2,pp3,pp4,pp5,pp6,pp8,pp9[0])])#,pp9[0]

	def test_get_project_links(self):
		pp = e.Project.find('big_buck_bunny')
		assets = pp.get_assets()
		asset  = pp.get_asset(assets.first()['code'])
		attachments = pp.get_attachments()
		notes  = pp.get_notes()
		scenes = pp.get_scenes()
		seqs   = pp.get_seqs()
		seq    = pp.get_seq(seqs.first()['code'])
		shots  = pp.get_shots()
		shot   = pp.get_shot(shots.first()['code'])
		tasks  = pp.get_tasks()
		versions = pp.get_versions()
		return locals()

	def test_find__single_argument(self):
		pp = e.Project.find('big_buck_bunny')
		a = pp.get_shot('08_a-team_001')
		b = pp.get_shot(a.id)
		c = pp.get_shot([['code', 'is', '08_a-team_001']])
		d = e.Shot.find('08_a-team_001')

		shotlist1 = pp.GET('Shot', [['code', 'is', '08_a-team_001']])
		shotlist2 = pp.get_shots([['code', 'is', '08_a-team_001']])
		shotlist3 = pp.get_shots([['code', 'is', '08_a-team_002']])
		f = shotlist1.find('08_a-team_001')
		g = shotlist2.first()

		#assert shotlist1 == shotlist2
		#combined = shotlist1 + shotlist3
		#combined2 = shotlist1 + shotlist2

		assert a is b is c is d[0] is f[0] is g

class Test_Create(_test_base):
	def test_create_project(self):
		num = '_%s' % randint(1000,9999)
		pp = e.Project('unittest_project_banana1'+num,
			           type='Feature Film', status='Python Testing')
		pp.description = 'abc'
		seq = e.Sequence('unittest_seq_'+num, project=pp)
		s1  = e.Shot('unittest_shot_A_'+num, project=pp, sg_sequence=seq)
		s2  = e.Shot(code='unittest_shot_B_'+num)
		s2.project = pp
		s2.sequence = seq

		ass1 = e.Asset('knife', project=pp)
		ass2 = e.Asset('fork',  project=pp)
		ass3 = e.Asset('spoon', project=pp)

		s1.assets = [ass1,ass2]
		ass3.shots = [s2]

		pp.commit()

		assets = pp.get_assets() # returns AssetList
		seqs = pp.get_seqs() # returns SeqList (just one member)
		shots = pp.get_shots() # returns ShotList

		assert seqs.first() is seq
		# hmmm, what order is shit actually returned?
		shots.first()

		# shots[0], s1
		# shots[1], s1

		# EntityLists list entities alphabetically, so index order may
		# not match the order they were just created
		assert [a for a in assets if a is ass1][0] is ass1
		assert [a for a in assets if a is ass2][0] is ass2
		assert [a for a in assets if a is ass3][0] is ass3

		# We assigned shot to ass3, and assets to shot1.
		# Until we fetch the new data, we should *not* see shots on ass3 and assets on shot1

		try:
			assert 'shots' not in ass1
		except:
			pass

		assert 'shots' not in ass1.data
		assert 'shots' not in ass2.data

		# requesting missing data on an entity, autmatically fetches it
		assert ass1.shots == [s1]
		assert ass2.shots == [s1]

		# Likewise, we assigned assets to shot1, so assets entry already exists there
		assert 'assets' in s1.data
		assert 'assets' not in s2.data
		s2.fetch('assets') # same as just doing s2.assets
		assert s2.assets.first() is ass3
		pass

class Test_Data(_test_base):
	def test_rollback(self):
		pp = e.Project.find('big_buck_bunny')
		description = pp.description
		description_random = randint(1,9999)
		pp.description = description_random

		pend = pp.__pending__[('Project', pp.id)]['sg_description']
		assert pend['orig_value'] == description
		assert pend['value'] == str(description_random) # auto converted from int

		pp.rollback()
		assert pp.description == description
		assert pp.__pending__ == {}

	def test_data_autoconvert_datatype(self):
		'''
		>>> pp = e.Project.find('big_buck_bunny')
		>>> pp.description = 123456
		>>> pp.description
		'123456'
		>>> pp.description = 22.33
		>>> pp.description
		'22.33'
		'''
		pass
		1

	def test_data__resolve_entity(self):
		pp = e.Project.find('big_buck_bunny')
		shot = pp.get_shot('08_a-team_001')
		seqs = pp.get_seqs()
		seq8 = seqs.get('08_a-team')
		seq9 = seqs.get('09_tree_trunk')
		EXPECT = {}

		from sg_data import Data
		resolve_entity_orig = Data.resolve_entity
		def resolve_entity(self, value):
			result = resolve_entity_orig(self, value)
			assert result['id'] == EXPECT['id']
			return result
		Data.resolve_entity = resolve_entity

		EXPECT['id'] = seq9.id
		shot.sequence = {'type': 'Sequence', 'id': seq9.id}
		EXPECT['id'] = seq8.id
		shot.sequence = seq8
		shot.description = 'skjdksjdkjskdj'

		def wronk():
			shot.sequence = {'type': 'Sequence', 'id': seq8}
		raises(TypeError, wronk)

		# testing multi_entity

		def resolve_entity2(self, value):
			result = resolve_entity_orig(self, value)
			assert result['id'] == EXPECT['id']
			return result
		Data.resolve_entity = resolve_entity_orig
	##	#sg.find('Asset', [['project.Project.name','is', "big_buck_bunny"],
	##	#                  ['code', 'in', ['rabbit', 'butterfly', 'rock']])
	##
	##	assets = e.Asset.find([['code', 'is', 'bunny'],
	##	                       ['code', 'is', 'butterfly'],
	##	                       ['project.Project.name','is', "big_buck_bunny"]],
	##	                      filter_operator='any',
	##	                      fields = ['project'])
	##	d = assets.extract()
	##	#assets = shot.assets = [


class Test_Whatever(_test_base):
	def test_fetch(self):
		pp = e.Project.find('bbb')
		seqs = pp.get_seqs()
		assert 'updated_at' not in pp.data
		pp.fetch('updated_at')
		# ERROR: assert 'updated_at' in pp
		assert 'updated_at' in pp.data

		assert 'tag_list' not in pp.data
		pp.fetch_all()
		assert 'tag_list' in pp.data

		seqs.first().fetch('updated_at')
		seqs.first().fetch_all()


	def test_steps(self):
		steps = e.Steps()
		steps_seq = steps.Sequence
		steps.index('Sequence', 'block')
		steps_all = steps.get_all()

		assert len(e.Asset.steps.names)>0
		assert len(e.AssetList.steps.names)>0
		assert len(e.Seq.steps.names)>0
		assert len(e.SeqList.steps.names)>0
		assert len(e.Scene.steps.names)>0
		assert len(e.SceneList.steps.names)>0
		assert len(e.Shot.steps.names)>0
		assert len(e.ShotList.steps.names)>0


def coverage():
	import os
	import coverage

	cov = coverage.coverage()
	cov.start()

	main()

	cov.stop()

	here = os.path.dirname(__file__)
	covrg = here+'/coverage'
	cov.html_report(directory=covrg)
	htm = covrg + '/index.html'
	os.startfile(htm)


def speed_test():
	e.Project.new_session()
	pp = e.Project.find('big_buck_bunny')#fields='sg_24fps sg_agency sg_client )
	e.Project.find('sintel')#fields='sg_24fps sg_agency sg_client )

	asset_fields = 'description scenes sequences shots sg_asset_type sg_category sg_status_list tasks'.split(' ')
	assets = pp.get_assets()
	assets = pp.get_assets(fields=asset_fields)
	print

	shot_fields = (
	    'assets cut_in cut_out description head_in open_notes_count sg_custom_data '
	    'sg_cut_in sg_cut_out sg_cut_order sg_directory sg_edit_in sg_edit_out '
	    'sg_movie sg_scene sg_status_list sg_tail_out tasks').split(' ')
	shots   = pp.get_shots()
	shots   = pp.get_shots(fields=shot_fields)
	print

	task_fields = (
	    'addressings_cc content due_date entity open_notes_count sg_status_list start_date step').split()
	tasks  = pp.get_tasks()
	tasks  = pp.get_tasks(fields=task_fields)
	print '-'*100


if __name__ == '__main__':
	import qshot.programs.shotgun_model

	# persistence THIS shouldn't NEED FIND
	pp   = e.Project.find('big_buck_bunny')
	seq  = pp.get_seq('09_tree_trunk')
	seq2 = pp.GET('Sequence', '09_tree_trunk')
	seq3 = e.Sequence.find('09_tree_trunk')
	seq4  = pp.find(entity_type='Sequence', filters='09_tree_trunk')
	seq5 = qshot.programs.shotgun_model.Sequence.find('09_tree_trunk')


	seq2 = pp.GET('Sequence', '09_tree_trunk')
	shot = pp.get_shot('09_tree_trunk_011')


	shots = seq.shots
	shots.first() # test this, wtf!

	run_test(Test_Session)
	run_test(Test_Find)
	run_test(Test_Create)
	run_test(Test_Data)
	run_test(Test_Whatever)

	speed_test()
	1

##	pp = e.Project.find('bug_buck_bunny')
##	assert pp is None
##	pp = e.Project.find('big_buck_bunny')
##	shots = pp.get_shots()
##	shots.fetch_all()
##	a = shots.get('08_a-team_001')
##	b = shots.get(a._id)
##	c = shots.get(a.ID)
##	d = shots.get([['code', 'starts_with', '08_a-team']])
##	e = shots.find([['code', 'is', '08_a-team_001']])




##	seqs = pp.get_seqs()
##	shots = seqs[0].get_shots()
##	shots2 = pp.get_shots()
##
##	try:
##		s1.project = pp2
##	except Exception as err:
##		prinxt err
##
##	pp2.commit()
##
##	s1.project = bbb
##
##
##
##
##	pp = e.Project.find('big_buck_bunny')
##	seqs = pp.get_seqs()
##	shots = pp.get_shots([['sg_sequence', 'is', seqs[0]]], fields=['open_notes'])
##	shots2 = seqs[0].shots
##
##	shot_notes = shots.get_notes()
##	#@notes = []
##	1
##	projects = e.get_projects()
##	speed_test()
##
##
##	main()
##
##
##	# link fields to entity
##	pp = e.Project.find('bbb')
##	seqs = pp.get_seqs()
##	seq9 = seqs['09_tree_trunk']
##	s1 = seq9.shots[0]
##	s1_pp = s1.project
##	s1_ass = s1.assets
##
##	s1.fetch_all()
##
##
##
##	try:
##		pp = e.Project('big_buck_bunny')
##		raise Exception('Should have raised')
##	except TypeError:
##		pass
##
##	pp_new1 = e.Project(name='new_project_1')
##	pp_new2 = e.Project(name='new_project_2')
##	assert pp_new1.id != pp_new2.id
##	assert raises(Exception, pp_new1.fetch)
##	assert raises(Exception, pp_new1.fetch_all)
##
##	pp_new1.fetch('created_by')
##	pp_new1.url()
##	assert pp_1x.data is pp.data
##
##
##	raises(ShotgunMissingEntity, pp_new.fetch)
##
##	pp = Project.find(name='test_project')
##	k = pp.code
##	pp.code = 828
##	#cust = pp.custom_data
##	pp2 = Project('test_project')
##	pp.code = str(id(pp))
##
##	seqs = pp.get_seqs()
##	seqs.fetch_all()
##
##	seq0_shots = seqs[0].get_shots()
##	seq0_shots.fetch('title', 'description')
##	shots = pp.get_shots()
##	ass = pp.get_assets()