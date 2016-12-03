"""Why the fuck doesnt this work w sqlite - never mind, it does"""

import unittest
import os
os.environ['QSHOT_SQLITE'] = 'True'
os.environ['RUNNING_UNITTEST'] = 'True'

SQLITE = 1
if SQLITE:
	import qshot.sql.model_sqlite as m
else:
	import qshot.sql.model as m
from qshot.sql.helpers import print_query
from qshot.lib.helpers import run_test



def create(first, *others):
	'''Add all ``others`` shot to the same collections as ``first``.
	Create a new collection if it doesn't have one.'''
	import qshot.api._base as api
	all_shots = [first] + list(others)
	all_shots = api.resolve('Shot', all_shots)
	first, others = all_shots[0], all_shots[1:]

	collection = first.shotgroup
	if first.shotgroup_id:
		collection = first.shotgroup
	else:
		collection = m.Shotgroup(code='%s/%s' % (first.projectname, first.code),
		                               shots=[first])
		collection.add_to_session()
	collection.shots.extend(others)
	update_name(collection, False)
	collection.commit()
	return collection


def find_one(shot, join_shots=True, join_versions=False, precommit=True):
	from sqlalchemy.orm import joinedload
	if not shot['shotgroup_id']:
		return None
	# multiple - implement later
	#query = m.Shotgroup.query().join(m.Shotgroup.shots)\
	#	    .filter(m.Shot.id.in_(shot_ids))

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


class test_Sql_ShotGroup(unittest.TestCase):
	def test_things(self):
		prj = m.Project('xx')
		prj.add_to_session()
		#prj.commit()

		def make_version(i, prj, shot):
			v = m.Version('s%i'%i, shot=shot, project=prj)
			if SQLITE:
				v.add_to_session()
				v.commit()
			return v

		def make_shot(prj, code):
			shot = m.Shot(code, project=prj)
			if SQLITE:
				shot.add_to_session()
				shot.commit()
			for i in range(3):
				make_version(i, prj, shot)
			return shot

		shots = [make_shot(prj, 's%i'%i) for i in range(1,11)]
		prj.commit()
	##	import qshot.sql.helpers as sqh
	##	shots = m.Shot.find(m.Shot.projectname=='solan2',
	##	                    m.Shot.seqname=='q009.0')

		c1a = create(shots[0], shots[1])
		c1b = create(shots[0], shots[2])

		c2a = create(*shots[3:])
		assert shots[0] not in c2a.shots
		assert shots[4] in c2a.shots

		c2b = create(shots[0], shots[4])
		assert shots[4] in c1a.shots
		assert shots[4] not in c2a.shots

		find_s1 = find_one(shots[0])
		x_s1a = find_s1.extract()

		find_s5 = find_one(shots[5], join_versions=True, precommit=False)
		x_s1b = find_s1.extract()
		x_s5 = find_s5.extract()

def run():
	run_test(test_Sql_ShotGroup)

if __name__=='__main__':
	run()