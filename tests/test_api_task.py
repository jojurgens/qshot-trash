# -*- coding: utf-8-*-

import unittest
import qshot.sql.model_sqlite as m
import qshot.sql.base as base
import qshot.api._base as api_base
import qshot.api.find as api_find
import qshot.api.task as api_task
import qshot.api.retire as retire
from qshot.lib.helpers import assert_raises, run_test

NEW_FIND = False
def route_find(*args, **kwargs):
	if NEW_FIND:
		return api_find.find('Task', *args, **kwargs)
	else:
		return api_task.find(*args, **kwargs)



class test_Api_Task(unittest.TestCase):
	def _setup_seqs_shots(self):
		self.seqs = {
		    'q1': m.Sequence('q1', project=self.project),
		    'q2': m.Sequence('q2', project=self.project)}

		self.shots = {
		    'q1_s1': m.Shot('q1_s1', sequence=self.seqs['q1'], project=self.project),
		    'q1_s2': m.Shot('q1_s2', sequence=self.seqs['q1'], project=self.project),
		    #'q2_s1': m.Shot('q2_s1', sequence=self.seqs['q1'], project=self.project),
		    #'q2_s2': m.Shot('q2_s2', sequence=self.seqs['q1'], project=self.project),
		    }
		for enttype in [self.seqs, self.shots]:
			for record in enttype.values():
				record.add_to_session()


	def _setup_assets(self):
		self.assets = {
		    'ass1': m.Asset('ass1', project=self.project),
		    'ass2': m.Asset('ass2', project=self.project)
		    }
		for record in self.assets.values():
			record.add_to_session()

	def _setup_users(self):
		self.users = {}
		for k in ('frank','ollie','milt','marc','ward','woolie','john','les','eric'):
			self.users[k] = m.User(k, shortname=k)
		for record in self.users.values():
			record.add_to_session()

	def setUp(self):
		m.set_sqlite_session()

		self.project = m.Project('p')
		self._setup_seqs_shots()
		self._setup_assets()
		self._setup_users()

		self.tasks = {
		    'q1_s2_layout': api_task.create(self.shots['q1_s2'], step='layout',  status='fin', start_date='2014-05-10', due_date='2014-05-11', artist=self.users['ollie'], commit=False),
		    'q1_s2_anim':   api_task.create(self.shots['q1_s2'], step='anim',    status='fin', start_date='2014-05-11', due_date='2014-05-16', artist=self.users['ward'], commit=False),
		    'q1_s2_light':  api_task.create(self.shots['q1_s2'], step='light',   status='apr', start_date='2014-05-18', due_date='2014-05-20', artist=self.users['milt'], commit=False),
		    'q1_s2_comp':   api_task.create(self.shots['q1_s2'], step='comp',    status='wtg', start_date='2014-05-22', due_date='2014-05-27', artist=self.users['les'], commit=False),

 		    'q1_s1_layout': api_task.create(self.shots['q1_s1'], step='layout',  status='fin', start_date='2014-05-17', due_date='2014-05-27', artist=self.users['ollie'], commit=False),
		    'q1_s1_anim':   api_task.create(self.shots['q1_s1'], step='anim',    status='rej', start_date='2014-05-22', due_date='2014-05-29', artist=self.users['frank'], commit=False),
		    'q1_s1_light':  api_task.create(self.shots['q1_s1'], step='light',   status='ip',  start_date='2014-05-29', due_date='2014-06-01', artist=self.users['milt'], commit=False),
		    'q1_s1_comp':   api_task.create(self.shots['q1_s1'], step='comp',    status='ip',  start_date='2014-06-02', due_date='2014-06-05', artist=self.users['eric'], commit=False),

		    'ass1_design':  api_task.create(self.assets['ass1'], step='design',  status='fin', start_date='2014-05-08', due_date='2014-05-11', artist=self.users['john'], commit=False),
		    'ass1_model':   api_task.create(self.assets['ass1'], step='model',   status='fin', start_date='2014-05-12', due_date='2014-05-18', artist=self.users['john'], commit=False),
		    'ass1_texture': api_task.create(self.assets['ass1'], step='texture', status='ip',  start_date='2014-05-19', due_date='2014-05-22', artist=self.users['woolie'], commit=False),
		    'ass1_shading': api_task.create(self.assets['ass1'], step='shading', status='ip',  start_date='2014-05-20', due_date='2014-05-22', artist=self.users['woolie'], commit=False),
		    'ass1_rig':     api_task.create(self.assets['ass1'], step='rig',     status='ip',  start_date='2014-05-21', due_date='2014-05-29', artist=self.users['marc'], commit=False),

		    'ass2_design':  api_task.create(self.assets['ass2'], step='design',  status='fin', start_date='2014-05-12', due_date='2014-05-13', artist=self.users['frank'], commit=False),
		    'ass1_model':   api_task.create(self.assets['ass2'], step='model',   status='fin', start_date='2014-05-12', due_date='2014-05-21', artist=self.users['frank'], commit=False),
		    'ass1_texture': api_task.create(self.assets['ass2'], step='texture', status='ip',  start_date='2014-05-26', due_date='2014-05-30', artist=self.users['ollie'], commit=False),
		    'ass1_shading': api_task.create(self.assets['ass2'], step='shading', status='ip',  start_date='2014-05-29', due_date='2014-06-03', artist=self.users['woolie'], commit=False),
		    'ass1_rig':     api_task.create(self.assets['ass2'], step='rig',     status='ip',  start_date='2014-05-28', due_date='2014-06-07', artist=self.users['marc'], commit=False),

		}

		for record in self.tasks.values():
			record.add_to_session()
		self.project.commit()

	def test_binary_expressions(self):
		anim = route_find(m.Task.step=='anim').all()
		assert [x.code for x in anim] == [u'q1_s1_anim', u'q1_s2_anim']

		anim_frank = route_find(m.Task.step=='anim',
		                        m.Task.usernames=='frank').all()
		assert len(anim_frank) == 1
		assert anim_frank[0] is self.tasks['q1_s1_anim']

		try:
			# 'in_() not yet supported for relationships.  For a simple many-to-one, use '
			# in_() against the set of foreign key values.')
			anim_frank2 = route_find(m.Task.step=='anim',
			                         m.Task.users.in_([self.users['frank'].id]))
			raise Exception('Should have raised')
		except NotImplementedError:
			pass


	def test_keywords(self):
		anim = route_find(step='anim')
		assert [x.code for x in anim] == [u'q1_s1_anim', u'q1_s2_anim']

		anim_frank = route_find(step='anim',
		                        usernames='frank').all()
		assert len(anim_frank) == 1
		assert anim_frank[0] is self.tasks['q1_s1_anim']


	def test_mix_keywords_bimary(self):
		anim_frank = route_find(m.Task.usernames=='frank',
		                        step='anim',).all()
		assert len(anim_frank) == 1
		assert anim_frank[0] is self.tasks['q1_s1_anim']
		abs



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

	if coverage:
		cov.stop()
		cov.html_report(directory=cov_dir)
		Path(cov_dir).startfile()



if __name__=='__main__':
	run(coverage=False)