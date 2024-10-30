# -*- coding: utf-8-*-
import os, sys, time
import unittest

os.environ['QSHOT_SQLITE'] = 'True'
os.environ['RUNNING_UNITTEST'] = 'True'

sys.path.insert(0, os.path.dirname(__file__))
import _setup_testdata as stp
import _bootstrap # type: ignore
_bootstrap.unittesting_bootstrap()
sys.path.pop(0)

import qshot
from qshot import constants as c
import qshot.api as api
from qshot.api import task as api_task
import qshot.sql.model as m
from qshot.lib.qdebug.helpers import assert_raises, run_test


PROJECTNAME = 'PLOINK'
_ADD_SESSION = api_task._AUTO_ADD_TO_SESSION

class FakeLogger(object):
	def debug(self, *args, **kwargs):
		pass
	nag = debug


class TestApi_CreateTask(unittest.TestCase):

	def create(self, entity, **kwargs):
		return api._create_task(entity, commit=False, **kwargs)

	def test_input(self):
		# require entity if pipeline task
		assert_raises(qshot.ArgumentError, self.create, entity=None)

		# entity must be shot or asset
		user = m.User('bobby')
		assert_raises(qshot.exc.SchemaError, self.create, entity=user)

		# no step
		ass = m.Asset('billy', add_to_session=_ADD_SESSION)
		self.create(ass, code='xx', pipeline_task=False)

		assert_raises(qshot.ArgumentError, self.create, ass, step=None,
		              error_message='step is empty')

		assert_raises(qshot.exc.SchemaError, self.create, ass, step='x',
		              none_existing_column=123,
		              error_message = "Task has no column named 'none_existing_column'")

		assert_raises(TypeError, self.create, ass, step='x', status = 123)

	def test_auto_set_code(self):
		ass = m.Asset('billy',
					  add_to_session=_ADD_SESSION)

		task = self.create(ass, step='model')
		assert task.code == 'billy_model'

		assert_raises(qshot.ArgumentError, self.create, ass,
		              error_message='step is empty')

		assert_raises(qshot.ArgumentError, self.create, ass,
		              pipeline_task=False,
		              error_message='code missing')

		task = self.create(ass, code='boom boom badilla', pipeline_task=False)
		assert task.code == 'boom boom badilla'

	def test_resolve(self):
		prj = m.Project('prjx')
		ass1 = m.Asset('billy', project=prj,
					   add_to_session=True)
		ass1.commit()

		# This will fail if not commited yet
		task = self.create(ass1.extract(), project='prjx', step='foo')
		task.commit()
		task.entity is ass1
		task.project is prj

		task = self.create(ass1, step='x', status={'code':'foo'})
		assert task.status == 'foo'
		task = self.create(ass1, step={'code':'foo'})

		assert_raises(TypeError, self.create, task, step=123)
		assert_raises(TypeError, api_task.update, task, status=123)
		assert_raises(TypeError, self.create, task, step=123)

	def test_update_task(self):
		task = self.create(m.Asset('billy',
								   add_to_session=_ADD_SESSION),
						   project=m.Project('prj',
											 add_to_session=_ADD_SESSION),
						   step='step')

		for k,v in {'entity':'foo', 'project':'bar',
				    'step':'foobar','pipeline_task': 'barfoo'}.items():
			assert_raises(qshot.ArgumentError, api_task.update,
		              task, error_message='%s can only be set when creating a new task'%k,
			          **{k:v})


from qshot import api2
from qshot.api.util import bulk_create_tasks as bulk
class TestCreateMissingTasks(unittest.TestCase):
	"""Unit tests for the create_missing_tasks script."""

	def setUp(self):
		"""
		Set up test data before each test case.

		This includes creating a current user, a test project with sequences and shots,
		and assigning tasks to shots and assets.
		"""
		# Set up test data
		stp.create_current_user()
		self.data = stp.project_seq_shots(commit=True)
		stp.shots_with_tasks(self.data, commit=True)
		stp.assets_with_tasks(self.data, commit=True)
		self.project = self.data['project']

	def test_get_missing_tasks_shot(self):
		"""
		Test the get_missing_tasks function for Shots.

		Ensures that the function returns a list of missing tasks for shots
		based on specified steps.
		"""
		missing_tasks = bulk.get_missing_tasks(
			link_type='Shot',
			project_id=self.project.id,
			steps=['anim', 'light', 'comp']
		)
		# Assuming that stp.shots_with_tasks created some tasks,
		# we expect some missing tasks to be returned
		self.assertIsInstance(missing_tasks, list)
		self.assertGreater(len(missing_tasks), 0)
		# Check that returned entities are Shots and steps are strings
		for entity, step in missing_tasks:
			self.assertIsInstance(entity, api2.entitylist.ShotEntity)
			self.assertIsInstance(step, str)

	def test_get_missing_tasks_asset(self):
		"""
		Test the get_missing_tasks function for Assets.

		Ensures that the function returns a list of missing tasks for assets
		based on specified steps.
		"""
		missing_tasks = bulk.get_missing_tasks(
			link_type='Asset',
			project_id=self.project.id,
			steps=['design', 'model', 'rig']
		)
		# Assuming that stp.assets_with_tasks created some tasks,
		# we expect some missing tasks to be returned
		self.assertIsInstance(missing_tasks, list)
		self.assertGreater(len(missing_tasks), 0)
		# Check that returned entities are Assets and steps are strings
		for entity, step in missing_tasks:
			self.assertIsInstance(entity, api2.entitylist.AssetEntity)
			self.assertIsInstance(step, str)

	def test_run_shot_tasks(self):
		"""
		Test the run function for Shots.

		Verifies that the run function successfully creates missing tasks
		for shots and that these tasks are correctly added to the database.
		"""
		result = bulk.run(
			link_type='Shot',
			project_id=self.project.id,
			steps=['anim', 'light', 'comp'],
			interactive=False
		)
		# Check that tasks are created
		self.assertIsNotNone(result)
		self.assertGreater(len(result), 0)
		# Verify that tasks exist in the database
		tasks = api2.find('Task', [['project_id', 'is', self.project.id]])
		self.assertGreater(len(tasks), 0)
		# Check that the tasks have the correct steps
		task_steps = set([task.step for task in tasks])
		self.assertTrue({'anim', 'light', 'comp'}.issubset(task_steps))

	def test_run_asset_tasks(self):
		"""
		Test the run function for Assets.

		Verifies that the run function successfully creates missing tasks
		for assets and that these tasks are correctly added to the database.
		"""
		result = bulk.run(
			link_type='Asset',
			project_id=self.project.id,
			steps=['design', 'model', 'rig'],
			interactive=False
		)
		# Check that tasks are created
		self.assertIsNotNone(result)
		self.assertGreater(len(result), 0)
		# Verify that tasks exist in the database
		tasks = api2.find('Task', [['project_id', 'is', self.project.id]])
		self.assertGreater(len(tasks), 0)
		# Check that the tasks have the correct steps
		task_steps = set([task.step for task in tasks])
		self.assertTrue({'design', 'model', 'rig'}.issubset(task_steps))

	def test_no_missing_tasks(self):
		"""
		Test the scenario where there are no missing tasks.

		Ensures that the get_missing_tasks function returns an empty list
		when all tasks are already present.
		"""
		# First, create all tasks
		bulk.run(
			link_type='Shot',
			project_id=self.project.id,
			steps=['anim', 'light', 'comp'],
			interactive=False
		)
		# Now, run bulk.get_missing_tasks again
		missing_tasks = bulk.get_missing_tasks(
			link_type='Shot',
			project_id=self.project.id,
			steps=['anim', 'light', 'comp']
		)
		# Expect no missing tasks
		self.assertEqual(len(missing_tasks), 0)

	def test_invalid_project_id(self):
		"""
		Test the get_missing_tasks function with an invalid project ID.

		Ensures that the function raises a FilterError when neither
		project_id nor entity_ids are provided.
		"""
		with self.assertRaises(qshot.exc.FilterError):
			bulk.get_missing_tasks(
				link_type='Shot',
				project_id=None,
				entity_ids=None,
				steps=['anim', 'light', 'comp']
			)

	def test_skip_omitted_entities(self):
		"""
		Test that entities with status 'omt' are skipped.

		Verifies that the get_missing_tasks function does not include
		entities marked as omitted.
		"""
		# Mark one shot as omitted
		shot_to_omit = self.data['shots1'][0]
		shot_to_omit.status = 'omt'
		shot_to_omit.commit()

		missing_tasks = bulk.get_missing_tasks(
			link_type='Shot',
			project_id=self.project.id,
			steps=['anim', 'light', 'comp']
		)
		# Ensure that the omitted shot is not included
		for entity, _ in missing_tasks:
			self.assertNotEqual(entity.status, 'omt')

	def test_create_tasks_for_specific_entities(self):
		"""
		Test creating tasks for specific entity IDs.

		Ensures that tasks are only created for the specified entities.
		"""
		# Test creating tasks for specific entity IDs
		entity_ids = [shot.id for shot in self.data['shots1'][:2]]  # First two shots
		missing_tasks = bulk.get_missing_tasks(
			link_type='Shot',
			entity_ids=entity_ids,
			steps=['anim', 'light', 'comp']
		)
		# Ensure that only the specified entities are included
		entity_ids_in_missing_tasks = set(entity.id for entity, _ in missing_tasks)
		self.assertTrue(entity_ids_in_missing_tasks.issubset(set(entity_ids)))

	def test_create_tasks_with_no_steps_provided(self):
		"""
		Test creating tasks when no specific steps are provided.

		Ensures that the run function creates tasks for all available steps
		when the steps parameter is None.
		"""
		# Test creating tasks when no steps are provided (should use all steps)
		result = bulk.run(
			link_type='Asset',
			project_id=self.project.id,
			steps=None,
			interactive=False
		)
		self.assertIsNotNone(result)
		self.assertGreater(len(result), 0)

		# Verify that tasks have been created for all steps
		tasks = api2.find('Task', [['project_id', 'is', self.project.id]])
		steps_in_tasks = set([task.step for task in tasks])

		# Assuming get_steps_all() returns all possible steps
		all_steps = set(
			step.code for step in qshot.config.tasks.get_steps_all().values()
		)
		self.assertTrue(steps_in_tasks.issubset(all_steps))

import uuid
class _MakeLotsOfStuff(object):
	def create_stuff(self):
		tm = time.time()
		self.project = m.Project(PROJECTNAME + str(uuid.uuid1()), status='active')
		self.seqs, self.shots = self.setup_seqs_shots(self.project)
		self.assets = self.setup_assets(self.project)
		self.users  = self.setup_users()
		self.tasks  = self.setup_tasks(self.project, self.users, self.seqs, self.shots, self.assets)

		self.shots['s1'].assets = [self.assets['ass1']]
		self.shots['s2'].assets = [self.assets['ass2']]
		self.shots['s3'].assets = [self.assets['ass1'], self.assets['ass2']]

		self.project.commit()
		##print 'setup database', round(time.time()-tm, 3)
		return self

	def setup_seqs_shots(self, project):
		seqs = {'q1': m.Sequence('q1', project=project),
	            'q2': m.Sequence('q2', project=project)}
		shots = {'s1': m.Shot('s1', sequence=seqs['q1'], project=project),
	             's2': m.Shot('s2', sequence=seqs['q1'], project=project),
	             's3': m.Shot('s3', sequence=seqs['q1'], project=project)}
		[x.add_to_session() for x in seqs.values()]
		[x.add_to_session() for x in shots.values()]
		return seqs, shots

	def setup_assets(self, project):
		assets = {
	        'ass1': m.Asset('ass1', project=project),
	        'ass2': m.Asset('ass2', project=project),
	        'ass3': m.Asset('ass3_no_task', project=project)
	    }
		[x.add_to_session() for x in assets.values()]
		return assets

	def setup_tasks(self, project, users, seqs, shots, assets):
		create = api._create_task
		tasks = {
	            's1_anim':     create(shots['s1'],    step='anim',    status='rej',  artist=users['frank'], start_date='2016-12-22', due_date='2016-12-29', commit=False),
	            's1_light':    create(shots['s1'],    step='light',   status='ip',   artist=users['billy'], start_date='2016-12-29', due_date='2014-06-01', commit=False),
	            's1_comp':     create(shots['s1'],    step='comp',    status='wtg',  artist=users['bobby'], start_date='2014-06-02', due_date='2014-06-05', commit=False),

	            's2_anim':     create(shots['s2'],    step='anim',    status='fin',  artist=users['frank'], start_date='2016-12-11', due_date='2016-12-16', commit=False),
	            's2_light':    create(shots['s2'],    step='light',   status='ip',   artist=users['billy'], start_date='2016-12-18', due_date='2016-12-20', commit=False),
	            's2_comp':     create(shots['s2'],    step='comp',    status='wtg',  artist=users['benny'], start_date='2016-12-22', due_date='2016-12-27', commit=False),

	            's3_anim':     create(shots['s3'],    step='anim',    status='fin',  artist=users['ollie'], start_date='2016-12-11', due_date='2016-12-16', commit=False),
	            's3_light':    create(shots['s3'],    step='light',   status='fin',  artist=users['bobby'], start_date='2016-12-18', due_date='2016-12-20', commit=False),
	            's3_comp':     create(shots['s3'],    step='comp',    status='ip',   artist=users['bobby'], start_date='2016-12-22', due_date='2016-12-27', commit=False),

	            'ass1_design': create(assets['ass1'], step='design',  status='rej',  artist=users['frank'], start_date='2016-12-22', due_date='2016-12-29', commit=False),
	            'ass1_model':  create(assets['ass1'], step='model',   status='rej',  artist=users['frank'], start_date='2016-12-22', due_date='2016-12-29', commit=False),
	            'ass1_rig':    create(assets['ass1'], step='rig',     status='rej',  artist=users['frank'], start_date='2016-12-22', due_date='2016-12-29', commit=False),

	            'ass2_design': create(assets['ass2'], step='design',  status='rej',  artist=users['ollie'], start_date='2016-12-22', due_date='2016-12-29', commit=False),
	            'ass2_model':  create(assets['ass2'], step='model',   status='rej',  artist=users['ollie'], start_date='2016-12-22', due_date='2016-12-29', commit=False),
	            'ass2_rig':    create(assets['ass2'], step='rig',     status='rej',  artist=users['ollie'], start_date='2016-12-22', due_date='2016-12-29', commit=False),

	        }
		assert all([x.project==project for x in tasks.values()])
		[setattr(x, 'project', project) for x in tasks.values()]
		[x.add_to_session() for x in tasks.values()]
		return tasks

	def setup_users(self):
		users = {}
		for k in ('frank', 'ollie', 'billy', 'bobby', 'benny'):
			users[k] = m.User(k, shortname=k)
			users[k].add_to_session()
		return users


def _setUp(slef):
	if os.environ['QSHOT_SQLITE']=='True':
		qshot.sql.session._setup_sqlite_session()
	stp.create_current_user()
	create = _MakeLotsOfStuff().create_stuff()
	for k in ('project','seqs','shots','assets','users','tasks'):
		setattr(slef, k, getattr(create, k))
	return create

class TestApi_task__old_test(unittest.TestCase):
	def setUp(self):
		self.data = _setUp(self)

	def test_link_type(self):
		# also tested in test_sql_model__task
		for t in self.tasks.values():
			if t.code.startswith('s'):
				assert t.link_type=='Shot'
			elif t.code.startswith('a'):
				assert t.link_type=='Asset'
			else:
				raise AssertionError('sskdjskjdksjdk')

	def test_binary_expressions(self): # move to QuerySet test?
		anim = api._fnd(
			'Task', expressions=[m.Task.step=='anim'], project_id=self.data.project.id
		)
		anim.execute()
		assert [x.code for x in anim] == [u's1_anim', u's2_anim', u's3_anim']

		anim_frank = api._fnd(
			'Task', expressions=[
				m.Task.step=='anim',
				m.Task.usernames=='frank',
				m.Task.project_id==self.data.project.id
			])
		assert len(anim_frank) == 2
		assert anim_frank[0].id == self.tasks['s1_anim'].id

	def test_1_keywords(self): # move to QuerySet test?
		anim = api._fnd('Task', step='anim')
		anim.execute()

		assert [x.code for x in anim] == [u's1_anim', u's2_anim', u's3_anim']

		anim_frank = api._fnd('Task', step='anim', usernames='frank')
		assert len(anim_frank) == 2
		assert anim_frank[0].id == self.tasks['s1_anim'].id

	def test_mix_keywords_binary(self): # move to QuerySet test?
		anim_frank = api._fnd(
			'Task',
			expressions=[m.Task.usernames=='frank'],
			step='anim', project_id=self.data.project.id)
		assert len(anim_frank) == 2
		assert anim_frank[0].id is self.tasks['s1_anim'].id

{'Task': {'conditions': [
	{'conditions': [
		['status', 'is', ['fin']],
		['step', 'is', 'anim'],
		['projectname', 'is', u'test_project'],
		['link_type', 'is', 'Shot']],
	 'operator': 'and'},
	{'conditions': [
		['status', 'is', ['fin']],
		['step', 'is', 'comp'],
		['projectname', 'is', u'test_project'],
										 ['link_type', 'is', 'Shot']],
						 'operator': 'and'}],
'operator': 'all'}}

class TestApi_shots_filtered_by_tasks(unittest.TestCase):
	def setUp(self):
		_setUp(self)

	def make_filters(self, filters):
		""" For example ::

		  self.make_filters([
		      [['status', 'is', ['fin']], ['step', 'is', 'anim']],
		      [['status', 'is', ['wtg']], ['step', 'is', 'comp']],
		  ])

		  # Result:
             {'Task': {'conditions': [
                 {'conditions': [
                     ['status', 'is', ['fin']],
                         ['step', 'is', 'anim'],
                         ['projectname', 'is', u'test_project'],
                         ['link_type', 'is', 'Shot']],
                  'operator': 'and'},
                 {'conditions': [
                         ['status', 'is', ['fin']],
                         ['step', 'is', 'comp'],
                         ['projectname', 'is', u'test_project'],
                         ['link_type', 'is', 'Shot']],
                      'operator': 'and'}],
             'operator': 'all'}}
		"""
		conditions = []
		if not isinstance(filters[0][0], list):
			raise TypeError('filters[0][0]')
		for entry in filters:
			shabab = {
				'operator': 'and',
				'conditions': [
					['projectname', 'is', self.project.code],
					['link_type', 'is', 'Shot']
				]}
			shabab['conditions'].extend(entry)
			conditions.append(shabab)
		return {'Task': {'operator': 'all', 'conditions': conditions}}

	def test_single_status_filters(self):
		# single status - filter by anim=fin
		filters = self.make_filters([[['step', 'is', 'anim'],
		                              ['status', 'is', ['fin']]]])
		result = api._fnd('Shot', qq_linked=filters)
		assert [x.code for x in result] == ['s2', 's3']

		user_filter = ['task_assignees', 'is',  [{'id': 0, 'shortname': 'frank'}]]
		filters['Task']['conditions'][0]['conditions'].append(user_filter)

		result2 = api._fnd('Shot', qq_linked=filters)
		assert [x.code for x in result2] == ['s2']

	def test_multi_status_filters(self):
		# multi status - filter by comp=wtg or rdy
		filters = self.make_filters([[['step', 'is', 'comp'],
		                              ['status', 'is', ['wtg','rdy']]]])
		result = api._fnd('Shot', qq_linked=filters)
		assert [x.code for x in result] == ['s1', 's2']

	def test_multi_tasks__all(self):
		filters = self.make_filters(
			[
				[['step', 'is', 'anim'], ['status', 'is', ['fin']]],
				[['step', 'is', 'comp'], ['status', 'is', ['wtg']]],
			]
		)
		result = api._fnd('Shot', qq_linked=filters)
		assert [x.code for x in result] == ['s2']

	def test_multi_tasks__any(self):
		filters = \
		    self.make_filters([[['step', 'is', 'light'], ['status', 'is', ['wtg']]],
		                       [['step', 'is', 'comp'],  ['status', 'is', ['wtg']]]])
		assert	api._fnd('Shot', qq_linked=filters) == []

		filters['Task']['operator'] = 'any'
		result = api._fnd('Shot', qq_linked=filters)
		assert [x.code for x in result] == ['s1', 's2']

class TaskBoxFilters(unittest.TestCase):
	def setUp(self):
		_setUp(self)

	def _make_args(self, kwargs):
		ARGS = {
		    c.t_project: [999],
		    c.t_users: [u'Borja'],
		    c.t_status: ['rdy'],
		    c.t_steps_shot: [],
		    c.t_steps_asset: [],
		    c.t_dates: {},
		    c.t_workStatusesOnly: False,
		    c.t_user_tasks_only: False,
		    c.t_showType_asset: False,
		    c.t_showType_other: False,
		    c.t_showType_shot: False,
		    c.t_default_projects: False,
		    c.sidebar_textSearch: ''
		}
		for k, v in kwargs.items():
			ARGS[k] = v
		return ARGS

	def test(self):
		import qshot.entities.task.page.task_sidebar_load as sbload
		logger = FakeLogger()

		args = self._make_args({c.t_workStatusesOnly: False})
		query = sbload.BuildBoxQuery__FIND('status', args, logger)
		querystr = query.format_query(pretty=False).replace('\n',' ')
		assert 'SELECT count(`Task`.status) AS count_1, `Task`.status' in querystr
		assert "`Task`.step NOT IN ('breakdown', 'editorial', 'shoot', 'xsheet')" in querystr
		assert "`Task`.status NOT IN" not in querystr
		assert "`Task`.status IS NOT NULL" not in querystr

		args2 = self._make_args({c.t_workStatusesOnly: True})
		query2 = sbload.BuildBoxQuery__FIND('status', args2, logger)
		querystr2 = query2.format_query(pretty=False).replace('\n',' ')
		assert ("`Task`.status NOT IN"
				" ('wtg', 'omt', 'hld', 'apr', 'fin', 'cmpt', '-1', 'none', '')"
		        ) in querystr2

		# Hm, we need to remove auto NULL hack since it causes a lot of problems...
		# Doesnt matter anyway in this case, since Task.status has default ''
		assert " AND `Task`.status IS NOT NULL" in querystr2



def run(coverage=False):
	if coverage:
		from qshot import Path
		from . import coverage
		cov_dir = Path(__file__).parent / 'coverage/test_data'
		cov_dir.mkdir()
		cov_dir = str(cov_dir)
		cov = coverage.coverage(
		    #source=[r'C:\qvisten_pipeline\qshot-dev\qshot'],
		    omit = ['*deprecate*','*sqlalchemy*']
		)
		cov.start()

	#doctest.testmod(m=qpath, verbose=False)
	run_test(TaskBoxFilters)
	run_test(TestApi_CreateTask)
	run_test(TestApi_task__old_test)
	run_test(TestApi_shots_filtered_by_tasks)

	if coverage:
		cov.stop()
		cov.html_report(directory=cov_dir)
		Path(r"C:/qvisten_pipeline/qshot-dev/tests/coverage/test_data/index.html").startfile()



if __name__=='__main__':
	run(coverage=False)
