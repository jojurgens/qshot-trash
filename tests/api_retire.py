# -*- coding: utf-8-*-

import unittest
from qshot.lib.helpers import assert_raises, run_test
import qshot.sql.config
qshot.sql.config.DATABASE = 'sqlite'
qshot.sql.config.IN_MEMORY = True

import database_config
#import qshot.sql.model as m
import qshot.sql.model_sqlite as m
import qshot.sql.base as base
import qshot.api._base as api_base
import qshot.api.note as api_note
import qshot.api.retire as retire

class test_Retire(unittest.TestCase):
	def setUp(self):
		m.set_sqlite_session()

		self.project = m.Project('p')
		self.seqs = {
		    'q1': m.Sequence('q1', project=self.project),
		    'q2': m.Sequence('q2', project=self.project)}

		self.shots = {
		    'q1_s1': m.Shot('q1_s1', sequence=self.seqs['q1'], project=self.project),
		    'q1_s2': m.Shot('q1_s2', sequence=self.seqs['q1'], project=self.project),
		    }

		self.tasks = {
		    'q1_s1_anim': m.Task('q1_s1_anim', shot=self.shots['q1_s1'], step='anim'),
		    'q1_s1_rndr': m.Task('q1_s1_rndr', shot=self.shots['q1_s1'], step='render'),
		    'q1_s2_anim': m.Task('q1_s2_anim', shot=self.shots['q1_s1'], step='anim'),
		    'q1_s2_rndr': m.Task('q1_s2_rndr', shot=self.shots['q1_s1'], step='render')
		}

		self.notes = {}
		for prefix, task_code in [('x', 'q1_s1_anim'), ('y', 'q1_s1_anim'),
		                          ('', 'q1_s1_render')]:
			code = prefix+task_code
			self.notes[code] = self._create_note(code, self.tasks['q1_s1_anim'])


		self.takes, self.versions = {}, {}
		for shot_code, take in [('q1_s1', 'anim'), ('q1_s1', 'clean'),
				                ('q1_s2', 'anim'), ('q1_s2', 'clean')]:
			code = 	shot_code + '_' + take
			self.takes[code] = m.Take(code=code, project=self.project,
			                          shots=[self.shots[shot_code]])
			self.versions['t-'+code] = m.Version(code='t-'+code, take=self.takes[code],
			                                     project=self.project)

		self.project.add_to_session()
		self.project.commit()
		for enttype in [self.seqs, self.shots, self.tasks, self.notes, self.takes, self.versions]:
			for record in enttype.values():
				assert record.id is not None
		self


	def _create_note(self, code, task):
		note = api_note.create(subject=code, content='xx',
	                           step=task.step,
	                           project=self.project,
	                           shots=[task.shot],
	                           tasks=[task],
	                           commit=False)
		return note


	def test_retire_take(self):
		take1 = self.takes['q1_s1_anim']
		take2 = self.takes['q1_s2_anim']

		retired = m.Retired.find(m.Retired.entity_type=='Take',
		                         m.Retired.entity_id==take1.id)
		assert len(retired)==0

		before = {
			'project':     take1.project,
			'project_id':  take1.project_id,
			'projectname': take1.projectname,
			'shots':       take1.shots,
			'shotname':    take1.shotname,
			'versions':    take1.versions
		}
		assert take1.project     == self.project
		assert take1.projectname == self.project.code
		assert take1.project_id  == self.project.id
		assert take1.shots       == [self.shots['q1_s1']]
		assert take1.shotname    == None
		assert take1.versions    == [self.versions['t-q1_s1_anim']]
		assert len(self.shots['q1_s1'].takes) == 2
		assert len(self.project.takes) == 4

		retire.retire_take(take1, commit=True)

		after = {
			'project':     take1.project,
			'project_id':  take1.project_id,
			'projectname': take1.projectname,
			'shots':       take1.shots,
			'shotname':    take1.shotname,
			'versions':    take1.versions
		}
		retired = m.Retired.find(m.Retired.entity_type=='Take',
		                         m.Retired.entity_id==take1.id)
		assert len(retired)==1

		assert take1.retired is True

		assert take1.project     == None
		assert take1.projectname == self.project.code
		assert take1.project_id  == None
		assert take1.shots       == []
		assert take1.shotname    == None
		assert take1.versions    == []
		assert len(self.shots['q1_s1'].takes) == 1
		assert len(self.project.takes) == 3


		for enttype in [self.seqs, self.shots, self.tasks, self.notes]:
			for record in enttype.values():
				assert record.retired is False

		self


def _run():
	run_test(test_Retire)

if __name__=='__main__':
	_run()