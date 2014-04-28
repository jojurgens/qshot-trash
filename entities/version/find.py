import qshot.sql.model as m
import qshot.sql.helpers as sqh

from qshot.loggers import register_logger
_debug = register_logger('qshot.entities.version.find').debug

def find_versions(shots=None, shot_ids=None, step='', status='', return_query=False, key=''):
	_debug(str(locals()))
	query = m.Version.query()

	# too much magic for now, but later - allow passing single shot or shot ids
	# OR different entity types as first argument
	# query = query.join(m.Version.shots).filter(m.Shot.id.in_(shot_ids))

	if shots:
		if isinstance(shots, (list, tuple)):
			if not all([isinstance(s, m.Shot) for s in shots]):
				raise TypeError("'shots' argument bust be m.Shot instance or list of m.Shot instances")
		elif not isinstance(shots, m.Shot):
			raise TypeError("'shots' argument bust be m.Shot instance or list of m.Shot instances")
		else:
			shots = [shots]

		if len(shots)>1:
			query = query.join(m.Version.shots).filter(m.Shot.id.in_([int(s.id) for s in shots]))
		else:
			if isinstance(shots, (list,tuple)):
				query = query.filter(m.Version.shots.contains(shots[0]))


	if step:
		query = query.filter(m.Version.step == step)

	if status:
		query = query.filter(m.Version.status == status)

	print '-'*80
	sqh.print_query(query)
	print '-'*80

	if return_query and key:
		raise ValueError('key only with all')

	elif return_query:
		return query

	elif key:
		return dict((getattr(x,key), x) for x in query.all())

	return query.all()