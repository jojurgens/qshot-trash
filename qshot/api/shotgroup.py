"""Exlusive collections of entities. Each entity can belong to ONE collection"""
import qshot
import qshot.sql.model as m
import qshot.sql.helpers as sqh
import qshot.api._base as api
from qshot.sql.helpers import print_query
import qconfig.naming as qnaming

def create(first, *others):
	'''Add all ``others`` shot to the same collections as ``first``.
	Create a new collection if it doesn't have one.'''
	all_shots = [first] + list(others)
	all_shots = api.resolve('Shot', all_shots)
	first, others = all_shots[0], all_shots[1:]

	#collection = first.shot_group
	if first.shotgroup_id:
		collection = first.shot_group
	else:
		collection = m.Shotgroup(code='%s/%s' % (first.projectname, first.code),
		                               project = first.project,
		                               shots=[first])
		collection.add_to_session()
	collection.shots.extend(others)
	update_name(collection, False)
	collection.commit()
	return collection


def get_name(id):
	"""Returns the nam eof a single shotgroup"""
	querystr =  ("SELECT id, code, name FROM Shotgroup "
	             "WHERE retired=0 and id=%i") % id
	collection = sqh.execute(querystr, scoped_session=True)
	if collection:
		return collection[0]['name']
	else:
		raise qshot.FindOneError(querystr)

def find_one(shot, project=None, join_shots=True, join_versions=False, precommit=True):
	from sqlalchemy.orm import joinedload
	shot = api.resolve('Shot', shot, project=project)
	#if not shot['shotgroup_id']:
	#	return None
	# multiple - implement later
	#query = m.Shotgroup.query().join(m.Shotgroup.shots)\
	#	    .filter(m.Shot.id.in_(shot_ids))

	if project:
		query = m.Shotgroup.query(precommit=precommit).filter(
		    m.Shotgroup.project_id==project['id'])
	else:
		query = m.Shotgroup.query(precommit=precommit).filter(
		    m.Shotgroup.id==shot['shotgroup_id'])

	if join_versions:
		query = query.options(joinedload('shots').joinedload('versions'))
	elif join_shots:
		query = query.options(joinedload('shots'))

	return query.one()


def update_name(collection, commit=True):
	shotcodes = [s.code for s in collection.shots]
	#if not name:
	if not shotcodes:
		collection.retired = True
		return
	name = shotcodes[0]
	if len(shotcodes) > 1:
		shotranges = qnaming.shotnum_groups(shotcodes, range_str=True)
		entries = []
		for k in sorted(shotranges.keys()):
			if k.endswith('.0'):
				seqname = k[:-2]
			else:
				seqname = k
			entries.append('%s s%s' % (k, shotranges[k].replace(', ', ',')))
			collection.name = ' / '.join(entries)
	else:
		collection.name = name
	#for s in collection.shots:
	#	s.shotgroup_name = collection.name
	if commit:
		collection.commit()
	return collection


##def maintenance():
##	shotgroups = m.Shotgroup.find(m.Shot.projectname=='solan2_animatic35',
##	                              joined_load=['shots'])
##	for sg in shotgroups:
##		for s in sg.shots:
##			s.shotgroup_name =


from qconfig.naming import shotnum
def add_shot(collection, shot, commit=True):
	collection = api.resolve('Shotgroup', collection)
	shot = api.resolve('Shot', shot)

	if shot not in collection.shots:
		collection.shots.append(shot)
	update_name(collection, False)
	if commit:
		collection.commit()
	return collection

def remove_shots(collection, shots, commit=True):
	if not isinstance(shots, (list, tuple)):
		shots = [shots]
	collection = api.resolve('Shotgroup', collection)
	for s in shots:
		for i, x in enumerate(collection.shots):
			if x.id == s['id']:
				s = collection.shots.pop(i)
				#s.shotgroup = None
	update_name(collection, False)
	if commit:
		collection.commit()
	return collection


