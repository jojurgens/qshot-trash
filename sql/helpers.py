import time
def execute(query_str, as_dict=True, close=True):
	tm = time.time()
	from qshot.sql.session import SILLY_SESSION
	result = SILLY_SESSION.execute(query_str)
	if close:
		SILLY_SESSION.close()

	if as_dict:
		data = []
		for row in result.fetchall():
			data.append(dict(zip(row.keys(), row.values())))
		#print 'EXECUTE', time.time()-tm

		return data
	#print 'EXECUTE', time.time()-tm
	return result


# Many to Many: Project/Tag
def setup_many_to_many(First, Second, first_attr='', second_attr='', secondary_table='', lazy='subquery'):
	from sqlalchemy import Table, Column, Integer, ForeignKey
	from sqlalchemy.orm import relationship, backref
	from qshot.sql.base import DeclarativeBase
	import qshot.sql.events as events

	first_name  = First.__tablename__
	second_name = Second.__tablename__

	first_plural  = '%ss' % first_name.lower()
	second_plural = '%ss' % second_name.lower()
	first_attr  = first_attr  or first_plural
	second_attr = second_attr or second_plural

	if second_plural=='medias':
		second_plural = 'media'

	secondary_table = secondary_table or 'x_%s_%s' % (first_name, second_name)

	setattr(First, second_attr,
	        relationship(second_name,
	                     back_populates = first_attr,
	                     secondary = secondary_table,
	                     post_update = True,
	                     lazy = lazy))

	setattr(Second, first_attr,
	        relationship(first_name,
	                     back_populates = second_attr,
	                     extension = events.AttributeExtension_ManyToMany(),
	                     secondary = secondary_table,
	                     lazy = lazy))

	return Table(secondary_table, DeclarativeBase.metadata,
	             Column(first_name+"_id", Integer, ForeignKey(first_name+".id")),
	             Column(second_name+"_id", Integer, ForeignKey(second_name+".id"))
	)



def setup_one_to_many(Sequence, Shot):
	from sqlalchemy import Column, Integer, ForeignKey
	from sqlalchemy.orm import relationship, backref
	import qshot.sql.events as _events

	one_name  = Sequence.__tablename__
	many_name = Shot.__tablename__
	one_lower  = one_name.lower()
	many_lower = many_name.lower()
	one_plural  = '%ss' % one_lower
	many_plural = '%ss' % many_name.lower()

	setattr(Shot, one_lower+'_id',
	        Column(one_lower+'_id', Integer,
	               ForeignKey(one_name+'.id', use_alter=True,
	                          name='%s_%s_ik'%(many_name, one_name))))
	setattr(Shot, one_lower,
	        relationship(one_name,
	            primaryjoin='{many_name}.{one_lower}_id=={one_name}.id'.format(**locals()),
	            extension = _events.ChildrenAttributeExtension(),
	            post_update=True, uselist=False , backref = many_plural))
	Sequence


def Shot_Sequence(Shot, Sequence):
	Shot.sequence_id = Column('sequence_id', Integer,
		                      ForeignKey('Sequence.id', use_alter=True,
		                                 name='shot_sequence_idik'))

	Shot.sequence = relationship('Sequence', primaryjoin='Shot.sequence_id==Sequence.id',
		                         extension = _events.ChildrenAttributeExtension(),
		                         post_update=True, uselist=False , backref = 'shots')


import logging, logging.handlers
rootLogger = logging.getLogger('')

def format_query(statement, bind=None):
	"""
	http://stackoverflow.com/questions/5631078/sqlalchemy-print-the-actual-query

	print a query, with values filled in
	for debugging purposes *only*
	for security, you should always separate queries from their values
	please also note that this function is quite slow
	"""

	class SwallowStdOut(object):
		def write(self, string):
			pass
		def close(self):
			pass
		def flush(self):
			pass

	#stderr = sys.stderr
	#sys.stderr = SwallowStdOut

	#rootLogger.setLevel(logging.INFO)

	import warnings
	from sqlalchemy import exc as sa_exc
	from sqlalchemy.orm import Query

	with warnings.catch_warnings():
		a = 1
		if a:
			warnings.simplefilter("ignore", category=sa_exc.SAWarning)
		if isinstance(statement, Query):
			if bind is None:
				bind = statement.session.get_bind(
					statement._mapper_zero_or_none()
				)
			statement = statement.statement
		elif bind is None:
			bind = statement.bind

		dialect = bind.dialect
		compiler = statement._compiler(dialect)
		class LiteralCompiler(compiler.__class__):
			def visit_bindparam(
				self, bindparam, within_columns_clause=False,
				literal_binds=False, **kwargs
				):
				return super(LiteralCompiler, self).render_literal_bindparam(
					bindparam, within_columns_clause=within_columns_clause,
					literal_binds=literal_binds, **kwargs
				)

		compiler = LiteralCompiler(dialect, statement)
		text = compiler.process(statement)

##	if 'jj' in __file__:
##		rootLogger.setLevel(logging.DEBUG)
##		socketHandler = logging.handlers.SocketHandler('localhost', 9020)
##		rootLogger.addHandler(socketHandler)
##	elif 'maya' in sys.executable:
##		rootLogger.setLevel(logging.ERROR)
##	else:
##		rootLogger.setLevel(logging.INFO)
	text = text.replace(' AND ', '\n\tAND ').replace(' OR ', '\n\tOR ')
	text = text.replace(' INNER JOIN ', '\n\tINNER JOIN ').replace(' ORDER BY ', '\n\tORDER BY ')

	text = text.replace('retired != 1\n\tOR', 'retired != 1 OR')
	text = text.replace("status != 'omt'\n\tOR", "status != 'omt' OR")

	lines = text.split('\n')

	bracket = False
	#print '\n'.join(lines)

	for i, l in enumerate(lines):

		if '(' in l and ')' in l:
			continue

		if '(' in l:
			bracket = True
			continue

		if ')' in l:
			lines[i] = '\t'+l
			bracket = False

		if bracket:
			lines[i] = '\t'+l

	return '\n'.join(lines)


def print_query(statement, bind=None):
	print format_query(statement, bind=bind)
