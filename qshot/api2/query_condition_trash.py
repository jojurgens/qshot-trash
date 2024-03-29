from __future__ import print_function
from qshot.qsix import basestring

from ._base import Operators as op
ALL, ANY, IS, IS_NOT, CONDITIONS, FILTER_OPERATOR = (
	op.ALL, op.ANY, op.IS, op.IS_NOT, op.CONDITIONS, op.FILTER_OPERATOR
)

def like():
	if comparison == 'is_not':
		clause = NOT(attr.in_(values))
	elif comparison =='contains':
		clause = OR(*[attr.like('%'+x+'%') for x in values])
	elif comparison in kw._is_like_operators:
		# startswith, contains, endswith
		clause = OR(*[like(attr, comparison, v) for v in values])
	elif comparison in kw._not_like_operators:
		# not_startswith, not_contains, not_endswith
		clause = AND(*[like(attr, comparison, v) for v in values])
		#clause = not_clause #AND(not_clause)



def _get_and_or(condition):
	# More than one, combine into one expression with and/or
	# hmm... maybe all/any is more Pythonic; and/or is Sql'ic
	# Haven't decided yet, so allow both
	#if 'filter_operator not in condition:
	#	condition['operator'] = ALL
	#elif condition['operator'] == 'all':
	#	qshot.RAISE_HELL('filter_operator should be all, not and')
	#	condition['operator'] = ALL # warn
	#elif condition['operator'] in ('any','or'):
	#	condition['operator'] = kw.any_
	#elif condition['operator'] not in op._ope:
	#	raise ValueError("Operator must be '%s' or '%s'" % (all_,kw.any_))
	filter_operator = condition[FILTER_OPERATOR]
	if filter_operator == ALL:
		return m.and_
	elif filter_operator == ANY:
		return m.or_
	else:
		raise FilterError('Wrong filter_operator: %s' % filter_operator)

# --------------------------------------------------------------------------------------------------------------


def __OLD_SHIT():
	if 0:
		if attr.key=='step' and E.__tablename__ in ('Version','Movie'):
			value = _terrible_version_light_render_step_hack(value)

		any_or_none_predicate = _any_or_none(attr, comparison, value)
		if any_or_none_predicate is not None:
			return any_or_none_predicate

		#-----------------------------------------------------------------------
		# For a column-based attribute you can get at the column and its type
		# via attr.property.columns[0].type
		# https://groups.google.com/forum/#!topic/sqlalchemy/4SPZWup1-iY
		##if str(attr) != 'Shot.takes'\
		##   and str(attr.property.columns[0].type) == 'DATETIME':
		##	if E.__tablename__ != 'Version':
		##		return _date(attr, comparison, value)

		value = _get_rid_of_bobby(value) # hack, don't ask

		if isinstance(value, (list,tuple)) and len(value) == 1:
			value = value[0]

		if isinstance(value, (list,tuple)):
			# TODO 2015-05-04: Merge this with the things in else clause
			if len(value)==1 and isinstance(value[0], (list,tuple)):
				# Slightly misformed filters. Just fix it
				value = value[0]
			elif any([isinstance(v, (list, tuple)) for v in value]):
				raise FilterError('Filters contain list inside a list')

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
							values.append(OR(attr == '', attr == None))
						else:
							values.append(AND(attr != '', attr != None))
					else:
						values.append(v)

			if len(values)==1:
				raise DeprecationWarning('list with one member')

			else:
				if isinstance(attr.property, sqlalchemy.orm.relationships.RelationshipProperty):
					"""
					The following produces a ridiculous query. What we want to do here is something like:

					Which would produce a query like this

					   SELECT Shot.*
					   FROM Shot
					   WHERE (Shot.retired != 1 OR Shot.retired IS NULL)
					   AND (EXISTS (SELECT 1
					                   FROM x_Shot_Take, Take
									   WHERE Shot.id = x_Shot_Take.Shot_id AND Take.id = x_Shot_Take.Take_id
									      AND Take.id IN (4548, 4691, 4520)));


					Instead we get

					   SELECT count(*) AS count_1
					   FROM (SELECT Shot.id AS Shot_id, Shot.code AS Shot_code, [...] Shot.scene_id AS Shot_scene_id
					   FROM Shot
					   WHERE (Shot.retired != 1 OR Shot.retired IS NULL) AND (EXISTS (SELECT 1
					   FROM x_Shot_Take, Take
					   WHERE Shot.id = x_Shot_Take.Shot_id AND Take.id = x_Shot_Take.Take_id AND Take.id IN (4548, 4691, 4520))) ORDER BY Shot.code) AS anon_1;
					   SELECT `Shot`.*
					   FROM `Shot`
					   WHERE (`Shot`.retired != 1 OR `Shot`.retired IS NULL)
						   AND (EXISTS (SELECT 1
						   FROM `x_Shot_Take`, `Take`
						   WHERE `Shot`.id = `x_Shot_Take`.`Shot_id`
							   AND `Take`.id = `x_Shot_Take`.`Take_id`
						   AND `Take`.id IN (4548, 4691, 4520)))
							   ORDER BY `Shot`.code

					Should definitively try to figure this out
					"""
					prop = attr.property
					other_side = prop.local_remote_pairs[1][0]
					other_class = m.TABLES[other_side.table.name]
					other_attr = getattr(other_class, other_side.key)
					if comparison == 'is':
						clause = attr.any(other_attr.in_(values))
					else:
						raise NotImplementedError('only is on m2m')
				else:
					if comparison == 'is':
						clause = attr.in_(values)
					elif comparison == 'is_not':
						clause = NOT(attr.in_(values))
					elif comparison =='contains':
						clause = OR(*[attr.like('%'+x+'%') for x in values])
					elif comparison in kw._is_like_operators:
						# startswith, contains, endswith
						clause = OR(*[like(attr, comparison, v) for v in values])
					elif comparison in kw._not_like_operators:
						# not_startswith, not_contains, not_endswith
						clause = AND(*[like(attr, comparison, v) for v in values])
						#clause = not_clause #AND(not_clause)
					else:
						raise qshot.exc.FilterError('skldjsjdiksjidjsiudi9su')

		elif isinstance(value, dict):
			if comparison != 'is':
				print('comparison error on dict value')
			clause = attr==value['code'] # haha

		else:
			if isinstance(value, (dt.date, dt.datetime)):
				# oh my god what a hack - format_query may fail on datetime objects
				value = str(value)
			if comparison==kw.is_:
				clause = attr==value
			elif comparison == kw.isnot:
				clause = attr != value
			elif comparison == kw.contains and value == '*':
				# todo: Should we use * and / - or maybe * !, or *, !*, or...
				# only used by 	Box_SmVfx (I think)
				raise Exception("clause = AND(attr!='', attr!=None)")
			elif comparison in kw._like_operators:
				clause = like(attr, comparison, value)
			elif comparison == kw.smaller:
				# todo api.movie Movie.info_date < Movie.file_date
				clause = attr.__lt__(value)
			elif comparison == kw.smaller_or_equal:
				clause = attr.__le__(value)
			elif comparison == kw.larger:
				clause = attr.__gt__(value)
			elif comparison == kw.larger_or_equal:
				clause = attr.__ge__(value)
			elif comparison == kw.on:
				if str(attr.property.columns[0].type) not in ('DATE','DATETIME'):
					raise qshot.exc.FilterError("'on' comparisions can only be used on date and datetime columns")
				else:
					clause = _on_date(attr, value)
			else:
				raise FilterError("Unsupported comparison operator: '%s'"%comparison)

		return clause

def __single_value_clause(comparison, attr, value):
	schema = SCHEMA[attr.parent.mapped_table.name][attr.key]
	nullable = schema['nullable']
	#return schema['default'] is None and schema['nullable']
	#return schema['default'] is None

##	#nully = _has_null(attr)
	none_values = ('', None, '$NULL')
	value_none = value in ('', None, '$NULL')
	#NO_VALUE = [None, None]

	FILTER_EMPTY = False
	if schema['nullable']:
		if isinstance(value, (tuple, list)):
			if any([x in value for x in ('', None, '$NULL')]):
				FILTER_EMPTY = True
				for nada in ('', None, '$NULL'):
					if nada in value:
						value.pop(value.index('$NULL'))
		elif value in ('', None, '$NULL'):
			FILTER_EMPTY = True
##			#if schema['type'] not in ('Unicode', 'String', 'VARCHAR', 'Text'):
##			#else:
##			#	value = None
##
##		#if '$NULL' in value:
##		#	value.pop(value.index('$NULL'))
##		#if None not in value:
##		#	value.append('')
##		#if '' not in value and schema['type'] not in ('Unicode', 'String', 'VARCHAR', 'Text'):
##		#	value.append('')
####		value = list(value)
####		for x in ('', None):
####			if x not in value:
####				value.append(x)
####		if '$NULL' in value:
####			value.pop(value.index('$NULL'))
####		if schema['type'] not in ('Unicode', 'String', 'VARCHAR', 'Text'):
####			value.pop(value.index(''))
####	elif value in ('', None, '$NULL'):
####		if schema['type'] in ('Unicode', 'String', 'VARCHAR', 'Text'):
####			value = ['', None]
####		else:
####			value = None
##
##	#z
##	#is_text = schema['type'] in ('Unicode', 'String', 'VARCHAR', 'Text')
##	#if value in ('', None, '$NULL'):

	if isinstance(value, (dt.date, dt.datetime)):
		# oh my god what a hack - format_query may fail on datetime objects
		value = str(value)

	if comparison in (IS, IS_NOT):
##		#if value_none and nullable:
##		#	clause = attr.in_(['', None]) #if is_text ?
##		#elif isinstance(value, (tuple, list)) and any([x in value for x in ('', None, '$NULL')])
##		#else:
##		equality_single = attr.__eq__ if comparison==IS else attr.__ne__
##		equality_multi  = attr.in_ if comparison==IS else attr.notin_
##		#func = attr.__
		if FILTER_EMPTY:
			if (value in ('', None, '$NULL')
			    or isinstance(value, (list, tuple)) and len(value)==0):
				if schema['type'] in ('Unicode', 'String', 'VARCHAR', 'Text'):
					if comparison==IS:
						# attr IS NULL or attr=''
						clause = m.or_(attr==None, attr=='')
					else:
						# attr IS NOT NULL and x != ''
						clause = m.and_([attr!=None, attr!=''])
				else:
					if comparison==IS:
						# attr IS NULL
						clause = attr==None
					else:
						# attr IS NOT NULL
						clause = attr!=None
##			else:
##				if schema['type'] in ('Unicode', 'String', 'VARCHAR', 'Text'):
##					clause = m._or([value==None,
##					                attr.in_([''] + value)])
##				else:
##					clause = attr == None
##		else:
##			clause = attr

##			else:
##
##
##			clause = m._or([value==None,
##			                value.in_(['']+value)])
##		else:
##			clause = attr==value

	elif comparison == IS_NOT:
		#if value_none:
		#	clause = attr.not_in('', None)
		#else:
		clause = attr != value

	elif comparison == op.CONTAINS and value == '*':
		# todo: Should we use * and / - or maybe * !, or *, !*, or...
		# only used by 	Box_SmVfx (I think)
		raise Exception("clause = AND(attr!='', attr!=None)")

	elif comparison in op._like_operators:
		clause = like(attr, comparison, value)

	elif comparison == op.SMALLER:
		# todo api.movie Movie.info_date < Movie.file_date
		clause = attr.__lt__(value)

	elif comparison == op.SMALLER_OR_EQUAL:
		clause = attr.__le__(value)

	elif comparison == op.LARGER:
		clause = attr.__gt__(value)

	elif comparison == op.LARGER_OR_EQUAL:
		clause = attr.__ge__(value)

	elif comparison == kw.on:
		if str(attr.property.columns[0].type) not in ('DATE','DATETIME'):
			raise qshot.exc.FilterError("'on' comparisions can only be used on date and datetime columns")
		else:
			clause = _on_date(attr, value)
	else:
		raise FilterError("Unsupported comparison operator: '%s'"%comparison)

	return clause # sqlalchemy.sql.elements.BinaryExpression


# --------------------------------------------------------------------------------------------------------------


def __any_or_none(field, comparison, value):
	errormessage = ("Invalid operator '%s' for filtering by NULL/empty strings. "
	                "Only 'is' and 'is_not' are supported.") % comparison
	if value in (None,'','- None', 'None', 'NONE', 'NULL', '- All', '- Any', c.FILTER_ANY, c.FILTER_NONE):
		#raise qshot.exc.FilterError("Use '$NULL' when filtering by NULL or empty strings")
		value = c.FILTER_NONE
	if isinstance(value, tuple):
		#raise TypeError('tuple') # why the fuck. We do allow lists
		value = list(value)

	if isinstance(value, list) and len(value)==1:
		value = value[0]

	if isinstance(value, list):
		for i,x in enumerate(value):
			if x in (None, '', '- None', 'None', 'NONE', 'NULL', '- All', '- Any', c.FILTER_ANY, c.FILTER_NONE):
				value[i] = '$NULL'
		#if any([x in (None,'','- None','- All') for x in value]):
		#	raise qshot.exc.FilterError("Use '$NULL' when filtering by NULL or empty strings")

		if '$NULL' in value:
			value = value[:]
			del(value[value.index('$NULL')])
			value.append('')
			if comparison=='is':
				return OR(field.in_(value), field == None)
			elif comparison=='is_not':
				return AND(field.notin_(value), field != None)
			else:
				raise qshot.exc.FilterError(errormessage)
		return

	elif value == '$NULL':
		if comparison=='is':
			return OR(field==None, field=='')
		elif comparison=='is_not':
			return AND(field != None, field != '')
		else:
			raise FilterError(errormessage)

##	if value in ('- Any', ['- Any']):, c.FILTER_ANY
##		if comparison in ('is','contains'):
##			return AND(field != '',  field != None) #1
##		elif comparison in ('is_not', 'not_contains'):
##			return OR(field == '',  field == None) #2
##		else:
##			raise FilterError(errormessage)

##	elif value in ('- None', ['- None']):
##		if comparison in ('is','contains'):
##			return OR(field == '',  field == None) #2
##		elif comparison in ('is_not', 'not_contains'):
##			return AND(field != '',  field != None) #1
##		else:
##			raise FilterError(errormessage)
##
##	elif value in ('- All', ['- All']):
##		raise FilterError("Use 'Any', not 'All'")
	return


# --------------------------------------------------------------------------------------------------------------



def __cleanup_condition(cond, prettyprint=True):
	def clean(c):
		if isinstance(c, dict):
			c.pop('_hello',None)
			if c.get(FILTER_OPERATOR)=='all':
				c.pop(FILTER_OPERATOR)
			if not c.get(op.CUSTOM_SEARCH):
				clean(c['conditions'])
		elif isinstance(c, list) and c and isinstance(c[0], dict):
			for cc in c:
				clean(cc)
	import copy, pprint
	cond = copy.deepcopy(cond)
	clean(cond)
	if prettyprint:
		print(pprint.pformat(cond))
	return cond


# --------------------------------------------------------------------------------------------------------------


if 0:

	if isinstance(value, (list,tuple)):
		if any([isinstance(v, (list, tuple)) for v in value]):
			raise FilterError('filters contain list inside a list')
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
							value.append(AND(field == '', field == None))
						else:
							value.append(AND(field != '', field != None))
					else:
						values.append(v)

		if len(values)==1:
			if comparison =='is':
				clause = field==values[0]
			elif comparison =='is_not':
				clause = NOT(field==values[0])
			else:
				raise FilterError("Unsupported comparison operator: '%s'"%comparison)

		else:
			if comparison == 'is':
				clause = field.in_(values)
			elif comparison == 'is_not':
				clause = NOT(field.in_(values))

	#sqh.print_query(shot_query)




# --------------------------------------------------------------------------------------------------------------


##def i_suck_so_bad_at_sql(filters):
##	asset_ids = [x['id'] for x in filters[0][2] if isinstance(x, dict)]
##	results = []
##	from qshot.ap i.db import execute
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
if 0:
	condition = ComboFilterBox__getCondition(self, caller,
                                             ignore=['textSearch','tagstr'],
                                             returnEmpty = True)
	guiValues = self.getGuiValues()
	textSearch = guiValues['textSearch']
	tagstr = guiValues['tagstr']
	entries = []
	import qshot.apps.sm.gui.shotform_config as dconfig

	if textSearch['value']:
		name = qth.getValue(self.textSearchColumns)
		code = [c for n,c in dconfig.TEXTSEARCH_COLUMNS if n==name][0]
		if textSearch['value']=='/':
			entries.append([code, 'is', '$NULL']) # i3ww-a21
		elif textSearch['value']=='*':
			entries.append([code, 'is_not', '$NULL']) # i3ww-a21
		elif textSearch['value']:
			entries.append([code, 'contains', textSearch['value']])

	if qth.getComboValue(self.f_tagstr):
		entries.append(['tagstr', 'contains',
	                    qth.getComboValue(self.f_tagstr)])

	condition['_hello'] = self.objectName()+'/e271'
	condition['conditions'].extend(entries)

	if condition['conditions']:
		return condition
	else:
		return {}


c.FILTER_ANY
##	if value in ('- Any', ['- Any']):, c.FILTER_ANY
##		if comparison in ('is','contains'):
##			return AND(field != '',  field != None) #1
##		elif comparison in ('is_not', 'not_contains'):
##			return OR(field == '',  field == None) #2
##		else:
##			raise FilterError(errormessage)

##	elif value in ('- None', ['- None']):
##		if comparison in ('is','contains'):
##			return OR(field == '',  field == None) #2
##		elif comparison in ('is_not', 'not_contains'):
##			return AND(field != '',  field != None) #1
##		else:
##			raise FilterError(errormessage)
##
##	elif value in ('- All', ['- All']):
##		raise FilterError("Use 'Any', not 'All'")



def _terrible_version_light_render_step_hack(value):
	# More filthy hacking. This most certainly doesnt belong here
	if isinstance(value, (list,tuple)):
		value = [x.lower() for x in value]
		if 'light' in value and 'render' not in value:
			value.append('render')
		if 'render' in value and 'light' not in value:
			value.append('light')
	elif isinstance(value, basestring):
		if value in ('light','render'):
			value = ('light','render')
	return value