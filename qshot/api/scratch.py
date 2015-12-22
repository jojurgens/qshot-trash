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


import qshot
import qconfig.naming as naming
@qshot.catch_errors
def expand_shotname(text):
	if naming.is_seqname(text):
		return text
	if naming.is_shotname(text):
		return text
	if naming.is_shot_shortname(text):
		return text
	if not text:
		return text
	sploink = text.split(' ')
	if len(sploink)==2\
	   and sploink[0].startswith('q') and len(sploink[0])>1 \
	   and all([x.isdigit() for x in sploink[0][1:]])\
	   and sploink[1].startswith('s') and len(sploink[1])>1 \
	   and all([x.isdigit() for x in sploink[1][1:]]):
		text = sploink[0]+sploink[1]
	else:
		text = text.lower().replace('*',' ').replace('%',' ').replace('  ',' ').replace('  ',' ')

	# helper functions---------------------------------------------------------
	def dragon_to_shotname():
		import fnmatch
		if len(text)>=13:
			x = text[:13]
			if (x[0],x[4],x[6:8]) == ('q', '-', '_s')\
			   and all([z.isdigit() for z in x[1:4]+x[5]+x[8:11]+x[12]]):
				return x.replace('-','.')
	if dragon_to_shotname():
		return dragon_to_shotname()

	def is_num(text):
		if '.' not in text and all([x.isdigit() for x in text]):
			return 'int'
		elif text.endswith('.'):
			return False
		elif all([x in ['1','2','3','4','5','6','7','8','9','.','0'] for x in text]):
			return 'float'
		return False

	def format_num(text):
		text = text.strip()
		typ = is_num(text)
		if typ=='float':
			splat = text.split('.')
			return '{0:03d}.{1}'.format(int(splat[0]), splat[1])
		elif typ=='int':
			return '{0:03d}.0'.format(int(text))

	# --------------------------------------------------------------------------

	# expand numbers to seq/shot names - Qvsiten specific
	# eg 1   > q001.0
	#    1.5 > q001.5
	#    1 2 > q001.0_s002.0
	if all([x in text for x in ('q','_','s')]) and len(text)<13:
		# q1_s1
		xx = text.replace('q','').replace('_',' ').replace('s','')
		if all([x in list('01234567890. ') for x in xx]):
			words = xx.split(' ')
	else:
		words = [w.strip() for w in text.split(' ') if w]

	if len(words)==1 and is_num(text):
		return 'q'+format_num(text)

	elif len(words)==1 and is_num(words[0]):
		return 'q'+format_num(text)

	elif len(words)==2 and is_num(words[0]) and is_num(words[1]):
		return 'q%s_s%s' % (format_num(words[0]), format_num(words[1]))

	elif len(words)==2 and is_num(words[0]) and is_num(words[1]):
		# seq/shot number
		return 'q{0:03d}.%_s{1:03d}.%'.format(int(words[0]), int(words[1]))

	# old style - q1s1
	# this will search the WHOLE text string for shotnames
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

	return '%'.join(chunks)

if __name__=='__main__':
	#for value in ('1 2','1_2','q1_s2','1.5 2','1.5 2.5','q1s1','q1 s1','q1s1'
	#              'q1s1','q001.0_s001.0','q001-0_s001-0.dgn'):	print expand_shotname('1 2')
	def check_shotname(text, expect):
		result = expand_shotname(text)
		if result == expect:
			print text.rjust(16), result
		else:
			print "\nERROR: '%s' - expected '%s'; got '%s'\n" % (text, expect, result)

	# uses naming.is_seqname(),is_shotname(),is_shot_shortname()
	check_shotname('q001.0',        'q001.0')
	check_shotname('q001.0_s001.0', 'q001.0_s001.0')
	check_shotname('s001.0',        's001.0')

	print
	check_shotname('120 1',         'q120.0_s001.0')
	check_shotname('q120 s1',       'q120.0_s001.0')

	print
	x = '1';      print x.rjust(16), expand_shotname(x)
	x = '001';    print x.rjust(16), expand_shotname(x)
	x = 'q1';     print x.rjust(16), expand_shotname(x)
	x = 'q01';    print x.rjust(16), expand_shotname(x)
	x = 'q001';   print x.rjust(16), expand_shotname(x)
	x = '1_2';    print x.rjust(16), expand_shotname(x)
	x = 'q1_s2';  print x.rjust(16), expand_shotname(x)
	x = '1.5 2';  print x.rjust(16), expand_shotname(x)
	x = '1.5 2.5';print x.rjust(16), expand_shotname(x)
	x = '001.5 002.5';print x.rjust(16), expand_shotname(x)
	x = 'q1s1';       print x.rjust(16), expand_shotname(x)
	x = 'q01s01';     print x.rjust(16), expand_shotname(x)
	x = 'q1';         print x.rjust(16), expand_shotname(x)
	x = 'q1 s1';      print x.rjust(16), expand_shotname(x)
	x = 'q1_s1';      print x.rjust(16), expand_shotname(x)
	x = 'q001_s01';   print x.rjust(16), expand_shotname(x)
	x = 'q001.5_s01';  print x.rjust(16), expand_shotname(x)
	x = 'q001.5_s01.5';  print x.rjust(16), expand_shotname(x)
	x = 'q1s1';          print x.rjust(16), expand_shotname(x)
	x = 'q001.0_s001.0'; print x.rjust(16), expand_shotname(x)
	x = 'q001-0_s001-0'; print x.rjust(16), expand_shotname(x)
	x = 'q001-0_s001-0.dgn'; print x.rjust(16), expand_shotname(x)
	x = '1a2323d1s.0_s02d';  print x.rjust(16), expand_shotname(x)
	1
"""FAIL:
q082_007
"""


def text_search(self, entity_type, text, hacky_args=None):
	text = text.replace('','')
	# better something like
	# qshot://hakkebakke/Shot/id:383,386-92,393
	# qshot://hakkebakke/Shot/code:q002.5_s034.0,q003.0_s034.0,q011.0_s034.0,q042.0_s034.0,q059.0_s034.0,q085.0_s034.0,q087.0_s034.0,q098.0_s034.0
	# qshot://hakkebakke/Shot/id:24561,24581,24599,24602,24608,24610,24612,24623,24632,24651
	if 'qshot://' in text:
		values = text.strip().split(':')[-1].split(',')
		if 'id:' in text:
			self.query = self.query.filter(self.table.id.in_(map(int,values)))
		else:
			self.query = self.query.filter(self.table.code.in_(values))
		return self.query
	elif text.strip().startswith('['):
		# cheap id/code search hack
		text = text.strip().replace('[','').replace(']','').replace(' ','')
		values = text.split(',')
		if all([x in ('0123456789,') for x in text]):
			self.query = self.query.filter(self.table.id.in_(values))
		else:
			self.query = self.query.filter(self.table.code.in_(values))
		return self.query

	if text.startswith('id:'):
		value = int(text.split(':')[1].strip())
		self.query = self.query.filter(self.table.id==value)
		return self.query
	q = self.query
	if entity_type == 'Shot':
		import qshot.api.shot as api_shot
		wildcard_text = api_shot.shot_searchstring(text)
		wildcard_text = wildcard_text.replace('*','%')
		text = text.replace('*','%')
		if not text.startswith('%'):
			text = '%'+text
		if not text.endswith('%'):
			text += '%'
		q = q.filter(m.or_(m.Shot.code.like(wildcard_text),
		                   m.or_(m.Shot.title.like(text),
		                         m.Shot.description.like(text))))
		sqh.print_query(q)

		print 'WILDCARD', text,'>',wildcard_text
		return q

	q = self.query
	text_orig = text
##	text = text.replace(' ', ',').replace('\n', ',')
	text = text.replace(',,',',')
	if ',' in text:
		codes = [x.strip() for x in text.split(',')]
		q = q.filter(m.or_(self.table.code.in_(codes)))
		return q

# too much magic - ow to treat spoaces in search string
##	elif ' ' in text:
##		if entity_type == 'Shot':
##			# spaces can denote multiple search citerias (same as comma, but we allow
##			# spaces to make life easier for the user), but may ALSO be some shortform
##			# of a shot name. So try expand_shotname first on the string
##			shotname_expanded = expand_shotname(text)
##			if shotname_expanded:
##				q = q.filter(m.Shot.code.like(shotname_expanded+'%'))
##				return q
##		# silly man: What if the space is part of a text string. Lord, just too much magic going on here
##		text = text.replace(' ',',')

	# todo: Handle space as comma when searching for multiple_ But can interfere with expand shiotname
	text = text.replace('*', '%')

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
		text = text.replace('*','%')
		text = expand_shotname(text)
		text = '%{0}%'.format(text)
		text = text.replace('%%','%')
		q = q.filter(m.Task.code.like(text))

##	elif entity_type=='Shot':
##		shotname_expanded = expand_shotname(text)
##		if shotname_expanded:
##			q = q.filter(m.Shot.code.like(shotname_expanded+'%'))
##		elif len(text)==3\
##			 and text[0] not in ('q','s')\
##			 and not text[0].isdigit() and text[1].isdigit() and text[2].isdigit():
##			q = q.filter(m.Shot.shortname==text)
##		else:
##			text = text.replace('*','%').replace('%%','%')
##			#if self.args.get('project') == 'solan2':
##			q = q.filter(m.or_(
##				m.Shot.code.like(text),
##				m.Shot.title.like(text),
##				m.Shot.description.like(text)))
####					        m.Shot.location.like(text),
####					        m.Shot.time_of_day.like(text),
####
####					        m.Shot.sm_notes.like(text),
####					        m.Shot.sm_anim.like(text),
####					        m.Shot.sm_puppet.like(text),
####					        m.Shot.sm_rig.like(text),
####					        m.Shot.sm_vfx.like(text),
####					        m.Shot.sm_set.like(text),
####					        m.Shot.sm_camera.like(text),
####					        m.Shot.sm_moco.like(text),
####					        m.Shot.sm_prop_anim.like(text),
####					        m.Shot.sm_prop_special.like(text)
####				))
####			else:
####				q = q.filter(m.or_(
####					        m.Shot.code.like(text),
####					        m.Shot.title.like(text),
####					        m.Shot.description.like(text),
####					        m.Shot.location.like(text),
####					        m.Shot.time_of_day.like(text)))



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