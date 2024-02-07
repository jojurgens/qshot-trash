from fnmatch import fnmatch
from sqlalchemy import or_
from qshot.qsix import range2
import qshot.sql.model as m
import qshot.sql.helpers as sqh
from qshot.qsix import map2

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



# wrong: 0010 B025R4OS 2* - % on both sides


def text_search(self, entity_type, text, hacky_args=None):
	text = text.strip()
	#f '\n' in text:
	if _searchstring_is_digits(text):
		if entity_type in ('TaskGroup', 'TaskWork'):
			return _textsearch_tg_tw(entity_type, text, self.query)
		# this could be note/comment text, but nevermind
		chunks = [x.strip() for x in text.split('\n')]
		if all([x.isdigit() for x in ''.join(chunks)]):
			self.query = self.query.filter(self.table.id.in_(map2(int, chunks)))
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
	"""
	if 'qshot://' in text:
		projectname, entity_type, values = \
		    text.strip().replace('qshot://','').split('/')
		key, values = values.split('=')
		values = values.split(',')
		if key == 'id':
			self.query = self.query.filter(self.table.id.in_(map(int,values)))
		else:
			self.query = self.query.filter(
			    self.table.code.in_(values))
		return self.query
	"""
	if any([text.startswith(x+':') for x in (
		'id','cut_duration','cut_in','cut_out',
		'edit_in','edit_out','source_in','source_out')]):
		# just some hacky searching of specific columns
		key = text.split(':')[0]
		value = int(text.split(':')[1].strip())
		self.query = self.query.filter(getattr(self.table,key)==value)
		return self.query

	q = self.query

	if entity_type == 'Shot':
		from . import shot as api_shot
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
				q = q.filter(m.Shot.id.in_(map2(int,tokens)))
			else:
				q = q.filter(or_(m.Shot.code.in_(tokens),
				                 or_(m.Shot.title.like('%'+text+'%'),
				                     m.Shot.description.like('%'+text+'%'))))
		return q


	if entity_type in ('Task','Take','Version'):
		# Attempt to use ``shot_searchstring`` with these enttypes
		# If searh string contains compatible values, we'll use that for searching
		from . import shot as api_shot
		wildcard_text = api_shot.shot_searchstring(text)
		if wildcard_text:
			wildcard_text = wildcard_text.replace('*','%')
			if not wildcard_text.endswith('%'):
				wildcard_text += '%'
			if entity_type=='Version':
				q = q.filter(m.or_(
					m.Version.code.like(wildcard_text),
					m.Version.path_base.like('%'+text+'%')))
			else:
				q = q.filter(m.TABLES[entity_type].code.like(wildcard_text+'%'))
			return q

	q = self.query
	if entity_type != 'Shot':
		text = text.replace(',,',',')
		if ',' in text:
			codes = [x.strip() for x in text.split(',')]
			#if entity_type=='Computer':
			#	q = q.filter(or_(self.table.code.in_(codes), self.table.username.in_(codes)))
			#else:
			q = q.filter(or_(self.table.code.in_(codes)))
			return q
		elif '\n' in text:
			codes = [x.strip() for x in text.split('\n')]
			q = q.filter(or_(self.table.code.in_(codes)))
			return q

	# todo: Handle space as comma when searching for multiple_ But can interfere with expand shiotname
	text = text.replace('*', '%')

	if entity_type=='Asset':
		if all([x.isdigit() for x in text]):
			q = q.filter(m.Asset.id==int(text))
		else:
			#if len(text) < 3:
			#	text_wc = text+'%'
			#else:
			text_wc = '%'+text+'%'

			clauses = [m.Asset.code.like(text_wc),]
			#           m.Asset.description.like(text_wc)]

			if ' ' in text:
				clauses.append(m.Asset.code.in_(text.replace('  ',' ').split(' ')))
			q = q.filter(or_(*clauses))

	elif entity_type=='Task':
		text = text.replace('*','%')
		#text = expand_shotname(text)
		text = '%{0}%'.format(text)
		text = text.replace('%%','%')
		q = q.filter(m.Task.code.like(text))

	elif entity_type=='Computer':
		text = text.replace('*', '%')
		#text = expand_shotname(text)
		text = u'%{0}%'.format(text)
		text = text.replace(u'%%','%')
		q = q.filter(
			m.or_(
				m.Computer.code.like(text),
				m.Computer.username.like(text),
				m.Computer.last_login.like(text),
				m.Computer.processor_type.like(text),
			)
		)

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

		q = q.filter(or_(m.Version.code.like(text),
		                 m.Version.name.like(text),
		                 m.Version._errors.like(text),
		                 m.Version.comment.like(text),
		                 m.Version.path_root.like(text)))


	else:
		text = text.replace('*','%').replace('%%','%').replace('\\','/')
		#text = expand_shotname(text)
		text = '%{0}%'.format(text)
		text = text.replace('%%','%')

		q = q.filter(m.TABLES[entity_type].code.like(text))

	sqh.print_query(q)
	return q


def _searchstring_is_digits(text):
	text = text.strip().replace('\n', '').replace('\t', '')
	if text[0] + text[-1] in ('[]', '()'):
		text = text[1:-1]
	numbers = []
	allowed = list('01234567890, ')
	if all([x in allowed for x in list(text)]):
		if ', ' in text:
			numbers = [x.strip() for x in text.split(',') if x]
		else:
			numbers = [x for x in text.split(' ') if x]
	elif all([x.isdigit() for x in text]):
		numbers = [text]
	return map2(int, numbers)



def _textsearch_tg_tw(entity_type, text, q):
	# Newer and improveder text search, only on tw/tg in this version
	numbers = _searchstring_is_digits(text)

	if numbers:
		if entity_type=='TaskWork':
			q = q.join(
				m.TaskWork.taskgroup
			).filter(
				m.or_(
					m.TaskWork.id.in_(numbers),
					m.TaskWork.taskgroup_id.in_(numbers),
					m.TaskGroup._nfi_number.in_(numbers)
				)
			)
		else:
			q = q.filter(
				m.or_(
					m.TaskGroup.id.in_(numbers),
					m.TaskGroup._nfi_number.in_(numbers)
				)
			)
	else:
		exact = fnmatch(text, "'*'") or fnmatch(text, '"*"')
		text = text[1:-1] if exact else text
		if entity_type=='TaskWork':
			if exact:
				q = q.filter(m.TaskWork.name.is_(text))
			else:
				q = q.filter(m.TaskWork.name.like('%' + text + '%'))
		else:
			# Gonna optimize this:
			if exact:
				q = q.filter(
					m.or_(
						#m.TaskGroup.code.__eq__(         text),
						m.TaskGroup.label.__eq__(        text),
						#m.TaskGroup._nfi_category.__eq__(text),
						m.TaskGroup._nfi_name.__eq__(    text)
					)
				)
			else:
				q = q.filter(
					m.or_(
						m.TaskGroup.code.like(         '%' + text + '%'),
						m.TaskGroup.label.like(        '%' + text + '%'),
						#m.TaskGroup._nfi_category.like('%' + text + '%'),
						m.TaskGroup._nfi_name.like(    '%' + text + '%')
					)
				)
	return q