# -*- coding: utf-8-*-
__all__ = [ 'AND' , 'BooleanClauseList' , 'FilterError' , 'NOT' , 'OR' , 'any_or_none' ,
		 'date' , 'do_condition' , 'execute' , 'm2m_query_hack' , 'relational_clause' ,
		 'shotdata_get_filters' , 'tag_hack' ]
import datetime as dt
from sqlalchemy.sql.expression import BooleanClauseList
from qshot.sql.model import NOT, OR, AND, OR
import qshot.sql.model as m
from qshot.sql.helpers import print_query as _print_query
from qshot import FilterError

def do_custom_search(E, condition):
	import qshot.programs.qube.resolve as qubresolve
	reload(qubresolve)
	shotnames = qubresolve.get_jobs(**condition['filters'])
	if shotnames:
		clause = E.code.in_(shotnames)
		return clause
	else:
		# Found no matching shotnames - make a clause that will in fact return
		# nothing - otherwise we'll end up fetching all shots in project
		return E.code == 'DONT RETURN SHIT'

def do_condition(E, condition):
	"""
	``condition`` can either be a complete ENTRY: ::

	    {'operator': 'and',
		'conditions': [['status', 'is', ['rdy']],
	                   ['usernames', 'is', [u'Jo']]]}

	Or just a single condition EXPRESSION: ::

	   ['usernames', 'is', [u'Jo']

	The latter only occurs when this function is called recursively by itself.

	"""
	if isinstance(condition, dict):
		"""If dict, a complete ENTRY"""
		more_conditions = []
		if condition['conditions'] is None:
			return None
		for cond in condition['conditions']:
			# recurse each entry
			if isinstance(cond, dict) and cond.get('custom_search'):
				custom_search = do_custom_search(E, cond)
				more_conditions.append(custom_search)
			else:
				if (isinstance(cond, dict)\
				   and cond['conditions'] == 'RELATIONAL CONDITION HACK')\
				   or (isinstance(cond, list)\
					   and cond[0] == 'SOLAN_QUCKLINK_HACK'):
					# 9786976 -relational condition removed
					continue
				more_conditions.append(do_condition(E, cond))

		if more_conditions is None or more_conditions == []:
			return None

		if len(more_conditions)==1:
			thing = more_conditions[0]
		else:
			# More than one, combine into one expression with and/or
			if condition['operator'] == 'all':
				condition['operator'] = 'and' # breakpoint 2015-09-12 -- yes it is in use by Task/shoot box; Take.sidebar; Version.da date filters
			if condition['operator'] == 'any':
				condition['operator'] = 'or' # breakpoint 2015-09-12
			if condition['operator'] not in ('and','or'):
				print ValueError("Operator must be 'and' or 'or'")
			and_or = (OR, AND)[condition['operator'] in ('and','all')]
			thing  = and_or(*more_conditions)
		return thing
	else:
		"""Single condition EXPRESSION - for example ['usernames', 'is', [u'Jo']"""
		clause = None

		# eg field='usernames', comparison='is', value=['Jo']
		field, comparison, value = condition

##		# Values are expected to be passed as lists - if not, just fix quietly.
##		if not isinstance(value, list):
##			value = list(value)
		if field == 'tagstr':
			return tag_hack(getattr(E, field), comparison, value)

		# VERSION LIGHT/RENDER HACK 2016-05-12
		if field=='step' and E.__tablename__ in ('Version','Movie'):
			if isinstance(value, (list,tuple)):
				value = [x.lower() for x in value]
				if 'light' in value and 'render' not in value:
					value.append('render')
				if 'render' in value and 'light' not in value:
					value.append('light')
			elif isinstance(value, basestring):
				if value in ('light','render'):
					value = ('light','render')

		field = getattr(E, field)

		any_or_none_predicate = any_or_none(field, comparison, value)
		if any_or_none_predicate is not None:
			return any_or_none_predicate

		#-----------------------------------------------------------------------
		# https://groups.google.com/forum/#!topic/sqlalchemy/4SPZWup1-iY
		# april 2014 Assetfile, move to api
		# may 2014, moved to api
		if str(field.property.columns[0].type) == 'DATETIME':
			# Old hack used on SOME queries, but NOT on Version
			if E.__tablename__ != 'Version':
				return date(field, comparison, value)
##			date = date_predicate(field, comparison, value)
##			def date_predicate(field, comparison, value)
##			# temp Assetfile: only search by full date
##			date = str(value) # for printing
##			a = ' 00:00:00'
##			b = ' 23:59:99'
##			if comparison in ('>=', 'larger_or_equal'):
##				clause =  field >= (date+a)
##				return clause
##			elif comparison == 'is':
##				return field == date # breakpoint; wasnt returning before
##			else:
##				raise NotImplementedError('fancy date find')

		if isinstance(value, (list,tuple)):
			if any([isinstance(v, (list, tuple)) for v in value]):
				raise TypeError('filters contain list inside a list')
			values = []
			for i, v in enumerate(value):
				# Slightly different in fancy_find
				# not sure which is correct - bug 938937
				if isinstance(v, m.DeclarativeBase):
					v = v.code # fuck no, man
				elif isinstance(v, dict):
					values = v['code'] # oh dear

				else:
					if v == 'none':
						if comparison == 'is':
							values.append(OR(field == '', field == None))
						else:
							values.append(AND(field != '', field != None))
					else:
						values.append(v)

			if len(values)==1:
				if isinstance(values[0], BooleanClauseList):
					clause = values[0]
				elif comparison =='is':
					clause = field==values[0]
				elif comparison =='is_not':
					clause = NOT(field==values[0])
				elif comparison =='contains':
					clause = field.like('%'+values[0]+'%')
				else:
					raise FilterError("Unsupported comparison operator: '%s'"%comparison)

			else:
				if comparison == 'is':
					clause = field.in_(values)
				elif comparison == 'is_not':
					clause = NOT(field.in_(values))
				else:
					raise FilterError("Unsupported comparison operator: '%s'"%comparison)

		elif isinstance(value, dict):
			if comparison != 'is':
				print 'comparison error on dict value'
			clause = field==value['code'] # haha

		else:
			if isinstance(value, (dt.date, dt.datetime)):
				# oh my god what a hack - format_query may fail on datetime objects
				value = str(value)

			if comparison == 'is not':
				print "WARNING: Search operator is 'is_not', not 'is not'"
				comparison = 'is_not'

			if comparison=='is':
				clause = field==value

			elif comparison=='is_null':
				clause = OR(field=='', field==None)

			elif comparison == 'is_not':
				clause = field != value

			elif comparison == 'contains' and value == '*':
					clause = AND(field!='', field!=None)

			elif comparison == 'contains':
				if '*' in value:
					value = value.replace('*','%')
				if not value.startswith('%'):
					value = '%'+value
				if not value.endswith('%'):
					value += '%'
				clause = field.like(value)

			elif comparison == 'not_contains':
				if '*' in value:
					value = value.replace('*','%')
				if not value.startswith('%'):
					value = '%'+value
				if not value.endswith('%'):
					value += '%'
				clause = ~field.like(value)

			elif comparison in ('smaller_or_equal', '<='):
				clause = field.__le__(value)
			elif comparison in ('smaller','<'):
				clause = field.__lt__(value)
			elif comparison in ('larger_or_equal', '>='):
				clause = field.__ge__(value)
			elif comparison in ('larger', '>'):
				clause = field.__gt__(value)
			else:
				raise Exception("Unsupported comparison operator: '%s'"%comparison)

		return clause


def any_or_none(field, comparison, value):
	if value in (None,''):
		if comparison=='is':
			return m.OR(field==None, field=='')
		elif comparison=='is_not':
			return m.AND(field==None, field=='')
		else:
			raise FilterError("Unsupported operator '%s' for filtering by NULL value"%comparison)

	if value in ('- Any', ['- Any']):
		if comparison in ('is','contains'):
			return m.AND(field != '',  field != None) #1
		elif comparison in ('is_not', 'not_contains'):
			return m.OR(field == '',  field == None) #2
		else:
			raise FilterError("Cannot use operator '%s' on NULL query" % comparison)

	elif value in ('- None', ['- None']):
		if comparison in ('is','contains'):
			return m.OR(field == '',  field == None) #2
		elif comparison in ('is_not', 'not_contains'):
			return m.AND(field != '',  field != None) #1
		else:
			raise FilterError("Cannot use operator '%s' on NULL query" % comparison)

	elif value in ('- All', ['- All']):
		raise FilterError("Use 'Any', not 'All'")
	return


def date(field, comparison, value):
	"""Old hack used on SOME queries, but NOT on Version."""
	# temp Assetfile: only search by full date
	date = str(value) # for printing
	a = ' 00:00:00'
	b = ' 23:59:99'
	if comparison in ('>=', 'larger_or_equal'):
		return field >= (date+a)
	elif comparison == 'is':
		return field == date # breakpoint; wasnt returning before
	else:
		raise NotImplementedError('fancy date find')


def tag_hack(field, comparison, value):
	if comparison not in ('is','is_not'):
		raise FilterError('comparision must be is/is_not')
	eq     = field.__eq__ if comparison=='is' else field.__ne__
	like   = field.like   if comparison=='is' else field.notlike
	and_or = m.OR         if comparison=='is' else m.AND

	x = '%'
	if isinstance(value, basestring):
		value = [value]
	if len(value)==1:
		v = value[0]
		return and_or(eq(v),
		              like(u'%#{0}#%'.format(v)),
		              like(u'%#{0}'.format(v)),
		              like(u'{0}#%'.format(v)))
	else:
		clauses = []
		for v in value:
			clauses.extend([eq(v),
			                like('%#{0}#%'.format(v)),
			                like('%#{0}'.format(v)),
			                like('{0}#%'.format(v))])
	return and_or(*clauses)

##        # find all pairs of users with the same name
##        user_alias = aliased(User)
##        session.query(User, user_alias).\\
##                        join((user_alias, User.id > user_alias.id)).\\
##                        filter(User.name==user_alias.name)

def relational_clause(entity_type, shot_query, condition):
	from sqlalchemy.orm import aliased
	table = m.TABLES[entity_type] # qshot.sql.model.Shot

	asset_ids = [x['id'] for x in condition[2]]
	shot_query2 = shot_query.join(m.Asset, m.Shot.assets)\
	                        .filter(m.Asset.id.in_(asset_ids))
	print 'ASSET JOIN', ('-'*70)
	_print_query(shot_query2)
	print '-'*80
	return shot_query2

	# this code is godamn hard to understand
	none_user_clauses = []
	MULTI_ALIAS = True
	if MULTI_ALIAS: # huh?
		aliases = []
	user_condition = []
	for condition_group in task_filters['conditions']:
		# {'operator': 'and', 'conditions': [['status', 'is', ['apr']], ['step', 'is', 'anim'], ['projectname', 'is', u'big_buck_bunny'], ['link_type', 'is', 'Shot']]}
		for condition in condition_group['conditions']:
			# ['status', 'is', ['apr']]
			# ['step', 'is', 'anim']
			# ['projectname', 'is', u'big_buck_bunny']
			# ['link_type', 'is', 'Shot']
			if condition[0] == 'task_assignees':
				condition[0] = 'usernames'
				condition[2] = [condition[2][0]['shortname']]

		if MULTI_ALIAS:
			aliases.append(aliased(m.Task))
			clause  = query_condition.do_condition(aliases[-1], condition_group)
		else:
			clause  = query_condition.do_condition(m.Task, condition_group)
		none_user_clauses.append(clause)

	if none_user_clauses:
		if MULTI_ALIAS:
			# none-Task table last, eg Shot
			aliases.append(table.tasks)
##		if task_filters['operator'] == 'all':
##			print "operator should be 'any', not 'all'"
##			task_filters['operator']='any'
		if task_filters['operator']=='any':
			if MULTI_ALIAS:
				#alias = aliased(m.Task)
				shot_query = shot_query.join(*aliases).filter(m.OR(*none_user_clauses))
			else:
				shot_query = shot_query.join(m.Task, table.tasks).filter(m.OR(*none_user_clauses))
		else:
			if MULTI_ALIAS:
				#alias = aliased(m.Task)
				shot_query = shot_query.join(*aliases).filter(*none_user_clauses)
			else:
				shot_query = shot_query.join(m.Task, table.tasks).filter(*none_user_clauses)

		if not goddamn_linked_task_cocksucker:
			# really have no idea if this is correct. If we group by Shot.id, we only
			# get ONE task. But Im sure the grouping was put here for some reason in
			# the first place
			# 2015-09-10 - I think this may be an issue when eager loading tasks - that's when  we only get one
			shot_query = shot_query.group_by(table.id)
##		for alias in aliases[:-1]:
##			shot_query = shot_query.group_by(alias.id)

##	solan_task_hack = None
##	for c in task_filters['conditions'][0]['conditions']:
##		if c[0] == 'SOLAN_QUCKLINK_HACK':
##			solan_task_hack = c[0][2]
##	#sqh.print_query(shot_query)
	return shot_query



##def is_suck_so_bad_at_sql(filters):
##	asset_ids = [x['id'] for x in filters[0][2] if isinstance(x, dict)]
##	results = []
##	from qshot.api.db import execute
##	for asset_id in asset_ids:
##		querystr = ('SELECT Shot.id, Shot.code FROM `Shot` '
##		            'INNER JOIN `x_Shot_Asset` AS `x_Shot_Asset_1` ON `Shot`.id = `x_Shot_Asset_1`.`Shot_id` '
##		            'INNER JOIN `Asset` ON `Asset`.id = `x_Shot_Asset_1`.`Asset_id` '
##		            'WHERE `Shot`.retired = 0 AND `Asset`.id  = %i') % asset_id
##		result = sorted([x['id'] for x in execute(querystr)])
##		results.append(result)
##
##	id_count = {}
##	for result in results:
##		for id in result:
##			id_count.setdefault(id, 0)
##			id_count[id] += 1
##	#max_count = max(id_count.values())
##	shots_ids_with_max_count = [id for id, count in id_count.items()
##	                            if count==len(filters[0][2])]
##	babab = is_suck_so_bad_at_sql2(filters, shots_ids_with_max_count)
##	return shots_ids_with_max_count

def shotdata_get_filters(self, caller):
	import qshot.qt.qthelpers as qth
	import qshot.config as CONFIG
	if 1:
		entries = []
		asset_entries, other_filters = self._getClearableComboFilters()
		if asset_entries \
		   and caller not in ('has_filters','save_settings>setToolTip'):
			# should have and/or toggle here
			entries = m2m_query_hack(asset_entries, self._project_id)
		if other_filters:
			entries.extend(other_filters)

		searchText = self.textSearch.text()
		if searchText:
			name = qth.getValue(self.textSearchCombo)
			code = [c for n,c in self.dconfig.TEXTSEARCH_COLUMNS if n==name][0]

			if searchText=='/':
				entries.append([code, 'is_null', None])
			else:
				entries.append([code, 'contains', searchText])

		if CONFIG.CHECKABLE_TAGCOMBO:
			TAGS_2016 = self._getTAGS_clearableComboFilters(self.TAGS_2016)
			if TAGS_2016:
				entries.append(TAGS_2016)
			if hasattr(self, 'TAGS_2016_vfx'):
				TAGS_2016_vfx = self._getTAGS_clearableComboFilters(self.TAGS_2016_vfx)
				if TAGS_2016_vfx:
					entries.append(TAGS_2016_vfx)
		elif qth.getComboValue(self.f_tagstr):
				entries.append(['tagstr', 'contains', qth.getComboValue(self.f_tagstr)])

		if entries:
			filters = {
				'operator': 'all',
				'hello': 'Box_SmShotData.filters',
				'conditions': entries
			}
		else:
			filters = {}

		if filters and caller not in ('has_filters','save_settings>setToolTip'):
			print 'Box_SmShotData.filters:'
			import pprint
			pprint.pprint(filters)
		return filters


from qshot.api.db import execute
def m2m_query_hack(filters, project_id, previous_result=None):
	#asset_ids = [x['id'] for x in filters[0][2] if isinstance(x, dict)]
	shots_include = []
	shots_exclude = []
	exlude_ids_bye_bye = []
	filter_count = 0

	for flter in filters:
		for entry in flter[2]:
			operator = ['!=','='][flter[1]=='contains']
			if project_id==1001:
				# stupid elias shithack need dbconfig for seq/shot asset linking
				seq_query = ('SELECT Sequence.id, Sequence.code FROM Sequence \n'
				             '   INNER JOIN x_Sequence_Asset AS x_Sequence_Asset_1 ON Sequence.id = x_Sequence_Asset_1.Sequence_id \n'
				             '   INNER JOIN Asset ON Asset.id = x_Sequence_Asset_1.Asset_id \n'
				             'WHERE Sequence.retired = 0 \n'
				             '   AND Sequence.project_id={project_id}  \n'
				             '   AND `Asset`.id = {asset_id}  \n'
				             'GROUP BY Sequence.id ORDER BY Sequence.code')\
				     .format(project_id = project_id,
				             asset_id = entry['id'])
				seqs = execute(seq_query)
				seqs = [x['id'] for x in seqs]
				shot_query = 'SELECT id FROM Shot WHERE sequence_id IN (%s)' % ','.join(map(str, seqs))
			else:
				shot_query = ('SELECT Shot.id, Shot.code FROM Shot \n'
					        '   INNER JOIN x_Shot_Asset AS x_Shot_Asset_1 ON Shot.id = x_Shot_Asset_1.Shot_id \n'
					        '   INNER JOIN Asset ON Asset.id = x_Shot_Asset_1.Asset_id \n'
					        'WHERE Shot.retired = 0 \n'
					        '   AND Shot.project_id={project_id}  \n'
					        '   AND `Asset`.id = {asset_id}  \n'
					        'GROUP BY Shot.id ORDER BY Shot.code')\
				    .format(project_id = project_id,
				            asset_id = entry['id'])

			result = execute(shot_query)

##			print 'ASS QUERY', round(time.time()-tm, 3)

			if flter[1]=='contains':
				shots_include.extend(result)
				filter_count += 1
			else:
				shots_exclude.extend(result)

	esxclude_ids = set([x['id'] for x in shots_exclude])
	if not shots_include:
		if esxclude_ids:
			return  [['id','is_not', list(esxclude_ids)]]
		return None

	id_count = {}
	for shot in shots_include:
		id = shot['id']
		if id not in esxclude_ids:
			id_count.setdefault(id, 0)
			id_count[id] += 1

	shots_ids_with_max_count = [id for id, count in id_count.items()
	                            if count==filter_count]
	shots_ids_with_max_count = [x for x in shots_ids_with_max_count
	                            if x not in esxclude_ids]
	return  [['id','is',shots_ids_with_max_count]]

"""
If we have shots a b c
And assets x y
In a many to many relationship
And they're linked like this:

Shot(a).assets = [x   ]
Shot(b).assets = [x, y]
Shot(c).assets = [y   ]

Then how to do a join query that gives us ONLY the shot that contains BOTH x and y
(shot 2), and NOT those containing only one (shot 1 and 3). INNER JOIN gives us all shots
with match on either asset, so thats no good
"""