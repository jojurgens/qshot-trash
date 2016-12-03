# -*- coding: utf-8-*-

import os
os.environ['RUNNING_UNITTEST'] = 'True'
os.environ['QSHOT_SQLITE'] = 'True'

import unittest, time
import qshot.api as api
import qshot.sql.model_sqlite as m
import qshot.sql.base as base
import qshot.api._base as api_base
import qshot.api.retire as retire
from qshot.lib.helpers import assert_raises, run_test

PROJECTNAME = 'PLOINK'

class _MakeLotsOfStuff(object):

	def create_stuff(self):
		tm = time.time()
		if os.environ['QSHOT_SQLITE']=='True':
			m.set_sqlite_session()

		self.project = m.Project(PROJECTNAME, status='active')
		self.seqs, self.shots = self.setup_seqs_shots(self.project)
		self.assets = self.setup_assets(self.project)
		self.users  = self.setup_users()
		self.tasks  = self.setup_tasks(self.project, self.users, self.seqs, self.shots, self.assets)

		self.shots['s1'].assets = [self.assets['ass1']]
		self.shots['s2'].assets = [self.assets['ass2']]
		self.shots['s3'].assets = [self.assets['ass1'], self.assets['ass2']]

		for record in self.tasks.values():
			record.add_to_session()
		self.project.commit()
		print 'setup database', round(time.time()-tm, 3)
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
		create = api.task.create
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
	create = _MakeLotsOfStuff().create_stuff()
	for k in ('project','seqs','shots','assets','users','tasks'):
		setattr(slef, k, getattr(create, k))

class test_Api_Task__old_test(unittest.TestCase):
	def setUp(self):
		_setUp(self)

	def test_link_type(self):
		# also tested in test_sql_model__task
		for t in self.tasks.values():
			if t.code.startswith('s'):
				assert t.link_type=='Shot'
			elif t.code.startswith('a'):
				assert t.link_type=='Asset'
			else:
				raise AssertionError('sskdjskjdksjdk')

	def test_change_link_type(self):
		task = api.task.create(self.assets['ass1'], step='DingDong', commit=True)
		assert task.id is not None
		assert task.link_type == 'Asset'

		task.asset = None
		assert task.link_type == 'Asset' # link_type isnt changed, should it?

		task.asset = self.assets['ass2']
		assert task.link_type == 'Asset'

		task.shot = self.shots['s1']
		assert task.link_type == 'Asset' # link_type still not changed, it definitively should


	def test_binary_expressions(self): # move to QuerySet test?
		anim = api.find('Task', m.Task.step=='anim')
		anim.execute()
		assert [x.code for x in anim] == [u's1_anim', u's2_anim', u's3_anim']

		anim_frank = api.find('Task', m.Task.step=='anim', m.Task.usernames=='frank')
		anim_ollie = api.find('Task', m.Task.step=='anim', m.Task.usernames=='ollie')
		assert len(anim_frank) == 2
		assert len(anim_ollie) == 1
		assert anim_frank[0].id == self.tasks['s1_anim'].id

	def test_1_keywords(self): # move to QuerySet test?
		anim = api.find('Task', step='anim')
		anim.execute()

		assert [x.code for x in anim] == [u's1_anim', u's2_anim', u's3_anim']

		anim_frank = api.find('Task', step='anim', usernames='frank')
		assert len(anim_frank) == 2
		assert anim_frank[0].id == self.tasks['s1_anim'].id


	def test_mix_keywords_binary(self): # move to QuerySet test?
		anim_frank = api.find('Task', m.Task.usernames=='frank',
		                        step='anim',)
		assert len(anim_frank) == 2
		assert anim_frank[0].id is self.tasks['s1_anim'].id


class test_Api_Shots_filtered_by_tasks(unittest.TestCase):
	def setUp(self):
		_setUp(self)

	def make_filters(self, filters):
		""" For example ::

		  self.make_filters([[['status', 'is', ['fin']], ['step', 'is', 'anim']],
							 [['status', 'is', ['wtg']], ['step', 'is', 'comp']]])

		  # Result:
		  {'Task': {'conditions': [{'conditions': [['status', 'is', ['fin']],
		                                           ['step', 'is', 'anim'],
												   ['projectname', 'is', u'test_project'],
												   ['link_type', 'is', 'Shot']],
		                           'operator': 'and'},
								   {'conditions': [['status', 'is', ['fin']],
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
			shabab = {'operator': 'and',
				      'conditions': [['projectname', 'is', PROJECTNAME],
			                         ['link_type', 'is', 'Shot']]}
			shabab['conditions'].extend(entry)
			conditions.append(shabab)
		return {'Task': {'operator': 'all',
		                 'conditions': conditions}}


	def test_single_status_filters(self):
		# single status - filter by anim=fin
		filters = self.make_filters([[['step', 'is', 'anim'],
		                              ['status', 'is', ['fin']]]])
		result = api.find('Shot', qq_linked=filters)
		assert [x.code for x in result] == ['s2', 's3']

		user_filter = ['task_assignees', 'is',  [{'id': 0, 'shortname': 'frank'}]]
		filters['Task']['conditions'][0]['conditions'].append(user_filter)

		result2 = api.find('Shot', qq_linked=filters)
		assert [x.code for x in result2] == ['s2']


	def test_multi_status_filters(self):
		# multi status - filter by comp=wtg or rdy
		filters = self.make_filters([[['step', 'is', 'comp'],
		                              ['status', 'is', ['wtg','rdy']]]])
		result = api.find('Shot', qq_linked=filters)
		assert [x.code for x in result] == ['s1', 's2']


	def test_multi_tasks__all(self):
		filters = self.make_filters([[['step', 'is', 'anim'], ['status', 'is', ['fin']]],
		                             [['step', 'is', 'comp'], ['status', 'is', ['wtg']]]])
		result = api.find('Shot', qq_linked=filters)
		assert [x.code for x in result] == ['s2']


	def test_multi_tasks__any(self):
		filters = \
		    self.make_filters([[['step', 'is', 'light'], ['status', 'is', ['wtg']]],
		                       [['step', 'is', 'comp'],  ['status', 'is', ['wtg']]]])
		assert	api.find('Shot', qq_linked=filters) == []

		filters['Task']['operator'] = 'any'
		result = api.find('Shot', qq_linked=filters)
		assert [x.code for x in result] == ['s1', 's2']


def run(coverage=False):
	if coverage:
		from qshot import Path
		import coverage
		cov_dir = Path(__file__).parent / 'coverage/test_data'
		cov_dir.mkdir()
		cov_dir = str(cov_dir)
		cov = coverage.coverage()
		cov.start()

	#doctest.testmod(m=qpath, verbose=False)

	run_test(test_Api_Task__old_test)
	run_test(test_Api_Shots_filtered_by_tasks)

	if coverage:
		cov.stop()
		cov.html_report(directory=cov_dir)
		Path(cov_dir).startfile()



if __name__=='__main__':
	run(coverage=False)