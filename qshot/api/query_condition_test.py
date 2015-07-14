from qshot import Path
from query_condition import m, do_condition, tag_hack, date

def test_like_queries():
	# test all variations of contains, startswith, endswith (LIKE, NOT LIKE)

	cond_4a = {'conditions': [{'conditions': [['title', 'contains', u'solan']]}]}
	assert str(do_condition(m.Shot, cond_4a)) == '"Shot".title LIKE :title_1'

	def predicate(*predicates):
		# just trying out a predicate helper function
		predicates = list(predicates)
		return {'conditions': [{'conditions': predicates}]}
	prd = predicate(['title', 'contains', u'solan'])
	assert prd == cond_4a


	def test_LIKE_condition(values, predicates, expect=''):
		if len(predicates)==3 and isinstance(predicates[0], basestring):
			predicates = [predicates]
		condition = {'conditions': [{'conditions': predicates}]}
		clause = do_condition(m.Shot, condition)

		if isinstance(values, basestring):
			assert clause.right.value == values
		else:
			for i, v in enumerate(values):
				assert clause.clauses[i].right.value == values[i]

		assert str(clause) == expect

	cond_4a = test_LIKE_condition('%solan%', ['title', 'contains',       u'solan'], '"Shot".title LIKE :title_1')
	cond_4b = test_LIKE_condition('%solan%', ['title', 'not_contains',   u'solan'], '"Shot".title NOT LIKE :title_1')
	cond_4c = test_LIKE_condition('solan%',  ['title', 'startswith',     u'solan'], '"Shot".title LIKE :title_1')
	cond_4d = test_LIKE_condition('solan%',  ['title', 'not_startswith', u'solan'], '"Shot".title NOT LIKE :title_1')
	cond_4e = test_LIKE_condition('%solan',  ['title', 'endswith',       u'solan'], '"Shot".title LIKE :title_1')
	cond_4f = test_LIKE_condition('%solan',  ['title', 'not_endswith',   u'solan'], '"Shot".title NOT LIKE :title_1')


	cond_4a = test_LIKE_condition(['%solan%', '%ludvig%'], ['title', 'contains',       [u'solan',u'ludvig']], '"Shot".title LIKE :title_1 OR "Shot".title LIKE :title_2')
	cond_4b = test_LIKE_condition(['%solan%', '%ludvig%'], ['title', 'not_contains',   [u'solan',u'ludvig']], '"Shot".title NOT LIKE :title_1 OR "Shot".title NOT LIKE :title_2')
	cond_4c = test_LIKE_condition(['solan%' , 'ludvig%' ], ['title', 'startswith',     [u'solan',u'ludvig']], '"Shot".title LIKE :title_1 OR "Shot".title LIKE :title_2')
	cond_4d = test_LIKE_condition(['solan%' , 'ludvig%' ], ['title', 'not_startswith', [u'solan',u'ludvig']], '"Shot".title NOT LIKE :title_1 OR "Shot".title NOT LIKE :title_2')
	cond_4e = test_LIKE_condition(['%solan' , '%ludvig' ], ['title', 'endswith',       [u'solan',u'ludvig']], '"Shot".title LIKE :title_1 OR "Shot".title LIKE :title_2')
	cond_4f = test_LIKE_condition(['%solan' , '%ludvig' ], ['title', 'not_endswith',   [u'solan',u'ludvig']], '"Shot".title NOT LIKE :title_1 OR "Shot".title NOT LIKE :title_2')



def test_like_queries2():
	# big bag of tests for contains, startswith, endswith (LIKE, NOT LIKE), combined with other clauses

	# project, one wildcard
	cond1 = {'conditions': [{'conditions': [['layer', 'startswith', [u'fx']]],
	                         'operator': 'all'},
	                        {'conditions': [['project_id', 'is', 408L]],
	                         'operator': 'all'}],
	         'operator': 'all'}
	clause1 = do_condition(m.Version, cond1)
	assert str(clause1) == '"Version".layer LIKE :layer_1 AND "Version".project_id = :project_id_1'


	# same as above, but with operator removed
	cond1b = {'conditions': [{'conditions': [['layer', 'startswith', [u'fx']]]},
	                        {'conditions': [['project_id', 'is', 408L]]}]}
	clause1b = do_condition(m.Version, cond1)
	assert str(clause1b) == ('"Version".layer LIKE :layer_1'
	                        ' AND "Version".project_id = :project_id_1')

	#---------------------------------------------------------------------------

	# project, 2 wildcards
	cond2 = {'conditions': [{'conditions': [['layer', 'startswith', [u'fx', u'custom']]],
	                         'operator': 'all'},
	                        {'conditions': [['project_id', 'is', 408L]],
	                         'operator': 'all'}],
	         'operator': 'all'}
	clause2 = do_condition(m.Version, cond2)
	assert str(clause2) == ('("Version".layer LIKE :layer_1'
	                        ' OR "Version".layer LIKE :layer_2)'
	                       ' AND "Version".project_id = :project_id_1')
	#print clause2

	# Same as above, but with project TWICE (bug)
	cond2b = {'conditions': [{'conditions': [['layer', 'startswith', [u'fx', u'custom']]],
	                          'operator': 'all'},
	                         {'conditions': [['project_id', 'is', 408L]],
	                          'operator': 'all'},
	                         {'conditions': [['project_id', 'is', 408L]],
	                          'operator': 'all'}],
	          'operator': 'all'}
	clause2b = do_condition(m.Version, cond2b)
	#print clause2b
	assert str(clause2b) == ('("Version".layer LIKE :layer_1 OR "Version".layer LIKE :layer_2) '
	                         'AND "Version".project_id = :project_id_1 '
	                         'AND "Version".project_id = :project_id_2')

	#---------------------------------------------------------------------------
	"""
	REMOVING operator=='all' from now on!
	"""

	# multiple wildcards and multiple none-wildcards
	cond3 = {'conditions': [{'conditions': [['step', 'is', [u'Block']]]},
	                        {'conditions': [['layer', 'is', [u'cloud', u'bg_hvalkanal']],
	                                        ['layer', 'startswith', [u'custom', u'fx']]],
	                         'operator': 'any'},
	                        {'conditions': [['project_id', 'is', 408L]]}]}
	clause3 = do_condition(m.Version, cond3)
	assert str(clause3) == ('"Version".step = :step_1'

	                       ' AND ("Version".layer IN (:layer_1, :layer_2)'
	                       ' OR "Version".layer LIKE :layer_3'
	                       ' OR "Version".layer LIKE :layer_4)'

	                       ' AND "Version".project_id = :project_id_1')

	# same as above, but each sub condituion separately
	clause3_a = do_condition(m.Version, cond3['conditions'][0])
	clause3_b = do_condition(m.Version, cond3['conditions'][1])
	clause3_c = do_condition(m.Version, cond3['conditions'][2])
	assert str(clause3_a) == '"Version".step = :step_1'
	assert str(clause3_b) == ('"Version".layer IN (:layer_1, :layer_2)'
	                         ' OR "Version".layer LIKE :layer_3'
	                         ' OR "Version".layer LIKE :layer_4')
	assert str(clause3_c) == '"Version".project_id = :project_id_1'

def test_tagstr():
	x1 = tag_hack(m.Shot.tagstr, 'is', 'abc')
	assert [c.right.value for c in x1.clauses] == ['abc', '%#abc#%', '%#abc', 'abc#%']
	assert str(x1) == ('"Shot".tagstr = :tagstr_1 OR "Shot".tagstr LIKE :tagstr_2'
	                 ' OR "Shot".tagstr LIKE :tagstr_3 OR "Shot".tagstr LIKE :tagstr_4')

	x2 = tag_hack(m.Shot.tagstr, 'is', ['abc','xyz'])
	assert [c.right.value for c in x2.clauses] == ['abc', '%#abc#%', '%#abc', 'abc#%',
	                                              'xyz', '%#xyz#%', '%#xyz', 'xyz#%']
	assert str(x2) == ('"Shot".tagstr = :tagstr_1 OR "Shot".tagstr LIKE :tagstr_2 OR "Shot".tagstr LIKE :tagstr_3 OR "Shot".tagstr LIKE :tagstr_4'
	                  ' OR "Shot".tagstr = :tagstr_5 OR "Shot".tagstr LIKE :tagstr_6 OR "Shot".tagstr LIKE :tagstr_7 OR "Shot".tagstr LIKE :tagstr_8')

	cond = do_condition(m.Shot, {'conditions': [{'conditions': [['tagstr', 'is', u'abc']]}]})
	assert str(cond) == str(x1)
	assert [c.right.value for c in cond.clauses] == [u'abc', '%#abc#%', '%#abc', 'abc#%']

def test_date():
	import datetime
	field = m.Shot.created_at
	d = datetime.date(2015, 6, 12)
	dt= datetime.datetime(2015, 6, 12, 12, 22, 31)
	d1 = date(field, 'is', d)
	d2 = date(field, 'is', dt)
	assert str(d1), d1.right.value == ('"Shot".created_at = :created_at_1', '2015-06-12')
	assert str(d2), d2.right.value == ('"Shot".created_at = :created_at_1','2015-06-12 12:22:31')
	d2 = date(field, 'is', dt)

COVERAGE = 1
if __name__=='__main__':
	if COVERAGE:
		import coverage
		cov_dir = Path(__file__).parent / 'coverage/query_condition'
		cov_dir.mkdir()
		cov_dir = str(cov_dir)
		cov = coverage.coverage()
		cov.start()

	test_like_queries()
	test_like_queries2()
	test_tagstr()
	test_date()

	if COVERAGE:
		cov.stop()
		cov.html_report(directory=cov_dir)
		Path(cov_dir, 'query_condition_py.html').startfile()