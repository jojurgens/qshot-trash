import time
import re
import qshot.sql.model as m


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


# 2.2.7-hotfix
def solan_quicklink(shot_query, condition):
	import datetime as dt
	from qshot.api.query import get_days_in_week

	what = condition[2]
	if what in ('monday','tuesday','wed','wednesday','thursday','friday','saturday','sunday'):
		monday = get_days_in_week()[0]
		days_in_week = {}
		for i in range(7):
			d = monday + dt.timedelta(i)
			days_in_week[d.strftime('%A').lower()] = d
			days_in_week[d.strftime('%a').lower()] = d
		shot_query = shot_query.filter(m.Shot.sched_date == days_in_week[what].strftime('%Y-%m-%d'))
		return shot_query

	if what=='today':
		today = dt.datetime.now().strftime('%Y-%m-%d')
		shot_query = shot_query.filter(m.Shot.sched_date== today)

	elif what=='tomorrow':
		tomorrow = dt.date.today() + dt.timedelta(days=1)
		shot_query = shot_query.filter(m.Shot.sched_date == tomorrow.strftime('%Y-%m-%d'))

	elif what in ('prev_week','previous_week'):
		days = get_days_in_week(offset=-1)
		shot_query = shot_query.filter(m.Shot.sched_date >= days[0].strftime('%Y-%m-%d'),
		                               m.Shot.sched_date <= days[1].strftime('%Y-%m-%d'))

	elif what=='this_week':
		days = get_days_in_week()
		shot_query = shot_query.filter(m.Shot.sched_date >= days[0].strftime('%Y-%m-%d'),
		                               m.Shot.sched_date <= days[1].strftime('%Y-%m-%d'))

	elif what=='next_week':
		days = get_days_in_week(offset=1)
		shot_query = shot_query.filter(m.Shot.sched_date >= days[0].strftime('%Y-%m-%d'),
		                               m.Shot.sched_date <= days[1].strftime('%Y-%m-%d'))
	return shot_query


def get_next_shotnumber(shots, insert_after=None):
	if not shots:
		return 1
	import qconfig.naming as nm
	nm.shotnum(shots[-1])
	if not insert_after:
		shotnum = nm.shotnum(shots[-1])
		shotnum = int(str(shotnum).split('.')[0]) + 1
		return shotnum


def get_insert_shotnums(num_shots, insert_after, insert_before):
	import qconfig.naming as nm
	start = nm.shotnum(insert_after) + 1
	end = nm.shotnum(insert_before) - 1
	if not insert_after:
		shotnum = nm.shotnum(shots[-1])
		shotnum = int(str(shotnum).split('.')[0]) + 1
		return shotnum


def expand_shotname(text):
	try:
		chunks = text.split('%')
		for i, chunk in enumerate(chunks): # chunk = chunks[0] # and ('q' in chunk or 's' in chunk)\
			if all([x in 'qs.0123456789' for x in chunk])\
			   and len([x for x in re.finditer(chunk, 'q')]) <= 1\
			   and len([x for x in re.finditer(chunk, 's')]) <=1\
			   and any([x in '01234567890' for x in chunk]):

				if 'q' in chunk and 's' in chunk and chunk.startswith('q'):
					seq = chunk.split('q')[1].split('s')[0]
					shot = chunk.split('s')[1]
					chunks[i] = 'q%03d.0_s%03d.0' % (int(seq), int(shot))
				elif chunk.startswith('q'):
					chunks[i] = 'q%03d.0' % (int(chunk[1:]))
				elif chunk.startswith('s'):
					chunks[i] = 's%03d.0' % (int(chunk[1:]))
	except Exception as err:
		print 'Error: expand_shotname -', err
		return text

	return '%'.join(chunks)


def text_search(self, entity_type, text):
	q = self.query
	text = text.replace('*', '%').replace(' ', '%')

	if entity_type=='Asset':
		if all([x.isdigit() for x in text]):
			q = q.filter(m.or_(m.Asset.id==int(text), m.Asset.sg==int(text)))
		else:
			if len(text) < 3:
				text = text+'%'
			else:
				text = '%'+text+'%'

			q = q.filter(m.or_(
			    m.Asset.code.like(text),
			    m.Asset.description.like(text)))

	elif entity_type=='Task':
		# ADDED AFTER API!!!
		text = text.replace('*','%')
		text = expand_shotname(text)
		text = '%{0}%'.format(text)
		text = text.replace('%%','%')
		q = q.filter(m.Task.code.like(text))

	elif entity_type=='Shot':
		# shortname search
		# todo: Project config for shortnames; dont include q s
		if len(text)==3\
		and text[0] not in ('q','s')\
		and not text[0].isdigit() and text[1].isdigit() and text[2].isdigit():
			q = q.filter(m.Shot.shortname==text)

		# qvisten specific
		elif text.startswith('q') and len(text)>1 and all([x.isdigit() for x in text[1:]]):
			# string is q1, q01, q001
			num = int(text[1:])
			if num < 10:
				q = q.filter(m.or_(m.Shot.code.like('%%q%03d%%' % num),
				                   m.Shot.code.like('%%q%02d%%' % num),
				                   m.Shot.code.like('%%%s%%' % text)))
			elif num < 100:
				q = q.filter(m.or_(m.Shot.code.like('%%q%02d%%' % num),
				                   m.Shot.code.like('%%%s%%' % text)))
			else:
				q = q.filter(m.Shot.code.like('%%%s%%' % text))

		else:
			text = text.replace('*','%').replace('%%','%')
			text = expand_shotname(text)
			text = '%{0}%'.format(text)
			text = text.replace('%%','%')


			if self.args.get('project') == 'solan2':
				q = q.filter(m.or_(
					        m.Shot.code.like(text),
					        m.Shot.title.like(text),
					        m.Shot.description.like(text),
##					        m.Shot.location.like(text),
##					        m.Shot.time_of_day.like(text),
##
##					        m.Shot.sm_notes.like(text),
##					        m.Shot.sm_anim.like(text),
##					        m.Shot.sm_puppet.like(text),
##					        m.Shot.sm_rig.like(text),
##					        m.Shot.sm_vfx.like(text),
##					        m.Shot.sm_set.like(text),
##					        m.Shot.sm_camera.like(text),
##					        m.Shot.sm_moco.like(text),
##					        m.Shot.sm_prop_anim.like(text),
##					        m.Shot.sm_prop_special.like(text)
				))
			else:
				q = q.filter(m.or_(
					        m.Shot.code.like(text),
					        m.Shot.title.like(text),
					        m.Shot.description.like(text),
					        m.Shot.location.like(text),
					        m.Shot.time_of_day.like(text)))



	elif entity_type=='Version':
		text = text.replace('*','%').replace('%%','%').replace('\\','/')
		text = expand_shotname(text)
		text = '%{0}%'.format(text)
		text = text.replace('%%','%')

		q = q.filter(m.or_(m.Version.code.like(text),
		                   m.Version.name.like(text),
		                   m.Version._errors.like(text),
		                   m.Version.comment.like(text),
		                   m.Version.path_root.like(text)))

	return q



import qshot.api._base as api_base
def make_project_clause(table, project):
	'''Constructs a project clause. This assumes that given table
	is linked to ``sql.model.Project``, using ``project_id`` as foreign key.

	``table`` may be the actual sqlalchemy table class, or just its name.

	Project argument may be ``id``, ``code``, an instance of :sql.model.Project:
	or an ID dict.
	::

	   prj = m.Project.find(code='my_project', id=1234)

	   clause = make_project_clause('Asset', prj)
	   # or
	   clause = make_project_clause('Asset', 'my_project'))
	   # or
	   clause = make_project_clause('Asset', 1234)

	   query = m.Asset.query(m.Asset.id).filter(clause)

	   # result:
	   # SELECT (...) FROM "Asset" WHERE "Asset".project_id = 1234
		'''
	condition = None
	table = api_base.resolve_table(table)

	cls__project_id = getattr(table, 'project_id')

	if isinstance(project, (int,long)):
		condition = cls__project_id == project
	elif isinstance(project, (basestring)):
		# todo: cache project names - NO, just pass the project id you sucker
		tm = time.time()
		projects = m.Project.query().filter(m.Project.code == project).all()
##		if if CONFIG.FANCY_PRINT:  # 2.x unimportant
##			print 'STUPID project query',round(time.time()-tm, 3)
##		#from qshot.api.find import execute_query
		if projects:
			condition = cls__project_id == projects[0].id
	elif isinstance(project, m.Project):
		condition = cls__project_id == project.id
	elif isinstance(project, dict) and 'id' in project:
		condition = cls__project_id == project['id']
	else:
		raise TypeError("'project' argument must be id, code or Project instance")

	return condition


def _resolve_project_argument(project):
	if isinstance(project, (int,long)):
		return project
	if isinstance(project, basestring):
		from qshot.api.find import execute_query
		project_id = execute_query("SELECT id from Project where code='%s'" % project)
		if not project_id:
			raise ArithmeticError('found nada')
		if len(project_id)>1:
			raise ArithmeticError('More than one')
		return project_id[0]['id']
	elif isinstance(project, dict) or hasattr(project, '__tablename__'):
		return project['id']


if __name__=='__main__':
	print _resolve_project_argument('solan2')
	print _resolve_project_argument({'id': 12342})
	print _resolve_project_argument('knutsen')
	print _resolve_project_argument(123)
	print

def _test_make_project_clause():

	m.set_sqlite_session('sqlite', in_memory=True)
	pr1 = m.Project('prj1', id=9392)
	pr2 = m.Project('prj2', id=3929)

	m.Project.session.add_all([pr1,pr2])
	m.Project.session.commit()

	a = make_project_clause(m.Asset, pr1)
	a = make_project_clause('Asset', pr1)
	a = make_project_clause(m.Asset('x'), pr1)
	b = make_project_clause(m.Asset, pr1.id)
	c = make_project_clause(m.Asset, pr1.code)
	d = make_project_clause(m.Asset, pr2)
	e = make_project_clause(m.Asset, pr2.id)
	f = make_project_clause(m.Asset, pr2.code)

	a.right.value == b.right.value == c.right.value == 9329
	d.right.value == e.right.value == f.right.value == 3929


if __name__=='__main__':
	_test_make_project_clause()
	assert 1