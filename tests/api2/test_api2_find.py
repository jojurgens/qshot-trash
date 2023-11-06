# -*- coding: utf-8-*-

import os, sys
import unittest

sys.path.insert(0, os.path.dirname(__file__))
import _setup_testdata, _bootstrap
_bootstrap.unittesting_bootstrap()
##_setup_testdata.create_current_user()
if 'api2' in __file__:
	import test_api2_filters as test_api_filters
	from test_api2_filters import _format_query
	from test_api2_task import _setupLotsOfTasks
	from qshot import api2 as api
	from qshot.api2._base import _UGLY_FIND_DEBUG
else:
	import test_api_filters
	from test_api_filters import _format_query
	from test_api_task import _setupLotsOfTasks
	from qshot import api as api
	from qshot.api._base import _UGLY_FIND_DEBUG

sys.path.pop(0)

import qshot
import qshot.sql.session
import qshot.sql.model as m
from qshot.lib.qdebug import assert_raises, run_test



# len doesnt work properly when running test in WingIDE, so just
# make sure query gets executed first
WINGDB_ACTIVE = os.getenv('WINGDB_ACTIVE')

##def _setupLotsOfTasks(slef):
##	qshot.sql.session.setup_sqlite_session()
##	_setup_testdata.create_current_user()
##
##	create = _setup_testdata.LotsOfTasks().create_stuff(PROJECTNAME)
##	for k in ('project','seqs','shots','assets','users','tasks'):
##		setattr(slef, k, getattr(create, k))


class test_Api_Find(unittest.TestCase):

	def startSession(self):
		"""Set up a clean SqLite database and replace the one currently in use on
		all model tables - then add some basic test data.

		We don't need to run this with every test method; only after running
		methods that change the data"""

		qshot.sql.session.setup_sqlite_session()
		_setup_testdata.create_current_user()

		prj = m.Project('prj')
		prj.add_to_session(True)
		prj.commit()
		return prj

	def test_no_project(self):
		db_version = m.Version('unittest')
		db_version.add_to_session(commit=True)
		api_version = api._fnd('Version', id=db_version.id)

	def test_no_args(self):
		# Calling find with no args will return eeeeeeverything
		db_project = self.startSession()
		project = api._fnd('Project')
		assert project.__len__(_unittest_hack=True) == 1

		s1 = m.Shot('s1', project=db_project)
		s2 = m.Shot('s1', project=db_project)
		db_project.commit()

		shots = api._fnd('Shot')
		assert shots.__len__(_unittest_hack=True) == 2

	def test_magic_arg__code(self):
		db_project = self.startSession()
		project = api._fnd('Project', db_project.code)
		assert project.__len__(_unittest_hack=True) == 1

		for i in (1,2,3):
			asset = m.Asset('bobby', project=m.Project('project%i' % i))
			asset.add_to_session(True)
		asset = m.Asset('billy')
		asset.add_to_session(True)

		assets = api._fnd('Asset')
		assert assets.__len__(_unittest_hack=True) == 4

		assets2 = api._fnd('Asset', 'bobby')
		assert assets2.__len__(_unittest_hack=True) == 3


	def test_magic_arg__id(self):
		db_project = self.startSession()
		project = api._fnd('Project', db_project.id)
		assert project.__len__(_unittest_hack=True) == 1

	def test_pass_sqla_kwargs(self):
		# Assert that just passing Sql expressions directly, not through
		# `expressions` argument, fails
		if _UGLY_FIND_DEBUG:
			assert_raises(qshot.exc.ArgumentError,
				          api._fnd, 'Project', m.Project.code=='foo')

class Test_Api_Find2(unittest.TestCase):
	# Tests moved from test_api_filters

	def test_1pass_project_and_fancyfilters(self):
		#_setupLotsOfTasks(self)
		# When passing project as separate argument, it should be added to filters
		prj = test_api_filters._very_simple_project()
		fltr = ['code', 'is', 'abc']
		q1 = api._fnd('Shot', fltr, project = prj)
		q2 = api._fnd('Shot', [fltr], project = prj)
		q3 = api._fnd('Shot', fltr, project = prj.id)
		q4 = api._fnd('Shot', fltr, project = {'id': prj.id})
		q5 = api._fnd('Shot', [fltr, ['project_id', 'is', prj.id]], project = {'id': prj.id})

		q6 = api._fnd('Shot', fltr, project = prj.code)
		q7 = api._fnd('Shot', [fltr, ['project_id', 'is', prj.id]], project = prj.code)

		sqa_false = 'false' if qshot.sql.SQA_1_4 else '0'
		for q in (q1, q2, q3, q4):
			assert ('WHERE `Shot`.retired = %s '\
			        'AND `Shot`.code = \'abc\' '
			        'AND `Shot`.project_id = %i ORDER BY `Shot`.code') % (sqa_false, prj.id) \
			       in q._queryset.format_query(pretty=False)
		for q in (q6, q7):
			assert 'AND `Shot`.code = \'abc\' AND `Shot`.project_id = %i' % prj.id \
			       in q._queryset.format_query(pretty=False)

	def test_pass_conditions_and_fancyfilters(self):
		prj = test_api_filters._PROJECT
		fltr = [['code', 'is', 'abc']]
		cond = {
		    'conditions': [['project_id', 'is', test_api_filters._PROJECT.id]],
		    'operator': 'all'},
		assert_raises(qshot.exc.ArgumentError, api._fnd, 'Shot',
		              fancyfilters = fltr,
		              conditions = {
		                  'conditions': [['project_id', 'is', test_api_filters._PROJECT.id]],
		                  'operator': 'all'},
		              error_message=("Can't pass conditions and filters at the same time"))
		assert_raises(qshot.exc.ArgumentError, api._fnd, 'Shot',
		             [['code', 'is', 'abc']],
		             conditions={'conditions': [['project_id', 'is', test_api_filters._PROJECT.id]],
		                 'operator': 'all'},
                  error_message=("Can't pass conditions and filters at the same time"))
##		assert both( get_querystr('Shot', [['projectname', 'is', '']]) )
##		assert both( get_querystr('Shot', [['projectname', 'is', None]]) )
##
##		bug1 = get_querystr('Shot', [['projectname', 'is', ['', None]]])
##		assert "projectname IN ('$NULL', '')" in bug1
##
##		bug2 = get_querystr('Shot', [['projectname', 'is', [None]]])
##		assert 'AND `Shot`.projectname IS NULL' in bug2
##
##		bug3 = get_querystr('Shot', [['projectname', 'is', ['']]])
##		assert "AND `Shot`.projectname = ''" in bug3
##
##		# keyword args are fucked
##		assert both( get_querystr('Shot', projectname=None) )
##		assert both( get_querystr('Shot', projectname='') )

	def test_kwargs(self):
		api.find('Project', code='big_buck_bunny')

	def test_textsearch__shot(self):
		# Quick and dirty test of text search - we will clean up that code bigtime
		# and write separate tests for it
		prj = m.Project('wsdjskjdksjdkjsd')
		#prj.add_to_session()
		S = m.Shot
		qvisten_shotnames = ['q001.0_s001.0', 'q001.0_s001.0b', 'q001.0_s001.5',
		                     'q001.0_s002.0', 'q001.0_s003.0',  'q001.0_s004.0',
		                     'q001.0_s011.0', 'q001.0_s012.0',  'q001.0_s013.0',
		                     'q017.0_s001.0', 'q017.0_s001.5',  'q017.0_s001.5b',
		                     'q017.0_s002.0', 'q017.0_s003.0',
		                     'q027.0_s002.0', 'q027.0_s002.5b', 'q027.0_s002.5', 'q027.0_s002.0']
		qvisten_shots = dict((code, S(code, project=prj)) for code in qvisten_shotnames)
		[s.add_to_session() for s in qvisten_shots.values()]
		S.commit()
		project_clause = ' AND Shot.project_id = %i' % prj.id

		fuckball = api._fnd('Shot')
		if WINGDB_ACTIVE:
			fuckball.execute()
		assert len(fuckball) > len(qvisten_shotnames)

		fuckball2 = api._fnd('Shot', project=prj)
		if WINGDB_ACTIVE:
			fuckball2.execute()
		assert len(fuckball2) == len(qvisten_shotnames)


		shots = api._fnd('Shot', project=prj, text_search='q1s1')
		shots2 = api._fnd('Shot', project=prj, text_search='1 1')

		assert "Shot.code LIKE 'q001%_s001%'"+project_clause in _format_query(shots)
		assert "Shot.code LIKE 'q001%_s001%'"+project_clause in _format_query(shots2)
		assert [s.code for s in shots]  == [u'q001.0_s001.0', u'q001.0_s001.0b', u'q001.0_s001.5']
		assert [s.code for s in shots2] == [u'q001.0_s001.0', u'q001.0_s001.0b', u'q001.0_s001.5']

		shots3 = api._fnd('Shot', project=prj, text_search='1*1')
		assert "Shot.code LIKE '%1%1%'"+project_clause in _format_query(shots3)
		assert [s.code for s in shots3]  == ['q001.0_s001.0', 'q001.0_s001.0b', 'q001.0_s001.5',
		                                     'q001.0_s011.0', 'q001.0_s012.0',  'q001.0_s013.0',
		                                     'q017.0_s001.0', 'q017.0_s001.5', 'q017.0_s001.5b']


		shots4 = api._fnd('Shot', project=prj, text_search='q1')
		assert "Shot.code LIKE 'q001%'"+project_clause in _format_query(shots4)

		shots5 = api._fnd('Shot', project=prj, text_search='s1')
		assert "Shot.code LIKE '%s001%'"+project_clause in _format_query(shots5)
		assert [s.code for s in shots5] == ['q001.0_s001.0', 'q001.0_s001.0b', 'q001.0_s001.5',
		                                    'q017.0_s001.0', 'q017.0_s001.5',  'q017.0_s001.5b',]

		# Searching by id
		assert 'Shot.id IN (1, 2, 3)' in _format_query(api._fnd('Shot', project=prj, text_search='1, 2, 3'))
		assert 'Shot.id IN (1, 2, 3)' in _format_query(api._fnd('Shot', project=prj, text_search='1 2 3'))
		assert 'Shot.id IN (1, 2, 3)' in _format_query(api._fnd('Shot', project=prj, text_search='[1,2, 3]'))
		assert 'Shot.id IN (123)'     in _format_query(api._fnd('Shot', project=prj, text_search='1\n2\n3'))   # WRONGNESS
		"""
		q = _format_query(api._fnd('Shot', project=prj, text_search='a, b, c'))
		assert (
			"(Shot.code IN ('a', 'b', 'c')"
			" OR Shot.title LIKE '%a, b, c%' OR "
			"Shot.description LIKE '%a, b, c%')"
			) in _format_query(
				api._fnd('Shot', project=prj, text_search='a, b, c')
		)
		"""

		assert "Shot.code IN ('a', 'b', 'c')" in  _format_query(api._fnd('Shot', project=prj, text_search="['a', 'b', 'c']"))
		#assert _format_query(api._fnd('Shot', project=prj, text_search="a\nb\nc"))

	def test_binary_expressions(self): # move to QuerySet test?
		_setupLotsOfTasks(self) # whole bunch of tasks - should move this e
		anim = api._fnd('Task', expressions=[m.Task.step=='anim'])
		anim.execute()
		assert [x.code for x in anim] == [u's1_anim', u's2_anim', u's3_anim']

		anim_frank = api._fnd('Task', expressions=[m.Task.step=='anim', m.Task.usernames=='frank'])
		anim_ollie = api._fnd('Task', expressions=[m.Task.step=='anim', m.Task.usernames=='ollie'])
		if WINGDB_ACTIVE:
			# len doesnt work properly when running test in WingIDE, so just
			# make sure query gets executed first
			anim_frank.execute()
			anim_ollie.execute()

		assert len(anim_frank) == 2
		assert len(anim_ollie) == 1
		assert anim_frank[0].id == self.tasks['s1_anim'].id

	def test_1_keywords(self): # move to QuerySet test?
		_setupLotsOfTasks(self)
		anim = api._fnd('Task', step='anim')
		anim.execute()

		assert [x.code for x in anim] == [u's1_anim', u's2_anim', u's3_anim']

		anim_frank = api._fnd('Task', step='anim', usernames='frank')
		if WINGDB_ACTIVE:
			anim_frank.execute()
		assert len(anim_frank) == 2
		assert anim_frank[0].id == self.tasks['s1_anim'].id

	def test_mix_keywords_binary(self): # move to QuerySet test?
		_setupLotsOfTasks(self) # whole bunch of tasks - should move this e
		anim_frank = api._fnd('Task',
		                      expressions=[m.Task.usernames=='frank'],
		                      step='anim',)
		if WINGDB_ACTIVE:
			anim_frank.execute()
		assert len(anim_frank) == 2
		assert anim_frank[0].id is self.tasks['s1_anim'].id


def run():
	run_test(test_Api_Find)
	run_test(Test_Api_Find2)

if __name__=='__main__':
	run()