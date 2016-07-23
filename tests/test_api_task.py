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
	if os.environ['QSHOT_SQLITE']=='True':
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

		entlist.print_query()
		# execute() doesnt work with sqlite
		raw = entlist.execute()._raw
		records = entlist.records
		if records and not raw:
			raise Exception('records and not raw')#entlist.execute()
		if RAW_QUERIES:
			return raw
		else:
			return records


	def test_binary_expressions(self):
		anim = api.find('Task', m.Task.step=='anim')
		anim.execute()
		assert [x.code for x in anim] == [u's1_anim', u's2_anim', u's3_anim']

		anim_frank = self.find('Task', m.Task.step=='anim', m.Task.usernames=='frank')
		anim_ollie = self.find('Task', m.Task.step=='anim', m.Task.usernames=='ollie')
		assert len(anim_frank) == 2
		assert len(anim_ollie) == 1
		assert anim_frank[0].id == self.tasks['s1_anim'].id

		"""
		SELECT Task.id AS Task_id, Task.created_by_str AS Task_created_by_str, Task.updated_by_str AS Task_updated_by_str, Task.created_at AS Task_created_at, Task.updated_at AS Task_updated_at, Task.retired AS Task_retired, Task.projectname AS Task_projectname, Task.code AS Task_code, Task.step AS Task_step, Task.status AS Task_status, Task.status_changed AS Task_status_changed, Task.usernames AS Task_usernames, Task.start_date AS Task_start_date, Task.due_date AS Task_due_date, Task.duration AS Task_duration, Task.priority AS Task_priority, Task.bid_days AS Task_bid_days, Task.remaining AS Task_remaining, Task.duration_str AS Task_duration_str, Task.worked AS Task_worked, Task.link_type AS Task_link_type, Task.custom_task AS Task_custom_task, Task.master_task AS Task_master_task, Task._thumbnail AS Task__thumbnail, Task._note_count AS Task__note_count, Task._metadata AS Task__metadata, Task.updated_by_id AS Task_updated_by_id, Task.created_by_id AS Task_created_by_id, Task.project_id AS Task_project_id, Task.sequence_id AS Task_sequence_id, Task.scene_id AS Task_scene_id, Task.shot_id AS Task_shot_id, Task.asset_id AS Task_asset_id
		FROM Task
		WHERE (Task.retired != 1 OR Task.retired IS NULL) AND Task.id = 1 ORDER BY Task.code;


		SELECT `Task`.id, `Task`.created_by_str, `Task`.updated_by_str, `Task`.created_at, `Task`.updated_at, `Task`.retired, `Task`.projectname, `Task`.code, `Task`.step, `Task`.status, `Task`.status_changed, `Task`.usernames, `Task`.start_date, `Task`.due_date, `Task`.duration, `Task`.priority, `Task`.bid_days, `Task`.remaining, `Task`.duration_str, `Task`.worked, `Task`.link_type, `Task`.custom_task, `Task`.master_task, `Task`._thumbnail, `Task`._note_count, `Task`._metadata, `Task`.updated_by_id, `Task`.created_by_id, `Task`.project_id, `Task`.sequence_id, `Task`.scene_id, `Task`.shot_id, `Task`.asset_id
		FROM `Task`
		WHERE (`Task`.retired != 1
				OR `Task`.retired IS NULL)
			AND `Task`.step = 'anim'
			ORDER BY `Task`.code

		SELECT Task.id, Task.created_by_str, Task.updated_by_str, Task.created_at, Task.updated_at, Task.retired, Task.projectname, Task.code, Task.step, Task.status, Task.status_changed, Task.usernames, Task.start_date, Task.due_date, Task.duration, Task.priority, Task.bid_days, Task.remaining, Task.duration_str, Task.worked, Task.link_type, Task.custom_task, Task.master_task, Task._thumbnail, Task._note_count, Task._metadata, Task.updated_by_id, Task.created_by_id, Task.project_id, Task.sequence_id, Task.scene_id, Task.shot_id, Task.asset_id
		FROM Task
		WHERE (Task.retired != 1 OR Task.retired IS NULL) AND Task.step = 'anim' ORDER BY Task.code;


		"""

	def test_1_keywords(self):
		anim = api.find('Task', step='anim')
		anim.execute()

		assert [x.code for x in anim] == [u's1_anim', u's2_anim', u's3_anim']

		anim_frank = self.find('Task', step='anim', usernames='frank')
		assert len(anim_frank) == 2
		assert anim_frank[0].id == self.tasks['s1_anim'].id


	def test_mix_keywords_binary(self):
		anim_frank = self.find('Task', m.Task.usernames=='frank',
		                        step='anim',)
		assert len(anim_frank) == 2
		assert anim_frank[0].id is self.tasks['s1_anim'].id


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