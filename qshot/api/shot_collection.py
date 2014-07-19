"""Exlusive collections of entities. Each entity can belong to ONE collection"""

import qshot.sql.model as m
import qshot.api._base as api
from qshot.sql.helpers import print_query
import qconfig.naming as qnaming

def create(first, *others):
	'''Add all ``others`` shot to the same collections as ``first``.
	Create a new collection if it doesn't have one.'''
	all_shots = [first] + list(others)
	all_shots = api.resolve('Shot', all_shots)
	first, others = all_shots[0], all_shots[1:]

	#collection = first.shot_collection
	if first.shot_collection_id:
		collection = first.shot_collection
	else:
		collection = m.Shot_collection(code='%s/%s' % (first.projectname, first.code),
		                               project = first.project,
		                               shots=[first])
		collection.add_to_session()
	collection.shots.extend(others)
	update_name(collection, False)
	collection.commit()
	return collection



def find_one(shot, project=None, join_shots=True, join_versions=False, precommit=True):
	from sqlalchemy.orm import joinedload
	shot = api.resolve('Shot', shot, project=project)
	#if not shot['shot_collection_id']:
	#	return None
	# multiple - implement later
	#query = m.Shot_collection.query().join(m.Shot_collection.shots)\
	#	    .filter(m.Shot.id.in_(shot_ids))

	if project:
		query = m.Shot_collection.query(precommit=precommit).filter(
		    m.Shot_collection.project_id==project['id'])
	else:
		query = m.Shot_collection.query(precommit=precommit).filter(
		    m.Shot_collection.id==shot['shot_collection_id'])

	if join_versions:
		query = query.options(joinedload('shots').joinedload('versions'))
	elif join_shots:
		query = query.options(joinedload('shots'))

	return query.one()


def update_name(collection, commit=True):
	shotcodes = [s.code for s in collection.shots]
	#if not name:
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
	if commit:
		collection.commit()
	return collection


from qconfig.naming import shotnum
def add_shot(collection, shot, commit=True):
	collection = api.resolve('Shot_collection', collection)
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
	collection = api.resolve('Shot_collection', collection)
	for s in shots:
		for i, x in enumerate(collection.shots):
			if x.id == s['id']:
				collection.shots.pop(i)
	update_name(collection, False)
	if commit:
		collection.commit()
	return collection


