"""Exlusive collections of entities. Each entity can belong to ONE collection"""

import qshot.sql.model as m
#import datetime


##def create(shots):
##	collection = m.Shot_collection(id(shots[0]),
##	                             shots=shots)
##	collection.add_to_session()
##	update_name(collection)
##	collection.commit()
##	return playlist

def update_name(collection, commit=True):
	shotcodes = [s.code for s in collection.shots]
	#if not name:
	name = shotcodes[0]
	if len(shotcodes) > 1:
		name += ' + %i more' % (len(shotcodes)-1)
	collection.name = name
	if commit:
		collection.commit()
	return collection

def add_shot(collection, shot, commit=True):
	if shot not in collection.shots:
		collection.shots.append(shot)
	update_name(collection, False)
	if commit:
		collection.commit()
	return collection


def find(shots):
	from sqlalchemy.orm import joinedload
	shot_ids = [s.id for s in shots]
	query = m.Shot_collection.find(m.Shot_collection.shot_id.in_(shot_ids))
	if type:
		query = query.filter(Playlist.type==type)

	query = query.options(
	                joinedload('playlistentries')\
	                    .joinedload('shot')\
	                        .joinedload('versions'))
	result = query.all()
##	sqh.print_query(query)
	result = query.all()
##	print
##	print [p.code for p in result]
##	extr = result[0].extract()
##	for p in result:
##		print '      ',p.playlistentries
##	print '-'*80
	return result


def create(first, *others):
	'''Add all ``others`` shot to the same collections as ``first``.
	Create a new collection if it doesn't have one.'''
	import qshot.api._base as api
	all_shots = [first] + list(others)
	all_shots = api.resolve('Shot', all_shots)
	first, others = all_shots[0], all_shots[1:]

	collection = first.shot_collection
	if first.shot_collection_id:
		collection = first.shot_collection
	else:
		collection = m.Shot_collection(code='%s/%s' % (first.projectname, first.code),
		                               shots=[first])
		collection.add_to_session()
	collection.shots.extend(others)
	update_name(collection, False)
	collection.commit()
	return collection


if __name__=='__main__':
	import qshot.sql.helpers as sqh
	shots = m.Shot.find(m.Shot.projectname=='solan2',
	                    m.Shot.seqname=='q009.0')

	c1a = create(shots[0], shots[1])
	c1b = create(shots[0], shots[2])

	c2a = create(*shots[3:])
	assert shots[0] not in c2a.shots
	assert shots[4] in c2a.shots

	c2b = create(shots[0], shots[4])
	assert shots[4] in c1a.shots
	assert shots[4] not in c2a.shots

	c1a