import os, sys
import unittest
from fnmatch import fnmatch

os.environ['QSHOT_SQLITE'] = 'True'
os.environ['RUNNING_UNITTEST'] = 'True'

sys.path.insert(0, os.path.dirname(__file__))
import _setup_testdata, _bootstrap # type: ignore
_bootstrap.unittesting_bootstrap()
_setup_testdata.create_current_user()

if 'api2' in __file__:
	import test_api2_query as test_api_query
else:
	import test_api_query

sys.path.pop(0)

import qshot
import qshot.api
import qshot.sql.model as m
from qshot.lib.qdebug.helpers import run_test

if 'api2' in __file__:
	import qshot.api2 as api
	from qshot.api2._base import Operators as op
	import qshot.api2.query_condition as query_condition
else:
	import qshot.api as api
	from qshot.api._base import Operators as op
	import qshot.api.query_condition as query_condition


def _very_simple_project():
	S = m.Shot
	prj = m.Project('prj')
	prj.add_to_session()
	S('abc', title='abc', project=prj)
	S('ab',  title='ab',  project=prj)
	S('bc',  title='bc',  project=prj)
	S('bac', title='bac', project=prj)
	S('c',   title='c',   project=prj)
	S('a',   title='a',   project=prj)
	S('A',   title='A',   project=prj)
	S('b',   title='f',   project=prj)
	S('x',   title='',    project=prj)
	S('y',   title=None,  project=prj)
	prj.commit()
	api.ProjectCache.clear()
	return prj


def get_querystr(*args, **kwargs):
	q = api._fnd(*args, **kwargs)
	return _format_query(q)

def _format_query(q):
	return (q._queryset.format_query(pretty=False)
                       .split('retired = 0 AND ')[-1]
                       .split('retired = false AND ')[-1]
                       .split(' ORDER BY')[0]\
	                   .replace('`', ''))

# Horrible merge mess here
class Test_api_filters(unittest.TestCase):
	def _do_test_is_isnot(self, include_null):
		assert get_querystr('Shot', [['code', op.IS, ['foo', 'bar']]])\
		    == "Shot.code IN ('foo', 'bar')"

		if include_null:
			"(Shot.code IS NULL OR Shot.code NOT IN ('foo', 'bar'))"
			assert get_querystr('Shot', [['code', op.IS_NOT, 'foo']])\
			       == "(Shot.code IS NULL OR Shot.code != 'foo')"
			assert fnmatch(
			    get_querystr('Shot', [['code', op.IS_NOT, ['foo', 'bar']]]),
			    "*Shot.code IS NULL OR*Shot.code NOT IN ('foo', 'bar')*"
			)
		else:
			assert fnmatch(
			    get_querystr('Shot', [['code', op.IS_NOT, 'foo']]),
			    "*Shot.code != 'foo'*"
			)
			assert fnmatch(
			    get_querystr('Shot', [['code', op.IS_NOT, ['foo', 'bar']]]),
			    "*Shot.code NOT IN ('foo', 'bar')*"
			)

		assert get_querystr('Shot', [['code', op.IS, ['foo', 'bar', '', None]]])\
		       == get_querystr('Shot', [['code', op.IS, ['foo', 'bar', '']]])\
		       == get_querystr('Shot', [['code', op.IS, ['foo', 'bar', None]]])\
		       == "(Shot.code IS NULL OR Shot.code IN ('', 'foo', 'bar'))"

		assert fnmatch(
		    get_querystr('Shot', [['code', op.IS_NOT, ['foo', 'bar', '', None]]]),
		    "Shot.code IS NOT NULL AND *Shot.code NOT IN ('', 'foo', 'bar')*"
		)

		assert get_querystr('Shot', [['code', op.IS, ['', None]]])\
		    == "(Shot.code IS NULL OR Shot.code IN (''))"

		assert fnmatch(
		    get_querystr('Shot', [['code', op.IS_NOT, ['', None]]]),
		    "Shot.code IS NOT NULL AND *Shot.code NOT IN ('')*"
		)

		assert get_querystr('Shot', [['code', op.IS, '$NULL']]) \
			== get_querystr('Shot', [['code', op.IS, '']]) \
		    == get_querystr('Shot', [['code', op.IS, None]])\
		    == "(Shot.code IS NULL OR Shot.code = '')"

		assert get_querystr('Shot', [['code', op.IS_NOT, '$NULL']]) \
			== get_querystr('Shot', [['code', op.IS_NOT, '']]) \
		    == get_querystr('Shot', [['code', op.IS_NOT, None]])\
		    == "Shot.code IS NOT NULL AND Shot.code != ''"

	def test_is_isnot(self):
		self._do_test_is_isnot(include_null=True)

	def test_is_isnot__exclude_null(self):
		query_condition.INCLUDE_NULL = False
		self._do_test_is_isnot(include_null=False)
		query_condition.INCLUDE_NULL = True

	def test_number_columns(self):
		assert get_querystr('Shot', [['rotate', op.IS, 90]])\
		    == "Shot.rotate = 90"
		assert get_querystr('Shot', [['rotate', op.IS_NOT, 90]])\
		    == "(Shot.rotate IS NULL OR Shot.rotate != 90)"

		assert get_querystr('Shot', [['rotate', op.IS, (90, 180)]])\
		    == "Shot.rotate IN (90, 180)"

		assert get_querystr('Shot', [['rotate', op.IS, None]])\
		    == "Shot.rotate IS NULL"
		assert get_querystr('Shot', [['rotate', op.IS, '']])\
		    == "Shot.rotate IS NULL"

		assert get_querystr('Shot', [['rotate', op.IS, (None, 90)]])\
		    == "(Shot.rotate IS NULL OR Shot.rotate = 90)"
		assert get_querystr('Shot', [['rotate', op.IS, (None, '', 0, 1, 90)]])\
		    == "(Shot.rotate IS NULL OR Shot.rotate IN (0, 1, 90))"

		assert get_querystr('Shot', [['rotate', op.IS_NOT, (None, 90)]])\
		    == "Shot.rotate IS NOT NULL AND Shot.rotate != 90"
		assert fnmatch(
		    get_querystr('Shot', [['rotate', op.IS_NOT, ('', 0, 1, 90)]]),
		    "Shot.rotate IS NOT NULL AND *Shot.rotate NOT IN (0, 1, 90)*"
		)

		query_condition.INCLUDE_NULL = False
		assert get_querystr('Shot', [['rotate', op.IS_NOT, 90]]) == "Shot.rotate != 90"
		query_condition.INCLUDE_NULL = True

	def _do_test_smaller_larger(self, include_null):
		assert get_querystr('Shot', [['rotate', op.IS, 90]])\
		    == "Shot.rotate = 90"

		q =  get_querystr('Shot', [['rotate', op.IS_NOT, 90]])
		assert q == ("(Shot.rotate IS NULL OR Shot.rotate != 90)"
		             if include_null else
		             "Shot.rotate != 90")

		assert get_querystr('Shot', [['rotate', op.LARGER, 90]])\
		    == "Shot.rotate > 90"

		q = get_querystr('Shot', [['rotate', op.SMALLER, 90]])
		assert q == ("(Shot.rotate IS NULL OR Shot.rotate < 90)"
		             if include_null else
		             "Shot.rotate < 90")

		q = get_querystr('Shot', [['rotate', op.SMALLER_OR_EQUAL, 90]])
		assert q == ("(Shot.rotate IS NULL OR Shot.rotate <= 90)"
		             if include_null else
		             "Shot.rotate <= 90")

		assert get_querystr('Shot', [['rotate', op.LARGER_OR_EQUAL, 90]])\
		    == "Shot.rotate >= 90"

		# When passing NULL filter, result looks kind'a silly:
		# At some point that changed and now it no longer does...
		q = get_querystr('Shot', {
		    'conditions': [
		        ['rotate', op.SMALLER, 90],
		        ['rotate', op.IS, None]],
		    'operator': op.ANY
		})
		assert q==('(Shot.rotate IS NULL OR Shot.rotate < 90 OR Shot.rotate IS NULL)'
		             if include_null else
		             "(Shot.rotate < 90 OR Shot.rotate IS NULL)")

		q = get_querystr('Shot', {
		    'conditions': [
		        ['rotate', op.IS, None],
		        ['rotate', op.SMALLER, 90]],
		    'operator': op.ANY
		})
		assert q==(
		    '(Shot.rotate IS NULL OR Shot.rotate IS NULL OR Shot.rotate < 90)'
		    if include_null else
		    "(Shot.rotate IS NULL OR Shot.rotate < 90)"
		)


	def test_smaller_larger(self):
		self._do_test_smaller_larger(True)

	def test_smaller_larger__exclude_null(self):
		query_condition.INCLUDE_NULL = False
		self._do_test_smaller_larger(False)
		query_condition.INCLUDE_NULL = True

	def test_between(self):
		assert get_querystr('Shot', [['rotate', 'between', (66, 666)]])\
		    == "Shot.rotate >= 66 AND Shot.rotate <= 666"
		assert get_querystr('Shot', [['rotate', 'not_between', (66, 666)]])\
		    == "(Shot.rotate IS NULL OR Shot.rotate < 66 OR Shot.rotate > 666)"

	def test_between__exclude_null(self):
		query_condition.INCLUDE_NULL = False

		assert get_querystr('Shot', [['rotate', 'between', (66, 666)]])\
		    == "Shot.rotate >= 66 AND Shot.rotate <= 666"
		assert get_querystr('Shot', [['rotate', 'not_between', (66, 666)]])\
		    == "(Shot.rotate < 66 OR Shot.rotate > 666)"

		query_condition.INCLUDE_NULL = True


class Test_api_filters__like(unittest.TestCase):

	def test_like(self):
		_PROJECT = _very_simple_project() # yeah, i know

		prj = _PROJECT.id #['project_id', op.IS, self.project.id]
		prj_clause = ' AND Shot.project_id = %i' % prj
		q = api._fnd('Shot', [['title', op.STARTSWITH, 'a']], project=prj)
		assert ("Shot.title LIKE 'a%'" + prj_clause) in _format_query(q)
		assert [s.code for s in q] == ['A', 'a', 'ab', 'abc']

		# List not implemented
		#shots = get_querystr('Shot', [['code', op.STARTSWITH, ('a', 'b')]], project=prj)

		q = api._fnd('Shot', ['title', op.NOT_STARTSWITH, 'a'], project=prj)
		assert "(Shot.title IS NULL OR Shot.title NOT LIKE 'a%')" + prj_clause in  _format_query(q)
		assert [s.code for s in q] == ['b', 'bac', 'bc', 'c', 'x', 'y']

		q = api._fnd('Shot', ['title', op.CONTAINS, 'a'], project=prj)
		assert "Shot.title LIKE '%a%'" + prj_clause in  _format_query(q)
		assert [s.code for s in q] == ['A', 'a', 'ab', 'abc', 'bac']

		q = api._fnd('Shot', ['code', op.NOT_CONTAINS, 'a'], project=prj)
		assert "(Shot.code IS NULL OR Shot.code NOT LIKE '%a%')" + prj_clause in  _format_query(q)
		assert [s.code for s in q] == ['b', 'bc', 'c', 'x', 'y']

		q = api._fnd('Shot', [['code', op.ENDSWITH, 'c'],
		                     ['project_id', op.IS, prj]], project=prj)
		assert "code LIKE '%c'" in  _format_query(q)
		assert [s.code for s in q] == ['abc', 'bac', 'bc', 'c']

		q = api._fnd('Shot', [['code', op.NOT_ENDSWITH, 'c']], project=prj)
		assert "code NOT LIKE '%c'" in  _format_query(q)
		assert [s.code for s in q] == ['A', 'a', 'ab', 'b', 'x', 'y']

	def test_like2(self):
		# Fairly duplicate test moved from test_api_query
		project = test_api_query._make_funky_project()

		prj = project.id #['project_id', 'is', self.project.id]
		q = api._fnd('Shot', ['code', op.STARTSWITH, 'a'], project=prj)
		assert "code LIKE 'a%'" in  q._queryset.format_query(pretty=False)
		assert [s.code for s in q] == ['A', 'a', 'ab', 'abc']

		q = api._fnd('Shot', ['code', op.NOT_STARTSWITH, 'a'], project=prj)
		assert "code NOT LIKE 'a%'" in  q._queryset.format_query(pretty=False)
		assert [s.code for s in q] == ['bac', 'bc', 'c']

		q = api._fnd('Shot', ['code', op.CONTAINS, 'a'], project=prj)
		assert "code LIKE '%a%'" in  q._queryset.format_query(pretty=False)
		assert [s.code for s in q] == ['A', 'a', 'ab', 'abc', 'bac']

		q = api._fnd('Shot', ['code', op.NOT_CONTAINS, 'a'], project=prj)
		assert "code NOT LIKE '%a%'" in  q._queryset.format_query(pretty=False)
		assert [s.code for s in q] == ['bc', 'c']

		q = api._fnd('Shot', [['code', op.ENDSWITH, 'c'],
		                     ['project_id', 'is', prj]], project=prj)
		assert "code LIKE '%c'" in  q._queryset.format_query(pretty=False)
		assert [s.code for s in q] == ['abc', 'bac', 'bc', 'c']

		q = api._fnd('Shot', [['code', op.NOT_ENDSWITH, 'c']], project=prj)
		assert "code NOT LIKE '%c'" in  q._queryset.format_query(pretty=False)
		assert [s.code for s in q] == ['A', 'a', 'ab']

	def test_like_list(self):
		api.ProjectCache.clear()
		prj = m.Project('prj')
		table = m.Shot
		attr1, attr2 = 'title', 'description' # both of these must be nullable

		table('x', project=prj, **{attr1: None,   attr2: 'xyz'})
		table('x', project=prj, **{attr1: '',     attr2: 'xyz'})
		table('x', project=prj, **{attr1: 'a',    attr2: 'xyz'})
		table('x', project=prj, **{attr1: 'xxA',  attr2: 'xyz'})
		table('x', project=prj, **{attr1: 'Axx',  attr2: 'xyz'})
		table('x', project=prj, **{attr1: 'xAx',  attr2: 'xyz'})
		table('x', project=prj, **{attr1: 'b',    attr2: 'xyz'})
		table('x', project=prj, **{attr1: 'xxB',  attr2: 'xyz'})
		table('x', project=prj, **{attr1: 'Bxx',  attr2: 'xyz'})
		table('x', project=prj, **{attr1: 'BAx',  attr2: 'xyz'})
		table('x', project=prj, **{attr1: 'foo',  attr2: ''   })
		table('x', project=prj, **{attr1: 'woo',  attr2: None })
		prj.add_to_session()
		prj.commit()
		qshot.api.ProjectCache.clear()
		prj_clause = ' AND Shot.project_id = %i' % prj.id

		table = 'Shot'

		def test_query(filters, expect_sql, expect_result):
			query =  api._fnd(table, filters, project=prj)
			expect_sql = expect_sql.format(
				table=table, attr1=table+'.'+attr1, attr2=table+'.'+attr2
			)

			if expect_sql + prj_clause != _format_query(query):
				print('expected: %s' % expect_sql)
				print('     got: %s' % _format_query(query))
				raise AssertionError('Not the sql we expected')

			result = sorted([getattr(s, attr1) for s in query])
			if result != expect_result:
				print('expected: %s' % expect_result)
				print('     got: %s' % result)
				raise AssertionError('Not the records we expected')

		# endswith
		find1a =  api._fnd(table, [[attr1, op.ENDSWITH, 'a']], project=prj)
		expect_sql = "{table}.{attr1} LIKE '%a'{prj_clause}".format(**locals())
		assert "{table}.{attr1} LIKE '%a'{prj_clause}".format(**locals()) == _format_query(find1a)
		assert [getattr(s, attr1) for s in find1a] == ['a', 'xxA']

		# Tos ave some space, we'll use test_query() for the remaining queries, which are all similar to the above
		test_query(
			filters = [[attr1, op.ENDSWITH, 'a']],
			expect_sql = "{attr1} LIKE '%a'",
			expect_result = ['a', 'xxA']
		)

		test_query(
			filters = [[attr1, op.ENDSWITH, ['a', 'b']]],
			expect_sql = "({attr1} LIKE '%a' OR {attr1} LIKE '%b')",
			expect_result = [u'a', u'b', u'xxA', u'xxB']
		)

		# startswith
		test_query(
			filters = [[attr1, op.STARTSWITH, ['a', 'b']]],
			expect_sql = "({attr1} LIKE 'a%' OR {attr1} LIKE 'b%')",
			expect_result = [u'Axx', u'BAx', u'Bxx', u'a', u'b']
		)

		# not_endswith
		test_query(
			filters = [[attr1, op.NOT_ENDSWITH, 'a']],
			expect_sql = "({attr1} IS NULL OR {attr1} NOT LIKE '%a')",
			expect_result = ['', '', 'Axx', 'BAx', 'Bxx', 'b', 'foo', 'woo', 'xAx', 'xxB']
		)

		test_query(
			filters = [[attr1, op.NOT_ENDSWITH, ['a', 'b']]],
			expect_sql = "({attr1} IS NULL OR {attr1} NOT LIKE '%a' AND {attr1} NOT LIKE '%b')",
			expect_result = ['', '', 'Axx', 'BAx', 'Bxx', 'foo', 'woo', 'xAx'])


		# qs 3
		if 0:
			for q in (q1,q2,q3,q4):
				wrongness = []
				expect = [
					"WHERE `Shot`.retired = ",
					"AND `Shot`.code = 'abc'",
					"AND `Shot`.project_id = %i" % prj.id,
					"ORDER BY `Shot`.code"]
				querystr = q._queryset.format_query()
				wrongness = [x for x in expect if x not in querystr]
				if wrongness:
					raise AssertionError('Expected %s' % wrongness)
			for q in (q6, q7):
				## some of these fail...
				#if 0:
				test_query(
					filters = [['title', op.CONTAINS, 'a']],
					expect_sql = "Shot.title LIKE '%a%'",
					expect_result = [u'Axx', u'BAx', u'a', u'xAx', u'xxA']
				)

		test_query(
			filters = [['title', op.CONTAINS, ['a', 'b']]],
			expect_sql = "(Shot.title LIKE '%a%' OR Shot.title LIKE '%b%')",
			expect_result = ['Axx', 'BAx', 'Bxx', 'a', 'b', 'xAx', 'xxA', 'xxB']
		)

		# not_contains
		test_query(
			filters = [['title', op.NOT_CONTAINS, ['a', 'b']]],
			expect_sql = "(Shot.title IS NULL OR Shot.title NOT LIKE '%a%' AND Shot.title NOT LIKE '%b%')",
			expect_result = ['', '', 'foo', 'woo']
		)

		test_query(
			filters = [['title', op.STARTSWITH, 'f'], ['title', op.ENDSWITH, 'o']],
			expect_sql = "Shot.title LIKE 'f%' AND Shot.title LIKE '%o'",
			expect_result = ['foo']
		)

		# combine with null queries, oh no
		test_query(
			filters = [['description', op.IS, None], ['title', op.ENDSWITH, 'o']],
			expect_sql = "(Shot.description IS NULL OR Shot.description = '') AND Shot.title LIKE '%o'",
			expect_result = ['foo', 'woo']
		)




class Test_api_filters__empty_values(unittest.TestCase):


	def test_empty_value(self):
		# Test queries with None or empty values.
		# Will be refactored, so test is disabled for now
		# https://github.com/qvistenanimation/qshot/issues/42
		def both(querystr):
			return (fnmatch(querystr, '*projectname IS NULL*')
				    and fnmatch(querystr, "*projectname = ''*"))
		def get_querystr(*args, **kwargs):
			q = api._fnd(*args, **kwargs)
			return q._queryset.format_query(pretty=False)


		assert both( get_querystr('Shot', [['projectname','is', '']]) )
		assert both( get_querystr('Shot', [['projectname','is', None]]) )

		bug1 = get_querystr('Shot', [['projectname','is', ['', None]]])
		assert "AND (`Shot`.projectname IS NULL OR `Shot`.projectname IN (''))" in bug1
# WRONG 2020
##		bug2 = get_querystr('Shot', [['projectname','is', [None]]])
##		assert '(`Shot`.projectname IS NULL OR `Shot`.projectname IN (''))' in bug2 # huh? why this fail?
##		# (`Shot`.projectname IS NULL OR `Shot`.projectname IN ('')) ORDER BY Shot.code"

		bug3 = get_querystr('Shot', [['projectname','is', ['']]])
		assert "AND (`Shot`.projectname IS NULL OR `Shot`.projectname IN (''))" in bug3

		# keyword args are fucked
		assert both( get_querystr('Shot', projectname=None) )
		assert both( get_querystr('Shot', projectname='') )


	def _do_test_is_isnot(self, include_null):
		assert get_querystr('Shot', [['code', op.IS, ['foo', 'bar']]])\
		    == "Shot.code IN ('foo', 'bar')"

		if include_null:
			assert get_querystr('Shot', [['code', op.IS_NOT, 'foo']])\
			       == "(Shot.code IS NULL OR Shot.code != 'foo')"

			self.assertIn(
				get_querystr('Shot', [['code', op.IS_NOT, ['foo', 'bar']]]),
				(
					"(Shot.code IS NULL OR (Shot.code NOT IN ('foo', 'bar')))",
					"(Shot.code IS NULL OR Shot.code NOT IN ('foo', 'bar'))",
				),
			)
		else:
			#assert get_querystr('Shot', [['code', op.IS_NOT, 'foo']])\
			#       == ("(Shot.code IS NULL OR Shot.code != 'foo')"
			#		   if qshot.sql.SQA_1_4 else
			#		   "Shot.code != 'foo'")

			assert get_querystr('Shot', [['code', op.IS_NOT, 'foo']])\
			       == "Shot.code != 'foo'"

			self.assertIn(
				get_querystr('Shot', [['code', op.IS_NOT, ['foo', 'bar']]]),
				(
					"(Shot.code NOT IN ('foo', 'bar'))",
					"Shot.code NOT IN ('foo', 'bar')",
				),
			)

		# ..............................................................................
		assert get_querystr('Shot', [['code', op.IS, ['foo', 'bar', '', None]]])\
		       == get_querystr('Shot', [['code', op.IS, ['foo', 'bar', '']]])\
		       == get_querystr('Shot', [['code', op.IS, ['foo', 'bar', None]]])

		self.assertIn(
			get_querystr('Shot', [['code', op.IS, ['foo', 'bar', '', None]]]),
			(
				"(Shot.code IS NULL OR Shot.code IN ('', 'foo', 'bar'))",
				"(Shot.code IS NULL OR Shot.code IN ('', 'foo', 'bar'))",
			),
		)


		# ..............................................................................

		assert get_querystr('Shot', [['code', op.IS_NOT, ['foo', 'bar', '', None]]])\
		       == get_querystr('Shot', [['code', op.IS_NOT, ['foo', 'bar', '']]])

		self.assertIn(
			get_querystr('Shot', [['code', op.IS_NOT, ['foo', 'bar', '', None]]]),
			(
				"Shot.code IS NOT NULL AND (Shot.code NOT IN ('', 'foo', 'bar'))",
				"Shot.code IS NOT NULL AND Shot.code NOT IN ('', 'foo', 'bar')",
			),
		)

		# ..............................................................................

		assert get_querystr('Shot', [['code', op.IS, ['', None]]])\
		    == "(Shot.code IS NULL OR Shot.code IN (''))"

		self.assertIn(
			get_querystr('Shot', [['code', op.IS_NOT, ['', None]]]),
		      ("Shot.code IS NOT NULL AND (Shot.code NOT IN (''))"
				,
				"Shot.code IS NOT NULL AND Shot.code NOT IN ('')"))

		# ..............................................................................

		assert (
			get_querystr('Shot', [['code', 'is', '$NULL']])
			== get_querystr('Shot', [['code', 'is', '']])
			== get_querystr('Shot', [['code', 'is', None]])
		)
		self.assertIn(
			get_querystr('Shot', [['code', 'is', '$NULL']]),
			(
				"(Shot.code IS NULL OR Shot.code = '')",
				"(Shot.code IS NULL OR Shot.code = '')",
			),
		)


		assert get_querystr('Shot', [['code', 'is_not', '$NULL']]) \
			== get_querystr('Shot', [['code', 'is_not', '']]) \
		    == get_querystr('Shot', [['code', 'is_not', None]])\
		    == "Shot.code IS NOT NULL AND Shot.code != ''"

	def test_is_isnot(self):
		self._do_test_is_isnot(include_null=True)

	def test_is_isnot__exclude_null(self):
		query_condition.INCLUDE_NULL = False
		self._do_test_is_isnot(include_null=False)
		query_condition.INCLUDE_NULL = True

	def test_number_columns(self):
		query_condition.make_is_isnot_expr
		assert get_querystr('Shot', [['rotate', op.IS, 90]])\
		    == "Shot.rotate = 90"
		assert get_querystr('Shot', [['rotate', op.IS_NOT, 90]])\
		    == "(Shot.rotate IS NULL OR Shot.rotate != 90)"

		assert get_querystr('Shot', [['rotate','is', (90, 180)]])\
		    == "Shot.rotate IN (90, 180)"

		assert get_querystr('Shot', [['rotate','is', None]])\
		    == "Shot.rotate IS NULL"
		assert get_querystr('Shot', [['rotate','is', '']])\
		    == "Shot.rotate IS NULL"

		assert get_querystr('Shot', [['rotate','is', (None, 90)]])\
		    == "(Shot.rotate IS NULL OR Shot.rotate = 90)"
		assert get_querystr('Shot', [['rotate','is', (None, '', 0, 1, 90)]])\
		    == "(Shot.rotate IS NULL OR Shot.rotate IN (0, 1, 90))"

		assert get_querystr('Shot', [['rotate','is_not', (None, 90)]])\
		    == "Shot.rotate IS NOT NULL AND Shot.rotate != 90"

		self.assertIn(
			get_querystr('Shot', [['rotate', 'is_not', (None, '', 0, 1, 90)]]),
			(
				'Shot.rotate IS NOT NULL AND (Shot.rotate NOT IN (0, 1, 90))',
				"Shot.rotate IS NOT NULL AND Shot.rotate NOT IN (0, 1, 90)",
			),
		)

		query_condition.INCLUDE_NULL = False
		assert get_querystr('Shot', [['rotate', op.IS_NOT, 90]]) == "Shot.rotate != 90"
		query_condition.INCLUDE_NULL = True

	def _do_test_smaller_larger(self, include_null):
		assert get_querystr('Shot', [['rotate', op.IS, 90]])\
		    == "Shot.rotate = 90"

		q =  get_querystr('Shot', [['rotate', op.IS_NOT, 90]])
		assert q == ("(Shot.rotate IS NULL OR Shot.rotate != 90)"
		             if include_null else
		             "Shot.rotate != 90")

		assert get_querystr('Shot', [['rotate', op.LARGER, 90]])\
		    == "Shot.rotate > 90"

		q = get_querystr('Shot', [['rotate', op.SMALLER, 90]])
		assert q == ("(Shot.rotate IS NULL OR Shot.rotate < 90)"
		             if include_null else
		             "Shot.rotate < 90")

		q = get_querystr('Shot', [['rotate', op.SMALLER_OR_EQUAL, 90]])
		assert q == ("(Shot.rotate IS NULL OR Shot.rotate <= 90)"
		             if include_null else
		             "Shot.rotate <= 90")

		assert get_querystr('Shot', [['rotate', op.LARGER_OR_EQUAL, 90]])\
		    == "Shot.rotate >= 90"

		# When passing NULL filter, result looks kind'a silly:
		q = get_querystr('Shot', {
		    'conditions': [
		        ['rotate', op.SMALLER, 90],
		        ['rotate', op.IS, None]],
		    'operator': op.ANY
		})
		assert q==('(Shot.rotate IS NULL OR Shot.rotate < 90 OR Shot.rotate IS NULL)'
		             if include_null else
		             "(Shot.rotate < 90 OR Shot.rotate IS NULL)")

		q = get_querystr('Shot', {
		    'conditions': [
		        ['rotate', op.IS, None],
		        ['rotate', op.SMALLER, 90]],
		    'operator': op.ANY
		})
		assert q==('(Shot.rotate IS NULL OR Shot.rotate IS NULL OR Shot.rotate < 90)'
		             if include_null else
		             "(Shot.rotate IS NULL OR Shot.rotate < 90)")

	def test_smaller_larger(self):
		self._do_test_smaller_larger(True)

	def test_smaller_larger__exclude_null(self):
		query_condition.INCLUDE_NULL = False
		self._do_test_smaller_larger(False)
		query_condition.INCLUDE_NULL = True

	def test_between(self):
		assert get_querystr('Shot', [['rotate', 'between', (66, 666)]])\
		    == "Shot.rotate >= 66 AND Shot.rotate <= 666"
		assert get_querystr('Shot', [['rotate', 'not_between', (66, 666)]])\
		    == "(Shot.rotate IS NULL OR Shot.rotate < 66 OR Shot.rotate > 666)"

	def test_between__exclude_null(self):
		query_condition.INCLUDE_NULL = False

		assert get_querystr('Shot', [['rotate', 'between', (66, 666)]])\
		    == "Shot.rotate >= 66 AND Shot.rotate <= 666"
		assert get_querystr('Shot', [['rotate', 'not_between', (66, 666)]])\
		    == "(Shot.rotate < 66 OR Shot.rotate > 666)"

		query_condition.INCLUDE_NULL = True

	def test_empty_value__text_columns(self): # moved in filters branch?
		assert get_querystr('Shot', [['code', 'is', ['foo', 'bar']]])\
		    == "Shot.code IN ('foo', 'bar')"
##		# fails:
##		get_querystr('Shot', [['code','is_not', ['foo', 'bar']]])\
##		    == "Shot.code NOT IN ('foo', 'bar')"


		assert get_querystr('Shot', [['code', 'is', ['foo', 'bar', '', None]]])\
		    == "(Shot.code IS NULL OR Shot.code IN ('', 'foo', 'bar'))"

		self.assertIn(
			get_querystr('Shot', [['code', 'is_not', ['foo', 'bar', '', None]]]),
			(
				"Shot.code IS NOT NULL AND (Shot.code NOT IN ('', 'foo', 'bar'))",
				"Shot.code IS NOT NULL AND Shot.code NOT IN ('', 'foo', 'bar')",
			)
		)


		assert get_querystr('Shot', [['code','is', ['', None]]])\
		    == "(Shot.code IS NULL OR Shot.code IN (''))"

		self.assertIn(
			get_querystr('Shot', [['code', 'is_not', ['', None]]]),
			(
				"Shot.code IS NOT NULL AND (Shot.code NOT IN (''))",
				"Shot.code IS NOT NULL AND Shot.code NOT IN ('')",
			),
		)


		assert get_querystr('Shot', [['code', 'is', '$NULL']]) \
			== get_querystr('Shot', [['code', 'is', '']]) \
		    == get_querystr('Shot', [['code', 'is', None]])\
		    == "(Shot.code IS NULL OR Shot.code = '')"

		assert get_querystr('Shot', [['code', 'is_not', '$NULL']]) \
			== get_querystr('Shot', [['code', 'is_not', '']]) \
		    == get_querystr('Shot', [['code', 'is_not', None]])\
		    == "Shot.code IS NOT NULL AND Shot.code != ''"

		# is not must incude NULL results

		assert get_querystr('Shot', [['code','is_not', 'boober']])\
		    == "(Shot.code IS NULL OR Shot.code != 'boober')"

	def test_empty_value__number_columns(self): # moved in filters branch?
		assert get_querystr('Shot', [['rotate', 'is', 90]])\
		    == "Shot.rotate = 90"
		assert get_querystr('Shot', [['rotate','is_not', 90]])\
		    == '(Shot.rotate IS NULL OR Shot.rotate != 90)'

		assert get_querystr('Shot', [['rotate','is', (90, 180)]])\
		    == "Shot.rotate IN (90, 180)"

		assert get_querystr('Shot', [['rotate','is', None]])\
		    == "Shot.rotate IS NULL"
		assert get_querystr('Shot', [['rotate','is', '']])\
		    == "Shot.rotate IS NULL"

		assert get_querystr('Shot', [['rotate','is', (None, 90)]])\
		    == "(Shot.rotate IS NULL OR Shot.rotate = 90)"
		assert get_querystr('Shot', [['rotate','is', (None, '', 0, 1, 90)]])\
		    == "(Shot.rotate IS NULL OR Shot.rotate IN (0, 1, 90))"

		assert get_querystr('Shot', [['rotate','is_not', (None, 90)]])\
		    == "Shot.rotate IS NOT NULL AND Shot.rotate != 90"

		assert fnmatch(
			get_querystr('Shot', [['rotate','is_not', (None, '', 0, 1, 90)]]),
			"Shot.rotate IS NOT NULL AND*Shot.rotate NOT IN (0, 1, 90)*"
		)

class TestFilters_textsearch(unittest.TestCase):

	def _textsearch(self, text):
		return _format_query(api._fnd('Shot', text_search=text))

	def test_textsearch__shot__magic_shotname(self):
		# Quick and dirty test of text search - we will clean up that code bigtime
		# and write separate tests for it

		# len doesnt work properly when running test in WingIDE, so just
		# make sure query gets executed first
		WINGDB_ACTIVE = os.getenv('WINGDB_ACTIVE')

		if qshot._NAVIGATION_HELPER:
			from qshot.api.scratch import text_search
		prj = m.Project('wsdjskjdksjdkjsd')
		#prj.add_to_session()
		S = m.Shot
		qvisten_shotnames = [
			'q001.0_s001.0', 'q001.0_s001.0b', 'q001.0_s001.5',
			'q001.0_s002.0', 'q001.0_s003.0',  'q001.0_s004.0',
			'q001.0_s011.0', 'q001.0_s012.0',  'q001.0_s013.0',
			'q017.0_s001.0', 'q017.0_s001.5',  'q017.0_s001.5b',
			'q017.0_s002.0', 'q017.0_s003.0',
			'q027.0_s002.0', 'q027.0_s002.5b', 'q027.0_s002.5', 'q027.0_s002.0'
		]
		qvisten_shots = dict((code, S(code, project=prj)) for code in qvisten_shotnames)
		[s.add_to_session() for s in qvisten_shots.values()]
		S.commit()
		project_clause = ' AND Shot.project_id = %i' % prj.id

		fuckball = api._fnd('Shot')
		if WINGDB_ACTIVE:
			fuckball.execute()
		assert len(fuckball) > len(qvisten_shotnames) # 18==18 damnit, on api-dev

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
		assert [s.code for s in shots3]  == [
			'q001.0_s001.0', 'q001.0_s001.0b', 'q001.0_s001.5',
			'q001.0_s011.0', 'q001.0_s012.0',  'q001.0_s013.0',
			'q017.0_s001.0', 'q017.0_s001.5', 'q017.0_s001.5b'
		]


		shots4 = api._fnd('Shot', project=prj, text_search='q1')
		assert "Shot.code LIKE 'q001%'"+project_clause in _format_query(shots4)

		shots5 = api._fnd('Shot', project=prj, text_search='s1')
		assert "Shot.code LIKE '%s001%'"+project_clause in _format_query(shots5)
		assert [s.code for s in shots5] == [
			'q001.0_s001.0', 'q001.0_s001.0b', 'q001.0_s001.5',
			'q017.0_s001.0', 'q017.0_s001.5',  'q017.0_s001.5b',
		]

	def test_textsearch__shot__not_magic_shotname(self):
		self.assertEqual(
			self._textsearch('foo barf 123'), (
				"(Shot.code LIKE '%foo barf 123%'"
				" OR Shot.title LIKE '%foo barf 123%'"
				" OR Shot.description LIKE '%foo barf 123%')"
			)
		)

		# Completely wrong and stupid result, but will deal with it later...
		self.assertEqual(
			self._textsearch("['a', 'b', 'c']"),
			"(Shot.code IN ('[''a'',', '''b'',', '''c'']')"
			" OR Shot.title LIKE '%[''a'', ''b'', ''c'']%'"
			" OR Shot.description LIKE '%[''a'', ''b'', ''c'']%')"
		)

	def test_textsearch__digits(self):
		if qshot._NAVIGATION_HELPER:
			from qshot.api.scratch import text_search
		self.assertEqual(   self._textsearch('1, 2, 3'),   'Shot.id IN (1, 2, 3)')
		self.assertEqual(   self._textsearch('[1, 2, 3]'), 'Shot.id IN (1, 2, 3)')
		self.assertNotEqual(self._textsearch('1 2 3'),     'Shot.id IN (1, 2, 3)')
		self.assertEqual(   self._textsearch('1\n2\n3'),   'Shot.id IN (1, 2, 3)')

		foo = self._textsearch('s001, s002')
		self.assertIn("Shot.title LIKE '%s001, s002%'", foo)
		self.assertIn("Shot.description LIKE '%s001, s002%'", foo)
		self.assertIn("Shot.code IN ('s001,', 's002')", foo)

def run():
	run_test(Test_api_filters__empty_values)
	run_test(Test_api_filters)
	run_test(Test_api_filters__like)

if __name__=='__main__':
	run()
