class Entity_base:
	def __fetch_1_2_many(self, other_type, filters=None, backref=None):
		"""
		# *self* is one, *other* is many

		ShotList.fetch_versions()
		ShotList.fetch_movies()
		TakeList.fetch_versions()
		"""
		order_by = {'Version': 'newest',
		            'Movie': 'file_date'}
		entity_type = self.entity_type.lower()
		pk = entity_type+'_id'
		entities = _find(other_type,
		                 order_by = order_by[other_type],
		                 **{pk: [s['id'] for s in self]})

		entities_by_parent_id = {}
		for x in entities:
			entities_by_parent_id.setdefault(x[pk], [])
			entities_by_parent_id[x[pk]].append(x)
			x.set_relationship_attr(entity_type, self._by_id[x[pk]])

		if backref is not False:
			if filters:
				raise _qshot.ArgumentError('Cannot use backref when also using filters')
			for x in self:
				otherside_entities = entities_by_parent_id.get(x['id'], [])
				x.set_relationship_attr(other_type.lower()+'s', otherside_entities)
		return entities


	def _DEPR_fetch_one2many_SHOTLIST_REFACTOR(self, entity_type):
		"""
		*self* is one, *other* is many.
		Only called by ShotList.fetch_versions(), ShotList.fetch_movies()

		Shot > movies
		Shot > versions
		"""
		order_by = {'Version': 'newest',
		            'Movie': 'file_date'}
		if isinstance(self, EntityList) and self._raw == []:
			return return_class(empty=True)

		# Pass project as well, so that we can use project specific model
		# settings (deferred columns etc)
		project = self._get_project(only_if_single=True)

		entities = _find(entity_type,
		                 shot_id = [s['id'] for s in self],
		                 query_magic = {'project': project},
		                 query_name = 'ShotList._DEPR_fetch_one2many_SHOTLIST_REFACTOR',
		                 order_by = order_by[entity_type])

		entities_by_shot = {}
		for x in entities:
			entities_by_shot.setdefault(x.shot_id, [])
			entities_by_shot[x['shot_id']].append(x)
			x.set_relationship_attr('shot', self._by_id[x.shot_id])
		for s in self:
			# only do this if no filters
			s.set_relationship_attr(entity_type.lower()+'s',
			                        entities_by_shot.get(s['id'], []))
		return entities



# QUERY
class QuerySet:
	def include_ids(self, ids):
##		condition = None
##		cls__project_id = getattr(self.table, 'project_id')
##
##		if isinstance(project, (int,long)):
##			condition = cls__project_id==project
##		elif isinstance(project, (basestring)):
##			# todo: cache project names - NO, just pass the project id you sucker
##			project = m.Project.query().filter(m.Project.code==project).one()
##			condition = cls__project_id==project.id
##		elif isinstance(project, m.Project):
##			condition = cls__project_id==project.id
##		else:
##			raise TypeError('project argument must be id, code or Project instance')

		self.query = self.query.filter(clause)
		return self

def _find_shots_by_task__NEW_STYLE(entity_type, shot_query, task_filters):

	"""
	if SOLAN_TASK_HACK:
		when = SOLAN_TASK_HACK[2]
##		if when=='shooting':
##			task_filters = {'conditions': [{'conditions': [['status', 'is', ['ip', 'rev', 'apr']],
##			                                               ['step', 'is', 'shoot'],
##			                                               ['projectname', 'is', u'solan2'],
##			                                               ['link_type', 'is', 'Shot']],
##			                                'operator': 'and'}],
##			                            'operator': 'all'}
##		else:
		alias = aliased(m.Task)
		if when=='today':
			today = dt.datetime.now().strftime('%Y-%m-%d')
			shot_query = shot_query.join(alias,m.Shot.tasks)\
		            .filter(alias.due_date == today)
##			shot_query = shot_query.join(alias,m.Shot.tasks)\
##				    .filter(alias.start_date == today,
##				            alias.start_date >= today)
		elif when=='this_week':
			days = get_days_in_week()
			shot_query = shot_query.join(alias,m.Shot.tasks)\
		            .filter(alias.due_date >= days[0].strftime('%Y-%m-%d'),
		                    alias.due_date <= days[1].strftime('%Y-%m-%d'))
		elif when=='tomorrow':
			tomorrow = dt.date.today() + dt.timedelta(days=1)
			shot_query = shot_query.join(alias,m.Shot.tasks)\
		            .filter(alias.due_date == tomorrow.strftime('%Y-%m-%d'))
		elif when=='next_week':
			days = get_days_in_week(offset=1)
			shot_query = shot_query.join(alias,m.Shot.tasks)\
		            .filter(alias.due_date >= days[0].strftime('%Y-%m-%d'),
		                    alias.due_date <= days[1].strftime('%Y-%m-%d'))

		#sqh.print_query(shot_query)
		return shot_query
	"""


# QUERY CONDITION


##from config import *

"""
api suggestions
find(['a','is','x'],['b','is','y'], operator='or')
find(a=x, b=y, operator='or')
find(a__lt=1, b__lt=2)
find({'a': {'lt': 1}})
find(tasks__status='ip')

find(tasks__users__firstname='jo')
find(['tasks.users.firstname','is','jo'])

clause:
   x=1, y=2
predicate:
   x=1
   column  comparison  value
   COLUMN   =     x
   COLUMN   LIKE  x
   COLUMN   IN    x

clause_operator
predicate_operator

"""


"""
		if isinstance(value, (list,tuple)):
			if any([isinstance(v, (list, tuple)) for v in value]):
				raise TypeError('filters contain list inside a list')
			values = []
			for v in value:
				try:
					# sooooo hacky
					if v.code:
						v = v.code
				except:
					pass
				if isinstance(v, dict):
					values = v['code'] # haha
				else:
					for v in values:
						if v == 'none':
							if comparison == 'is':
								value.append(and_(field == '', field == None))
							else:
								value.append(and_(field != '', field != None))
						else:
							values.append(v)

			if len(values)==1:
				if comparison =='is':
					clause = field==values[0]
				elif comparison =='is_not':
					clause = not_(field==values[0])
				else:
					raise Exception("Unsupported comparison operator: '%s'"%comparison)

			else:
				if comparison == 'is':
					clause = field.in_(values)
				elif comparison == 'is_not':
					clause = not_(field.in_(values))
"""


'''

You can subclass the base Query class to add your own methods:

from sqlalchemy.orm import Query

class MyQuery(Query):

  def all_active(self):
    return self.filter(User.is_active == True)

You then tell SQLAlchemy to use this new query class when you create the
session (docs here). From your code it looks like you might be using
Flask-SQLAlchemy, so you would do it as follows:

db = SQLAlchemy(session_options={'query_cls': MyQuery})
Otherwise you would pass the argument directly to the sessionmaker:

sessionmaker(bind=engine, query_cls=MyQuery)

As of right now, this new query object isn't that interesting because we
hardcoded the User class in the method, so it won't work for anything else. A
better implementation would use the query's underlying class to determine
which filter to apply. This is slightly tricky but can be done as well:

class MyOtherQuery(Query):

  def _get_models(self):
    """Returns the query's underlying model classes."""
    if hasattr(query, 'attr'):
      # we are dealing with a subquery
      return [query.attr.target_mapper]
    else:
      return [
        d['expr'].class_
        for d in query.column_descriptions
        if isinstance(d['expr'], Mapper)
      ]

  def all_active(self):
    model_class = self._get_models()[0]
    return self.filter(model_class.is_active == True)

Finally, this new query class won't be used by dynamic relationships (if you
have any). To let those also use it, you can pass it as argument when you\
  create the relationship:

users = relationship(..., query_class=MyOtherQuery)

'''

"""
deprecated from __init__



# count notes fail
##		if entity_type in ('Asset', 'Shot') and 'tasks' in joinedload:
##			columns = [m.Asset, m.func.count(m.Note.id)]
####			columns.extend(m.Asset.__table__._columns)
####			#session.query(Location, func.count(Work.id)).outerjoin(Work).group_by(Location)
####			columns = [Location, func.count(m.Note.id)]

##		if entity_type=='Asset':
##			# ASSET SPECIFIC
##			#if linked # clean up that shat
##			if filters.get('filters',{}).get('conditions'): # temp hack; gotta merge Shot and Asset filtering
##				import qshot.s ql._find.find_shots_scratch as scratch
##				#re load(scratch)
##				self.query = scratch._add_filters(self.table, self.query, filters['filters'])

##		if text_search:
##			if entity_type=='Asset':
##				clauses, text = [], text_search.replace('*', '%')
##				if all([x.isdigit() for x in text]):
##					self.query = self.query.filter(m.or_(m.Asset.id==int(text), m.Asset.sg==int(text)))
##				elif len(text) < 3:
##					self.query = self.query.filter(m.Asset.code.like('{0}%'.format(text)))
##				else:
##					self.query = self.query.filter(m.Asset.code.like('%{0}%'.format(text)))


# count notes fail
##		if entity_type in ('Asset', 'Shot') and 'tasks' in joinedload:
##			self.query = self.query.outerjoin(m.Note).group_by(m.Asset)

		#else:
		#	self.query = CLS.query(joinedload=joinedload, lazyload=lazyload)


"""


'''
DEPRECATE D FROM RETIRE





"""
SELECT post.*,
       count(like.id) AS num_likes
FROM post
LEFT JOIN like
ON post.id = like.post_id
GROUP BY post.id;

db.session.query(Post, db.func.count(Like.id)).outerjoin(Like).group_by(Post.id)
"""
"""
SELECT u.user_id, u.user_name, c.country FROM
table_user u , table_country c WHERE u.user_email = 'abc@def.com'

user, country = session.query(User, Country.country).join(Country).filter(User.user_email == 'abc@def.com').first()
"""
# shot.Shot.retired==1


"""
import sqlalchemy.orm
import qshot.sql.model as m
import _base as base

def retire(entity_type, ids):
	table = n.TABLES[entity_type]
	if entity_type=='Asset':
		joinedload = ['tasks', 'notes']
"""

##def retire(entity_type, entity_id):
##	has_tasks = False
##	has_assets = False
##	has_versions = False
##
##
##	#if entity_type == 'Asset':
##	columns = m.Asset.columns()
##	relatives = [k for k,v in m.Asset.columns().items() \
##                 if k not in ('created_by', 'updated_by')\
##                 if isinstance(v, sqlalchemy.orm.RelationshipProperty)]
##	['files', 'tasks', 'sequences', 'elements', 'tags', 'scenes', 'project', 'shots', 'notes']
##
##	entity_class = m.Asset
##	retire_linked = ['tasks', 'notes', 'files']
##	unlink = ['sequences', 'elements', 'tags', 'scenes', 'project', 'shots']
##	links = ['tasks', 'files', 'elements', 'notes', 'sequences',
##             'scenes', 'shots']
##
##	entity = entity_class.find_one(entity_class.id == entity_id,
##	                               joinedload = retire_linked + unlink)
##
##	for attr in retire_linked:
##		linked = getattr(entity, attr)
##		print attr, linked
##	print
##	for attr in unlink:
##		linked = getattr(entity, attr)
##		print attr, linked
##
##
##	entity.retired = True
##	entity.code = '%s %s' % (entity_id, entity.code)
##
##
##if __name__=='__main__':
##	retire('Asset', 3519)





##query_shots = Task.query(joinedload=['shot','asset'])\
##    .join(Shot).filter(Shot.retired==True)
##tasks_w_retired_shots = query_shots.all()
##query_assets = Task.query(joinedload=['asset']).join(Asset).filter(Asset.retired==True)
##tasks_w_retired_assets = query_assets.all()

##for t in tasks_w_retired_shots:
##	print 'retire shot task', t.projectname, t.code, t.shot
##	t.code = t.code + ' RETIRED SHOT'
##for t in tasks_w_retired_assets:
##	print 'retire asset task', t.projectname, t.code, t.asset
##	t.code = t.code + ' RETIRED ASSET'
##
##Task.commit()
'''


"""
DEPRECATED FROM FIND:


##	k,v = None, None
##	for k, v in kwargs.items():
##		if k in Task.columns():
##			expressions.append(getattr(Task, k)==v)
##		else:
##			raise ValueError(k)
##	del(kwargs,  k, v)


##
##	ARGS = locals().copy()
##	for k, v in ARGS.items():
##		if isinstance(v, _BinaryExpression):
##			expressions.append(v)
##			ARGS[k] = -1


##	                          ARGS['conditions'],
##	                          text_search = ARGS['text_search'],
##	                          columns = ARGS['columns'],
##	                          group_by = ARGS['group_by'],
##	                          order_by = ARGS['order_by'],
##	                          exclude_omitted = ARGS['exclude_omitted'],
##	                          joinedload = ARGS['joinedload'])



##	if ARGS['extract']:
##		return [t.extract() for t in queryset.all()]
##	elif ARGS['execute']:
##		return queryset.all()
##	else:
##		return queryset


##	# TASK SPECIFIC
##	for k, v in kwargs.items():
##		if k == 'project':
##			# but what the FUCK:
##			#q = q.filter(Task.project == v)
##			# gives us '`Task`.project_id = NULL'
##			q = q.filter(Task.project_id == v.id)
##			assert isinstance(v, m.Project)
##		elif k=='shot':
##			q = q.filter(Task.shot_id == v.id)
##		elif k=='asset':
##			q = q.filter(Task.asset_id == v.id)
##
##		else:
##			q = q.filter(getattr(Task, k) == v)



"""



##def get_user_task_count(entity_type='', projectname='', step='', print_timing=False):
##	"""
##	SELECT	User.id AS "id", User.name AS "name", User.shortname AS "shortname",
##    User.active AS "active", COUNT(User.id) AS "task_count",
##	User.sg AS "sg", User.active AS "active", User.path_thumbnail AS "path_thumbnail"
##FROM (SELECT Task.id AS `Task_id`  FROM Task
##	WHERE (Task.retired != 1 OR Task.retired IS NULL)
##		AND Task.link_type='Asset'
##		AND Task.projectname='pelle2'
##		AND Task.step='design'
##) AS anon_1
##INNER JOIN `x_Task_User` AS `x_Task_User_1` ON anon_1.`Task_id` = `x_Task_User_1`.`Task_id`
##INNER JOIN USER ON User.id = `x_Task_User_1`.`User_id`
##GROUP BY User.id
##ORDER BY User.name /* 8798 */
##
##
##	{'_user_task_count_conditions': {'projectname': 'pelle2', 'step': 'design'},
##	u'active': 1,
##	'entity_type': 'Asset',
##	u'id': 51L,
##	u'name': u'Are Austnes',
##	u'path_thumbnail': u'S:/pipeline/qshot_storage/thumbnails/Project/51/thumbnail_%i.png|320',
##	u'sg': 51L,
##	u'shortname': u'Are',
##	u'task_count': 5L}
## """
##	__debug('%s, %s, %s' % (entity_type, projectname, step))
##	tt = '\t\t'
##	query = ['''
##SELECT	User.id AS "id", User.name AS "name", User.shortname AS "shortname",
##    User.active AS "active", COUNT(User.id) AS "task_count",
##	User.sg AS "sg", User.active AS "active", User.path_thumbnail AS "path_thumbnail"
##FROM (SELECT Task.id AS `Task_id`  FROM Task
##	WHERE (Task.retired != 1 OR Task.retired IS NULL)''']
##	if entity_type:
##		query.append("\t\tAND Task.link_type='%s'"%entity_type)
##	if projectname:
##		query.append("\t\tAND Task.projectname='%s'"%projectname)
##	if step:
##		query.append("\t\tAND Task.step='%s'"%step)
##
##	query.append(''') AS anon_1
##INNER JOIN `x_Task_User` AS `x_Task_User_1` ON anon_1.`Task_id` = `x_Task_User_1`.`Task_id`
##INNER JOIN USER ON User.id = `x_Task_User_1`.`User_id`
##GROUP BY User.id
##ORDER BY User.name /* 8798 */''')
##
##	query = '\n'.join(query)
##
##	result = sqh.execute(query, print_query=False, print_timing=print_timing)
##	for r in result:
##		r['entity_type'] = entity_type
##		r['_user_task_count_conditions'] = {'step': step, 'projectname': projectname}
##
##	if print_timing:
##		print
##
##	return result




class QuerySet:
	##	rows = q.all()
	##	if not columns:
	##		result = [e.extract() for e in rows]
	##	else:
	##		result = []
	##		for r in rows:
	##			row_data = {}
	##			for i, f in enumerate(columns):
	##				key = '%s.%s' % (f.parententity.mapped_table.key, f.key)
	##				row_data[key] = r[i]
	##			result.append(row_data)

	##	result = {
	##		    'size_total': len(result),
	##		    'size_result': len(result),
	##		    'rows': rows,
	##		    'result': result,
	##		    'limit': None,
	##	        'query': q
	##		    }
	##	return result




##prinxt 'previous week',get_week(-1)
##prinxt 'this week', get_week()
##prinxt 'next week', get_week(1)



##prinxt '-1', get_days_in_month(offset=-1)
##prinxt ' 0', get_days_in_month()
##prinxt ' 1', get_days_in_month(offset=1)
##prinxt ' 1', get_days_in_month(offset=2)
##prinxt ' 1', get_days_in_month(offset=3)
##prinxt ' 1', get_days_in_month(offset=4)



##def find_shots_by_task(shot_query, task_filters):
##	import qshot.sql._find.find_tasks as f
##	reloax(f)
##	return f.find_shots_by_task(shot_query, task_filters)


##if __name__=='__main__':
##	from qshot.sql.model import Task, Note
##	TASKS = find_tasks({'operator': 'and',
##	                    'conditions': [
##	                        ['projectname', 'is', [u'big_buck_bunny']],
##	                        ['status', 'is', [u'rev']],
##	                        ['step', 'is', [u'anim']]]},
##	                   #columns=[m.Task.id, m.func.count(m.Note.id)],
##	                   group_by = Task.id
##	                   )
##
##	def find_notes_by_linked_entity(entity_type, linked_ids, extract=False):
##		#LOG('')
##		if entity_type=='Note':
##			return
##		table = m.TABLES[entity_type]
##
##		if isinstance(linked_ids, (int,long)):
##			joinedquery = Note.query().join(table.notes)\
##			    .filter(table.id==linked_id)
##		else:
##			joinedquery = Note.query().join(table.notes)\
##			    .filter(table.id.in_(linked_ids))
##		#sqh.print_query(joinedquery)
##
##		result = joinedquery.all()
##		if extract:
##			result = [x.extract() for x in result]
##		return result
##
##	linked_notes = find_notes_by_linked_entity('Task', [t.id for t in TASKS.result()])
##	linked_notes




# query.

##	for i, ff in enumerate(fancyfilters):
##		if len(ff)==1:
##			operators = {'=':'is', '!=':'is_not']
##			for k1, k2 in operators.
##			if '=' in ff:
##				col,val = [s.strip() for s in ff.split('=')]
##				fancyfilters[i] = [col, 'is',


##	def __FANCY_NEW_QUERY(self, conditions):
##		import query_condition as query_condition
##		if conditions not in (None, qshot.NO_VALUE, {}, -1):
##			#for cond in conditions['conditions']:
##			# hack bang bang
##			relational_clauses = {}
##
##			def recurse_conditions(condition):
##				"""Remove all relational clauses from conditions.
##				We'll add these to the query separately"""
##				if 'conditions' in condition:
##					return recurse_conditions(condition['conditions'])
##				else:
##					for cond2 in condition:
##						if 'conditions' in cond2:
##							return recurse_conditions(cond2['conditions'])
##						if isinstance(cond2, list) and isinstance(cond2[0], dict):
##							return recurse_conditions(cond2['conditions'])
##
##						col, operator, values = cond2
##						if col == 'assets':
##							relational_clauses.setdefault(col, [])
##							relational_clauses['assets'].append(cond2)
##							cond2 = cond2[:]
##							# stupid ugly hack - just rename the column for
##							# relational clauses, so that query_condition.do_condition skips them
##							cond2[0] = 'RELATIONAL HACK'
####							self.query = query_condition.relational_clause(entity_type,
####						                                                   self.query,
####						                                                   cond['conditions'][0])
##			recurse_conditions(conditions)
##
##			# do the straight one-relational conditions
##			tm = time.time()
##			vanilla_clauses = query_condition.do_condition(self.table, conditions)
##			print 'vanilla clauses', round(time.time()-tm, 3)
##			tm = time.time()
##			self.query = self.query.filter(vanilla_clauses)
##			print 'vanilla query', round(time.time()-tm, 3)

##def cheap_sql_statement_hack(text_search):
##	if text_search:
##		# Dirt cheap hack to execute SQL queries directly from find lineEdit
##		# in Qshot gui. Always includes project, but excludes other filters
##		def cheap_sql_statement_hack(text_search):
##			import fnmatch
##			text = text_search.lower().replace('\n',' ').replace('  ',' ').strip()
##			if fnmatch.fnmatch(text, 'select * from * where *'):
##				ids = qh.execute(text_search)
##				ids = map(int, [x['id'] for x in ids])
##				if conditions:
##					conditions['conditions'].append(['id', 'is', ids])
##				else:
##					conditions = {'operator': 'and',
##						          'conditions': [['id', 'is', ids]]}
##				text_search = ''
##				# delete most args to avoid adding them to query. Silly - should just do query here
##				fancyfilters, include_ids, expressions, linked, text_search, text_search, sequences\
##					= None, None, None, None, None, None, None