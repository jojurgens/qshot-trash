import time
import re
import qshot
import qshot.sql.model as m
from scratch import *

"""
additional_filter_presets = [
    {
        "preset_name": "LATEST",
        "latest_by":   "ENTITIES_CREATED_AT"
    }
]
filters = [['code', 'is', 'ABC']]
result = sg.find('Version', filters = filters, additional_filter_presets = additional_filter_presets)


additional_filter_presets = [
    {
        "preset_name": "CUT_SHOT_VERSIONS",
        "cut_id":       1
    }
]
result = sg.find('Version', additional_filter_presets = additional_filter_presets)



Entity Type Preset Name       Preset Parameters   Allowed Preset Parameter Values
----------- -----------       -----------------   -------------------------------
Cut         LATEST            [string] latest_by  'REVISION_NUMBER':
                                                    Returns the cuts that have the
                                                    highest revision number.
                                                    This is typically used with a query
                                                    filter that returns cuts with the
                                                    same value for a given field
                                                    (e.g. code field). This preset
                                                    therefore allows to get
                                                    the Cut of that set that has
                                                    the highest revision_number value.

Version     CUT_SHOT_VERSIONS [int] cut_id        Valid Cut entity id.
                                                    Returns all Version entities
                                                    associated to the Shot entity
                                                    associated to the CutItems
                                                    of the given Cut.
                                                    This basically allows to find all
                                                    Versions associated to the given
                                                    Cut, via its CutItems.

            LATEST            [string] latest_by  'ENTITIES_CREATED_AT':
                                                    When dealing with multiple
                                                    Versions associated to a group
                                                    of entities, returns only the
                                                    last Version created for each
                                                    entity.
                                                    For example, when dealing with a
                                                    set of Shots, this preset allows
                                                    to find the latest Version created
                                                    for each of these Shots.

                                                  'BY_PIPELINE_STEP_NUMBER_AND_ENTITIES_CREATED_AT':
                                                    When dealing with multiple versions
                                                    associated to the same entity *and*
                                                    to Tasks, returns the Version
                                                    associated to the Task with highest
                                                    step.list_order.
                                                    If multiple Versions are found for
                                                    that step.list_order, only the
                                                    latest Version is returned.
                                                    This allows to isolate the Version
                                                    entity that is the farthest along
                                                    in the pipeline for a given entity.
                                                    For example, when dealing with a Shot
                                                    with multiple Versions, this preset
                                                    will return the Version associated
                                                    to the Task with the highest
                                                    step.list_order value.
"""



def date_condition(column, clause):
	"""Takes a column name and a string containing a week day, previous_week,
	this_week or next_week - and constructs a condition for date queries"""
	import datetime as dt
	from query_condition import get_days_in_week

	what = clause
	if what in ('monday','tuesday','wed','wednesday','thursday','friday','saturday','sunday'):
		monday = get_days_in_week()[0]
		days_in_week = {}
		for i in range(7):
			d = monday + dt.timedelta(i)
			days_in_week[d.strftime('%A').lower()] = d
			days_in_week[d.strftime('%a').lower()] = d
		condition = ['sched_date', 'is', days_in_week[what].strftime('%Y-%m-%d')]

	elif what=='today':
		today = dt.datetime.now().strftime('%Y-%m-%d')
		condition = ['sched_date', 'is', today.strftime('%Y-%m-%d')]

	elif what=='tomorrow':
		tomorrow = dt.date.today() + dt.timedelta(days=1)
		condition = ['sched_date', 'is', tomorrow.strftime('%Y-%m-%d')]

	elif what in ('prev_week','previous_week', 'this_week', 'next_week'):
		if what in ('prev_week','previous_week'):
			days = get_days_in_week(offset=-1)
		elif what=='this_week':
			days = get_days_in_week()
		else:
			days = get_days_in_week(offset=1)

		condition = {'operator': 'all',
		             'conditions': [['sched_date', 'larger_or_equal', days[0].strftime('%Y-%m-%d')],
		                            ['sched_date', 'smaller_or_equal', days[1].strftime('%Y-%m-%d')]]}
	else:
		raise qshot.FilterError("Unknown date argument: '%s'")
	return condition


def __check_records(records):
	if not records:
		return {}
	elif isinstance(user_records, (list, tuple)):
		return dict((x.id, x) for x in records)
	elif isinstance(records, dict):
		return records
	else:
		raise TypeError("'records' must be dict or list")
##	entity_ids = None
##	if all([[isinstance(x, DeclarativeBase) for x in entities]]):
##		pass
##	elif all([[isinstance(x, (int, long)) for x in entities]]):
##		entity_ids = entities
##	elif all([[isinstance(x, dict) for x in entities]]):
##		entity_ids = [x['id'] for x in entities]
##	else:
##		raise TypeError("All members of 'entities' msy be SqlAlchemy record, int or dict")
##	if entity_ids:
##		table = TABLES[link_type]
##		entities = table.find(getattr(table, 'id').in_(entity_ids))
##	return entities




##import _base as api_base
##def make_project_clause(table, project):
##	'''Constructs a project clause. This assumes that given table
##	is linked to ``sql.model.Project``, using ``project_id`` as foreign key.
##
##	``table`` may be the actual sqlalchemy table class, or just its name.
##
##	Project argument may be ``id``, ``code``, an instance of :sql.model.Project:
##	or an ID dict.
##	::
##
##	   prj = m.Project.find(code='my_project', id=1234)
##
##	   clause = make_project_clause('Asset', prj)
##	   # or
##	   clause = make_project_clause('Asset', 'my_project'))
##	   # or
##	   clause = make_project_clause('Asset', 1234)
##
##	   query = m.Asset.query(m.Asset.id).filter(clause)
##
##	   # result:
##	   # SELECT (...) FROM "Asset" WHERE "Asset".project_id = 1234
##		'''
##	condition = None
##	table = api_base.resolve_table(table)
##
##	cls__project_id = getattr(table, 'project_id')
##
##	if isinstance(project, (int,long)):
##		condition = cls__project_id == project
##	elif isinstance(project, (basestring)):
##		# todo: cache project names - NO, just pass the project id you sucker
##		tm = time.time()
##		projects = m.Project.query().filter(m.Project.code == project).all()
####		if if CONFIG.FANCY_PRINT:  # 2.x unimportant
####			print 'STUPID project query',round(time.time()-tm, 3)
####		#from find import execute_query
##		if projects:
##			condition = cls__project_id == projects[0].id
##	elif isinstance(project, m.Project):
##		condition = cls__project_id == project.id
####	elif isinstance(project, dict) and 'id' in project:
####		condition = cls__project_id == project['id']
##	else:
##		condition = cls__project_id == project['id']
##		#raise TypeError("'project' argument must be id, code or Project instance")
##
##	return condition


def resolve_project_argument(project):
	if isinstance(project, (int,long)):
		return project
	if isinstance(project, basestring):
		from find import execute_query
		project_id = execute_query("SELECT id from Project where code='%s'" % project)
		if not project_id:
			raise ArithmeticError('found nada')
		if len(project_id)>1:
			raise ArithmeticError('More than one')
		return project_id[0]['id']
	elif isinstance(project, dict) or hasattr(project, '__tablename__'):
		return project['id']


if __name__=='__main__':
	print resolve_project_argument('solan2')
	print resolve_project_argument({'id': 12342})
	print resolve_project_argument('knutsen')
	print resolve_project_argument(123)
	print

##def _test_make_project_clause():
##
##	m.set_sqlite_session('sqlite', in_memory=True)
##	pr1 = m.Project('prj1', id=9392)
##	pr2 = m.Project('prj2', id=3929)
##
##	m.Project.session.add_all([pr1,pr2])
##	m.Project.session.commit()
##
##	a = make_project_clause(m.Asset, pr1)
##	a = make_project_clause('Asset', pr1)
##	a = make_project_clause(m.Asset('x'), pr1)
##	b = make_project_clause(m.Asset, pr1.id)
##	c = make_project_clause(m.Asset, pr1.code)
##	d = make_project_clause(m.Asset, pr2)
##	e = make_project_clause(m.Asset, pr2.id)
##	f = make_project_clause(m.Asset, pr2.code)
##
##	a.right.value == b.right.value == c.right.value == 9329
##	d.right.value == e.right.value == f.right.value == 3929
##
##
##if __name__=='__main__':
##	_test_make_project_clause()
##	assert 1