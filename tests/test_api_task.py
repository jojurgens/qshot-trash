# -*- coding: utf-8-*-

import os
os.environ['QSHOT_SQLITE'] = 'True'
os.environ['RUNNING_UNITTEST'] = 'True'

import unittest, time
import qshot.api as api
import qshot.sql.model_sqlite as m
import qshot.sql.base as base
import qshot.api._base as api_base
import qshot.api.retire as retire
from qshot.lib.helpers import assert_raises, run_test

FANCY_FIND = True

def setup_users():
	users = {}
	for k in ('frank', 'ollie', 'billy', 'bobby', 'benny'):
		users[k] = m.User(k, shortname=k)
		users[k].add_to_session()
	return users

def setup_seqs_shots(project):
	seqs = {
        'q1': m.Sequence('q1', project=project),
        'q2': m.Sequence('q2', project=project)}

	shots = {
        's1': m.Shot('s1', sequence=seqs['q1'], project=project),
        's2': m.Shot('s2', sequence=seqs['q1'], project=project),
        's3': m.Shot('s3', sequence=seqs['q1'], project=project)
        }
	[x.add_to_session() for x in seqs.values()]
	[x.add_to_session() for x in shots.values()]
	return seqs, shots


def setup_assets(project):
	assets = {
	    'ass1': m.Asset('ass1', project=project),
	    'ass2': m.Asset('ass2', project=project),
	    'ass3': m.Asset('ass3_no_task', project=project)
	}
	[x.add_to_session() for x in assets.values()]
	return assets

def setup_tasks(project, users, seqs, shots, assets):
	tasks = {
		    's1_anim':   api.task.create(shots['s1'], step='anim',  status='rej',  artist=users['frank'], start_date='2014-05-22', due_date='2014-05-29', commit=False),
		    's1_light':  api.task.create(shots['s1'], step='light', status='ip',   artist=users['billy'], start_date='2014-05-29', due_date='2014-06-01', commit=False),
		    's1_comp':   api.task.create(shots['s1'], step='comp',  status='wtg',  artist=users['bobby'], start_date='2014-06-02', due_date='2014-06-05', commit=False),

		    's2_anim':   api.task.create(shots['s2'], step='anim',  status='fin',  artist=users['frank'], start_date='2014-05-11', due_date='2014-05-16', commit=False),
		    's2_light':  api.task.create(shots['s2'], step='light', status='ip',   artist=users['billy'], start_date='2014-05-18', due_date='2014-05-20', commit=False),
		    's2_comp':   api.task.create(shots['s2'], step='comp',  status='wtg',  artist=users['benny'], start_date='2014-05-22', due_date='2014-05-27', commit=False),

		    's3_anim':   api.task.create(shots['s3'], step='anim',  status='fin',  artist=users['ollie'], start_date='2014-05-11', due_date='2014-05-16', commit=False),
		    's3_light':  api.task.create(shots['s3'], step='light', status='fin',  artist=users['bobby'], start_date='2014-05-18', due_date='2014-05-20', commit=False),
		    's3_comp':   api.task.create(shots['s3'], step='comp',  status='ip',   artist=users['bobby'], start_date='2014-05-22', due_date='2014-05-27', commit=False),

	        'ass1_design': api.task.create(assets['ass1'], step='design',  status='rej',  artist=users['frank'], start_date='2014-05-22', due_date='2014-05-29', commit=False),
	        'ass1_model':  api.task.create(assets['ass1'], step='model',   status='rej',  artist=users['frank'], start_date='2014-05-22', due_date='2014-05-29', commit=False),
	        'ass1_rig':    api.task.create(assets['ass1'], step='rig',     status='rej',  artist=users['frank'], start_date='2014-05-22', due_date='2014-05-29', commit=False),

	        'ass2_design': api.task.create(assets['ass2'], step='design',  status='rej',  artist=users['ollie'], start_date='2014-05-22', due_date='2014-05-29', commit=False),
	        'ass2_model':  api.task.create(assets['ass2'], step='model',   status='rej',  artist=users['ollie'], start_date='2014-05-22', due_date='2014-05-29', commit=False),
	        'ass2_rig':    api.task.create(assets['ass2'], step='rig',     status='rej',  artist=users['ollie'], start_date='2014-05-22', due_date='2014-05-29', commit=False),

		}
	[x.add_to_session() for x in tasks.values()]
	return tasks

def setup_data(self):
	tm = time.time()
	m.set_sqlite_session()

	self.project = m.Project('test_project', status='active')
	self.seqs, self.shots = setup_seqs_shots(self.project)
	self.assets = setup_assets(self.project)
	self.users = setup_users()
	self.tasks = setup_tasks(self.project, self.users, self.seqs, self.shots, self.assets)

	self.shots['s1'].assets = [self.assets['ass1']]
	self.shots['s2'].assets = [self.assets['ass2']]
	self.shots['s3'].assets = [self.assets['ass1'], self.assets['ass2']]

	for record in self.tasks.values():
		record.add_to_session()
	self.project.commit()
	print 'setup database', round(time.time()-tm, 3)

"""
##		    'ass1_design':  api.task.create(assets['ass1'], step='design',  status='fin', start_date='2014-05-08', due_date='2014-05-11', artist=users['john'], commit=False),
##		    'ass1_model':   api.task.create(assets['ass1'], step='model',   status='fin', start_date='2014-05-12', due_date='2014-05-18', artist=users['john'], commit=False),
##		    'ass1_texture': api.task.create(assets['ass1'], step='texture', status='ip',  start_date='2014-05-19', due_date='2014-05-22', artist=users['bobby'], commit=False),
##		    'ass1_shading': api.task.create(assets['ass1'], step='shading', status='ip',  start_date='2014-05-20', due_date='2014-05-22', artist=users['bobby'], commit=False),
##		    'ass1_rig':     api.task.create(assets['ass1'], step='rig',     status='ip',  start_date='2014-05-21', due_date='2014-05-29', artist=users['marc'], commit=False),
##
##		    'ass2_design':  api.task.create(assets['ass2'], step='design',  status='fin', start_date='2014-05-12', due_date='2014-05-13', artist=users['frank'], commit=False),
##		    'ass1_model':   api.task.create(assets['ass2'], step='model',   status='fin', start_date='2014-05-12', due_date='2014-05-21', artist=users['frank'], commit=False),
##		    'ass1_texture': api.task.create(assets['ass2'], step='texture', status='ip',  start_date='2014-05-26', due_date='2014-05-30', artist=users['ollie'], commit=False),
##		    'ass1_shading': api.task.create(assets['ass2'], step='shading', status='ip',  start_date='2014-05-29', due_date='2014-06-03', artist=users['bobby'], commit=False),
##		    'ass1_rig':     api.task.create(assets['ass2'], step='rig',     status='ip',  start_date='2014-05-28', due_date='2014-06-07', artist=users['marc'], commit=False),
"""
RAW_QUERIES = True
class test_Api_Task(unittest.TestCase):

	def setUp(self):
		setup_data(self)

	def find(self, *args, **kwargs):
		entlist = api.find(*args, **kwargs)
		# execute() doesnt work with sqlite
		records = entlist.records
		raw = entlist.execute()._raw
		if records and not raw:
			raise Exception('hahahaha')#entlist.execute()
		if RAW_QUERIES:
			return raw
		else:
			return records


	def test_binary_expressions(self):
		anim = self.find('Task', m.Task.step=='anim')
		assert [x.code for x in anim] == [u's1_anim', u's2_anim', u's3_anim']

		anim_frank = self.find('Task', m.Task.step=='anim', m.Task.usernames=='frank')
		anim_ollie = self.find('Task', m.Task.step=='anim', m.Task.usernames=='ollie')
		assert len(anim_frank) == 2
		assert len(anim_ollie) == 1
		if RAW_QUERIES:
			assert anim_frank[0].id == self.tasks['s1_anim'].id
		else:
			assert anim_frank[0] is self.tasks['s1_anim']

		try:
			"""in_() not yet supported for relationships.  For a simple many-to-one,
			use in_() against the set of foreign key values.')"""
			anim_frank2 = self.find('Task', m.Task.step=='anim',
			                         m.Task.users.in_([self.users['frank'].id]))
			raise Exception('Should have raised')
		except NotImplementedError:
			pass


	def test_keywords(self):
		anim = self.find('Task', step='anim')
		assert [x.code for x in anim] == [u's1_anim', u's2_anim', u's3_anim']

		anim_frank = self.find('Task', step='anim', usernames='frank')
		assert len(anim_frank) == 2
		if RAW_QUERIES:
			assert anim_frank[0].id == self.tasks['s1_anim'].id
		else:
			assert anim_frank[0] is self.tasks['s1_anim']


	def test_mix_keywords_binary(self):
		anim_frank = self.find('Task', m.Task.usernames=='frank',
		                        step='anim',)
		assert len(anim_frank) == 2
		if RAW_QUERIES:
			assert anim_frank[0].id is self.tasks['s1_anim'].id
		else:
			assert anim_frank[0] is self.tasks['s1_anim']


	def test_link_type(self):
		# also tested in test_sql_model__task
		for t in self.tasks.values():
			if t.code.startswith('s'):
				assert t.link_type=='Shot'
			elif t.code.startswith('a'):
				assert t.link_type=='Asset'
			else:
				raise AssertionError('sskdjskjdksjdk')
		task = api.task.create(self.assets['ass1'], step='DingDong', commit=True)
		assert task.id is not None
		assert task.link_type == 'Asset'

		task.asset = None
		assert task.link_type == 'Asset'

		task.asset = self.assets['ass2']
		assert task.link_type == 'Asset'

		task.shot = self.shots['s1']
		assert task.link_type == 'Asset'


class test_Api_Shots_filtered_by_tasks(test_Api_Task):
	def make_filters(self, filters):
		""" ::

		  self.make_filters([[['status', 'is', ['fin']], ['step', 'is', 'anim']],
							 [['status', 'is', ['wtg']], ['step', 'is', 'comp']]])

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
				      'conditions': [['projectname', 'is', u'test_project'],
			                         ['link_type', 'is', 'Shot']]}
			shabab['conditions'].extend(entry)
			conditions.append(shabab)
		return {'Task': {'operator': 'all',
		                 'conditions': conditions}}

	def test_single_status_filters(self):
		# single status - filter by anim=fin
		filters = self.make_filters([[['step', 'is', 'anim'],
		                              ['status', 'is', ['fin']]]])
		result = self.find('Shot', qq_linked=filters)
		assert [x.code for x in result] == ['s2', 's3']

		user_filter = ['task_assignees', 'is',  [{'id': 0, 'shortname': 'frank'}]]
		filters['Task']['conditions'][0]['conditions'].append(user_filter)

		result2 = self.find('Shot', qq_linked=filters)
		assert [x.code for x in result2] == ['s2']

	def test_multi_status_filters(self):
		# multi status - filter by comp=wtg or rdy
		filters = self.make_filters([[['step', 'is', 'comp'],
		                              ['status', 'is', ['wtg','rdy']]]])
		result = self.find('Shot', qq_linked=filters)
		assert [x.code for x in result] == ['s1', 's2']


	def test_multi_tasks__all(self):
		filters = self.make_filters([[['step', 'is', 'anim'], ['status', 'is', ['fin']]],
		                             [['step', 'is', 'comp'], ['status', 'is', ['wtg']]]])
		result = self.find('Shot', qq_linked=filters)
		assert [x.code for x in result] == ['s2']


	def test_multi_tasks__any(self):
		filters = \
		    self.make_filters([[['step', 'is', 'light'], ['status', 'is', ['wtg']]],
		                       [['step', 'is', 'comp'],  ['status', 'is', ['wtg']]]])
		assert	self.find('Shot', qq_linked=filters) == []

		filters['Task']['operator'] = 'any'
		result = self.find('Shot', qq_linked=filters)
		assert [x.code for x in result] == ['s1', 's2']

"""
{'Task': {'conditions': [{'conditions': [['task_assignees', 'is', [{'id': 274L,
																	'name': u'John Ford'
																	'shortname': u'John'}]],
										 ['status', 'is', ['rdy']],
										 ['step', 'is', 'anim'],
										 ['projectname', 'is', u'knutsen'],
										 ['link_type', 'is', 'Shot']],
                          'operator': 'and'}],
          'operator': 'all'}}
"""

"""
{'Task': {'conditions': [{'conditions': [['task_assignees', 'is', [{'id': 274L,
																	'name': u'John Ford'
																	'shortname': u'John'}]],
                                         ['status', 'is', ['rdy']],
                                         ['step', 'is', 'anim'],
                                         ['projectname', 'is', u'knutsen'],
                                         ['link_type', 'is', 'Shot']],
                          'operator': 'and'},
                         {'conditions': [['task_assignees', 'is', 'is', [{'id': 275,
																	'name': u'Howard Hawks'
																	'shortname': u'Howard'}]],,
                                         ['status', 'is', ['ip', 'rev']],
                                         ['step', 'is', 'comp'],
                                         ['projectname', 'is', u'knutsen'],
                                         ['link_type', 'is', 'Shot']],
                          'operator': 'and'}],
          'operator': 'all'}}
"""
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

	run_test(test_Api_Task)
	#RAW_QUERIES = False
	#run_test(test_Api_Task)
	run_test(test_Api_Shots_filtered_by_tasks)

	if coverage:
		cov.stop()
		cov.html_report(directory=cov_dir)
		Path(cov_dir).startfile()



if __name__=='__main__':
	run(coverage=False)