# -*- coding: utf-8-*-
import os,sys
import os
os.environ['QSHOT_SQLITE'] = 'True'
os.environ['RUNNING_UNITTEST'] = 'True'

SESSION = {}
SQLITE = True
if SQLITE:
	os.environ['QSHOT_SQLITE'] = 'True'
import unittest
import qshot
sys.path.insert(0, os.path.dirname(__file__))
import _setup_testdata
import qshot.api as api
import qshot.sql.model_sqlite as m
import qshot.sql.session

from qshot.lib.helpers import assert_raises, run_test

class _fetchtst(unittest.TestCase):

	def __init__(self, x):
		super(_fetchtst, self).__init__(x)
		if not SESSION:
			self.startSession()
		self.data = SESSION['data']


	def startSession(self):
		"""Sets up a clean SqLite database and adds test data. We don't need to
		run this with every test method; only after running method that change the
		data"""
		if SQLITE:
			SESSION['session'] = qshot.sql.session.init(create=True)

		SESSION['data'] = _setup_testdata.project_seq_shots(commit=False)
		_setup_testdata.shots_with_tasks(SESSION['data'], commit=False)
		_setup_testdata.assets_with_tasks(SESSION['data'], commit=False)
		_setup_testdata.takes_with_versions(SESSION['data'], commit=True)


class Test_api__fetch_one_to_many(_fetchtst):
	def test_1assert_is_one_to_many(self):

		shots = api.find('Shot',
		                  project = self.data['project'],
		                  seqname = self.data['seq1'].code)
		shot = shots[0]

		assert_raises(api.SchemaError,
		              shot._fetch_one_to_many, 'code',
		              error_message_match = 'Found no property named*on table*')
		#shot._fetch_one_to_many('Sequence')

		assert_raises(api.SchemaError,
		              shot._fetch_one_to_many, 'Sequence',
		              backref_attr_on_parent = 'boom_bada_bing',
		              error_message=("Found no property named 'boom_bada_bing'"
		                             " on table 'Shot'"))

		assert_raises(api.SchemaError,
		              shot._fetch_one_to_many, 'Sequence',
		              backref_attr_on_parent = 'sequence',
		              error_message=("'Shot.sequence' is on the 'many' side of"
		                             " a one-to-many relationship"))

		assert_raises(api.SchemaError,
		              shot._fetch_one_to_many, 'Asset',
		              error_message=("'Shot.assets' is a 'many to many' relationship"))

##		shot._fetch_one_to_many('User',backref_attr_on_parent = 'created_by')
##		assert_raises(api.SchemaError,
##		              shot._fetch_one_to_many, 'User',
##		              backref_attr_on_parent = 'created_by',
##		              error_message=("'Shot.assets' is a 'many to many' relationship"))

		#shot._fetch_one_to_many('Version')

	def test_Entity__fetch_one_to_many(self):
		shots = api.find('Shot',
		                  project = self.data['project'],
		                  seqname = self.data['seq1'].code)
		shot = shots[0]
		shot._fetch_one_to_many('Sequence', backref_attr_on_parent='sequence')
		shot._fetch_one_to_many('Version')

	def test_EntityList_fetch_one_to_many(self):
		expect = ['seq1_shot1_anim1_t1_shoot',
		          'seq1_shot1_anim1_t1_denoise',
		          'seq1_shot1_anim1_t2_shoot',
		          'seq1_shot1_anim2_t1_shoot',
		          'seq1_shot1_anim2_t1_denoise',
		          'seq1_shot1_anim2_t1_cleanup',
		          'seq1_shot1_clean1_t1_shoot']

		[u'seq1_shot1_anim1_t1_denoise',
		 u'seq1_shot1_anim1_t1_shoot',
		 u'seq1_shot1_anim1_t2_shoot',
		 u'seq1_shot1_anim2_t1_cleanup',
		 u'seq1_shot1_anim2_t1_denoise',
		 u'seq1_shot1_anim2_t1_shoot',
		 u'seq1_shot1_clean1_t1_shoot']
		# get shots, then versions connected to shots in ShotList
		# This will use ShotList._fetch_one_to_many_1(), which puts
		# backref to the parent shot on each version
		shots1 = api.find('Shot',
		                  project = self.data['project'],
		                  seqname = self.data['seq1'].code)
		"""
		SELECT Version.id, Version.code, Version.created_by_str, Version.updated_by_str, Version.created_at, Version.updated_at, Version.retired, Version.projectname, Version.name, Version.shotname, Version.seqname, Version.step, Version.master, Version.layer, Version.status, Version.current, Version.source_in, Version.source_out, Version.length, Version.rotate, Version.path_root, Version.path_base, Version._thumbnail, Version.movie_path, Version.audio, Version.audio_offset, Version.oldest, Version.newest, Version.days, Version.age_difference, Version.size, Version.comment, Version._filetypes, Version._id_passes, Version._render_passes, Version._errors, Version.missing_frameranges, Version.updated_by_id, Version.created_by_id, Version.project_id, Version.shot_id, Version.sequence_id, Version.take_id
		FROM Version
		WHERE (Version.retired != 1 OR Version.retired IS NULL)
		AND Version.shot_id IN (1, 2, 3, 4, 5, 6, 7, 8, 9, 10)
		ORDER BY newest

		"""
		versions = shots1._fetch_one_to_many('Version')
		assert sorted([id(v) for v in versions]) \
		       == sorted([id(v) for v in shots1[0]._versions])

		assert [v.code for v in versions] == expect
		assert all([v._shot for v in versions])

		assert all([hasattr(s, '_versions') for s in shots1])
		assert sorted([id(v) for v in versions]) == \
		       sorted([id(v) for v in shots1[0]._versions])

##		# Get shots
##		shots2 = api.find('Shot', project=self.data['project'])
##		# what the FUCK is difference between
##		#   _fetch_one_to_many_1 / _DEPR_fetch_one2many_SHOTLIST_REFACTOR
##		#   _fetch_one_to_many
##		#   _fetch_one_to_many
##
##		versions2 = shots2._fetch_one_to_many('Version')
##
##		assert [v.code for v in versions2] == expect
##		assert all([v._shot for v in versions1])
##
##		# _fetch_one_to_many() has no backref
##		assert not any([getattr(s, '_versions', None) for s in shots2])
##
##		shots2
####		assert [v.code for v in shots2[0]._versions] == expect
####		assert [v._shot == shots2[0] for v in versions2]
##
##		self.startSession()
##
##		shots3 = api.find('Shot', project=self.data['project'])
##		versions3 = shots3.fetch_versions()
##		assert [v.code for v in versions3] == expect
##		assert [v.code for v in shots3[0]._versions] == expect
##		assert [v._shot == shots3[0] for v in versions3]
##
##		shots3
##

class test_Api_Take_fetch(_fetchtst):
	def test_takelist_versions(self):
		shot = api.find_one('Shot', id=self.data['shots1'][0].id)
		shot._fetch_many_to_many('Take')

	def test_takelist_versions(self):
		shot = api.find_one('Shot', id=self.data['shots1'][0].id)
		shot._fetch_many_to_many('Take')



class test_Api_Task_fetch(_fetchtst):
	def test_shot__sequences(self):
		shots = api.find('Shot', project=self.data['project'])
		seqs = shots.fetch_sequences() # calls _fetch_many_other_side
		assert seqs[0].id == self.data['seq1'].id
		assert seqs[1].id == self.data['seq2'].id


	def test_shot_get_single_task(self):
		shots = api.find('Shot', project=self.data['project'])
		assert all(['tasks' not in s for s in shots])

		tasks = shots[0].get_tasks_by_step('anim')
		assert len(tasks)==1
		assert tasks[0].code == 'seq1_shot1_anim'
		assert ['_tasks' not in s for s in shots] \
		       == [False, True, True, True, True, True, True, True, True, True]


	def test_fetch_tasks_on_shotlist(self): # unittest @iwueiwu
		# get shots
		for x,(y,v) in api.ENTITY_TYPES.items():
			y._call_counter = 0
			v._call_counter = 0
		api.ShotEntity._call_counter
		shots = api.find('Shot', project=self.data['project']) # x = shots[0]
		assert all(['_tasks' not in x.__dict__ for x in shots])
		assert all(['tasks'  not in x._KoLuMnS for x in shots])

		assert shots._call_counter == 1, shots[0]._call_counter == 10

		# then get tasks
		_inject_debug_data = object()
		tasks = shots.fetch_tasks(_inject_debug_data=_inject_debug_data)
		assert tasks._call_counter == 4 # one TaskList returned by fetch_tasks(); 3 shots have tasks
		assert len(tasks) == 11

		assert all(['_tasks' in x.__dict__ for x in shots])
		assert all(['tasks' in x._KoLuMnS for x in shots])

		shots2 = api.find('Shot', project=self.data['project'])
		shots2._debug_task_property = False
		tasks2 = shots2.tasks
		assert len(tasks2) == 11

		assert len(tasks) == len(tasks2)
		assert tasks[0] is not tasks2[0]
		assert tasks[0].id == tasks2[0].id


	def test_fetch_tasks_on_assetlist(self): # same as above, but with assets
		assets = api.find('Asset', project=self.data['project']) # x = assets[0]
		assert all(['_tasks' not in x.__dict__ for x in assets])
		assert all(['tasks'  not in x._KoLuMnS for x in assets])

		# then get tasks
		_inject_debug_data = object()
		tasks = assets.fetch_tasks(_inject_debug_data=_inject_debug_data)
		assert len(tasks) == 9

		assert all(['_tasks' in x.__dict__ for x in assets])
		assert all(['tasks' in x._KoLuMnS for x in assets])

		assets2 = api.find('Asset', project=self.data['project'])
		assets2._debug_task_property = False
		tasks2 = assets2.tasks
		assert len(tasks2) == 9

		assert len(tasks) == len(tasks2)
		assert tasks[0] is not tasks2[0]
		assert tasks[0].id == tasks2[0].id


	def test_fetch_tasks_on_shot(self):
		oneshot = api.find('Shot', id=self.data['shots1'][0].id)
		oneshot._debug_task_property =  False
		tasks1 = oneshot.fetch_tasks()

		oneshot2 = api.find('Shot', id=self.data['shots1'][0].id)
		oneshot2._debug_task_property =  False
		tasks2 = oneshot2.tasks
		assert tasks1[0].id == tasks2[0].id
		assert tasks1[0] is not tasks2[0]
		oneshot2._debug_task_property =  False
		assert tasks2[0] is oneshot2.tasks[0]


	# unittest 78393
	def test_fetch_tasks_on_asset(self): # same as above, but with assets
		# repeat, with assets
		oneasset = api.find('Asset', id=self.data['assets']['bobby'].id)
		oneasset._debug_task_property =  False

		# feth_tasks() calls reader._fetch_linked_tasks()
		tasks1 = oneasset.fetch_tasks() # calls

		oneasset2 = api.find('Asset', id=self.data['assets']['bobby'].id)
		oneasset2._debug_task_property =  False
		tasks2 = oneasset2.tasks
		assert tasks1[0].id == tasks2[0].id
		assert tasks1[0] is not tasks2[0]
		oneasset2._debug_task_property =  False
		assert tasks2[0] is oneasset2.tasks[0]


	def test_fetched_task__backref_shot(self):
		shot = api.find_one('Shot', id=self.data['shots1'][0].id)
		shot._debug_task_property =  False
		tasks = shot.tasks
		assert	all([t._shot==shot for t in tasks])


	def test_task_fetch_backref(self):
		data = {'shot': self.data['shots1'][0],
		        'shot_task': self.data['tasks']['seq1_shot1_anim'],
		        'asset': self.data['assets']['billy'],
		        'asset_task': self.data['tasks']['billy_design']}
		for ptype in ('shot','asset'):
			task = api.find_one('Task', id=data[ptype+'_task'].id)
			parent = getattr(task, ptype)
			assert parent is getattr(task, ptype)
			assert parent is getattr(task, '_'+ptype)
			assert parent is not data[ptype] # not persistent
			assert '_tasks' not in parent # task hasnt been added parent._tasks



def run():
	run_test(Test_api__fetch_one_to_many)
	run_test(test_Api_Take_fetch)
	run_test(test_Api_Task_fetch)

if __name__=='__main__':
	run()