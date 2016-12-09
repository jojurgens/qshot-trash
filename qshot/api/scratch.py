import time
import re
import qshot.sql.model as m
import qshot.sql.helpers as sqh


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


def text_search(self, entity_type, text, hacky_args=None):
	text = text.strip()
	if '\n' in text:
		# this could be note/comment text, but nevermind
		chunks = [x.strip() for x in text.split('\n')]
		if all([x.isdigit() for x in ''.join(chunks)]):
			self.query = self.query.filter(self.table.id.in_(map(int, chunks)))
		#elif entity_type.in_('Shot','Sequence')\
		#     and all([x in ('0123456789,') for x in text]):
		else:
			# Always search for code when string contains line breaks. This won't let
			# us search for text in notes, description, etc with linebreaks though
			self.query = self.query.filter(self.table.code.in_(chunks))
		return self.query

	elif text.strip().startswith('['):
		# cheap id/code search hack, when passing Python list
		text = text.strip().replace('[','').replace(']','').replace(' ','')\
		                   .replace("u'",'').replace("'",'')
		values = text.split(',')
		if all([x in ('0123456789,') for x in text]):
			self.query = self.query.filter(self.table.id.in_(values))
		else:
			self.query = self.query.filter(self.table.code.in_(values))
		return self.query

	if 'qshot://' in text:
		projectname, entity_type, values = \
		    text.strip().replace('qshot://','').split('/')
		key, values = values.split('=')
		values = values.split(',')
		if key == 'id':
			self.query = self.query.filter(
			    self.table.id.in_(map(int,values)))
		else:
			self.query = self.query.filter(
			    self.table.code.in_(values))
		return self.query

	if any([text.startswith(x+':') for x in ('id','cut_duration','cut_in','cut_out',
	                                         'edit_in','edit_out')]):
		# just some hacky searching of specific columns
		key = text.split(':')[0]
		value = int(text.split(':')[1].strip())
		self.query = self.query.filter(getattr(self.table,key)==value)
		return self.query

	q = self.query
	if entity_type == 'Shot':
		import qshot.api.shot as api_shot
		wildcard_text = api_shot.shot_searchstring(text)
		if wildcard_text:
			wildcard_text = wildcard_text.replace('*','%')
			text = text.replace('*','%')
			if not text.startswith('%'):
				text = '%'+text
			if not text.endswith('%'):
				text += '%'
			q = q.filter(m.Shot.code.like(wildcard_text))
			#sqh.print_query(q)
		elif ',' or ' ' in text:
			if ',' in text:
				tokens = [x.strip() for x in text.split(',')]
			else:
				tokens = [x.strip() for x in text.split(' ')]
			if all([x.isdigit() for x in ''.join(tokens)]):
				q = q.filter(m.Shot.id.in_(map(int,tokens)))
			else:
				q = q.filter(m.or_(m.Shot.code.in_(tokens),
				                   m.or_(m.Shot.title.like('%'+text+'%'),
				                         m.Shot.description.like('%'+text+'%'))))
		#print 'TEXT SEARCH:'
		#sqh.print_query(q)
		#print
		return q


	if entity_type in ('Task','Take','Version'):
		# Attempt to use ``shot_searchstring`` with these enttypes
		# If searh string contains compatible values, we'll use that for searching
		import qshot.api.shot as api_shot
		wildcard_text = api_shot.shot_searchstring(text)
		if wildcard_text:
			wildcard_text = wildcard_text.replace('*','%')
			if not wildcard_text.endswith('%'):
				wildcard_text += '%'
			q = q.filter(m.TABLES[entity_type].code.like(wildcard_text+'%'))
			return q

	q = self.query
	text_orig = text
##	text = text.replace(' ', ',').replace('\n', ',')
	if entity_type != 'Shot':
		text = text.replace(',,',',')
		if ',' in text:
			codes = [x.strip() for x in text.split(',')]
			q = q.filter(m.or_(self.table.code.in_(codes)))
			return q
		elif '\n' in text:
			codes = [x.strip() for x in text.split('\n')]
			q = q.filter(m.or_(self.table.code.in_(codes)))
			return q

	# todo: Handle space as comma when searching for multiple_ But can interfere with expand shiotname
	text = text.replace('*', '%')

	if entity_type=='Asset':
		if all([x.isdigit() for x in text]):
			q = q.filter(m.or_(m.Asset.id==int(text), m.Asset.sg==int(text)))
		else:
			if len(text) < 3:
				text_wc = text+'%'
			else:
				text_wc = '%'+text+'%'

			clauses = [m.Asset.code.like(text_wc),
			           m.Asset.description.like(text_wc)]

			if ' ' in text:
				clauses.append(m.Asset.code.in_(text.replace('  ',' ').split(' ')))
			q = q.filter(m.or_(*clauses))

	elif entity_type=='Task':
		text = text.replace('*','%')
		#text = expand_shotname(text)
		text = '%{0}%'.format(text)
		text = text.replace('%%','%')
		q = q.filter(m.Task.code.like(text))

	elif entity_type=='Take':
		text_wc = text.replace('*','%')
		#text = expand_shotname(text)
		text_wc = '%{0}%'.format(text_wc)
		text_wc = text_wc.replace('%%','%')

		clauses = (m.Take.code.like(text_wc)
		           | m.Take.audio.like(text_wc)
		           | m.Take.comment.like(text_wc)
		           | m.Take.animator.__eq__(text)
		           | m.Take.lighting_camera.__eq__(text)
		           | m.Take.camera_assistant.__eq__(text)
		           | m.Take.camera.__eq__(text)
		           | m.Take.lens.__eq__(text)
		           | m.Take.aperture.__eq__(text)
		           | m.Take.shutter.__eq__(text) )

		if '.dgn' in text: # q006-0_s007-0.dgn
			dragon_shotname = text.replace('-','.').replace('.dgn','')
			clauses  = (clauses
			            | m.Take.code.like(dragon_shotname+'%')
			            | m.Take.shotname.__eq__(dragon_shotname))

		q = q.filter(clauses)


	elif entity_type=='Version':
		text = text.replace('*','%').replace('%%','%').replace('\\','/')
		#text = expand_shotname(text)
		text = '%{0}%'.format(text)
		text = text.replace('%%','%')

		q = q.filter(m.or_(m.Version.code.like(text),
				           m.Version.name.like(text),
				           m.Version._errors.like(text),
				           m.Version.comment.like(text),
				           m.Version.path_root.like(text)))

	sqh.print_query(q)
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


##if __name__=='__main__':
##	_test_make_project_clause()
##	assert 1