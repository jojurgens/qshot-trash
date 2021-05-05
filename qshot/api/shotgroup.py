"""Exlusive collections of entities. Each entity can belong to ONE group"""
import qshot
import qshot.sql.model as m
from qshot.sql.helpers import print_query
import qshot.config.naming as qname
from qshot.config.naming import shotnum

import _base as base
import db

def create(first, *others):
	'''Add all ``others`` shot to the same collections as ``first``.
	Create a new group if it doesn't have one.'''
	all_shots = [first] + list(others)
	all_shots = base.resolve('Shot', all_shots)
	first, others = all_shots[0], all_shots[1:]

	#group = first.shot_group
	if first.shotgroup_id:
		group = first.shot_group
	else:
		group = m.Shotgroup(code='%s/%s' % (first.projectname, first.code),
		                    project = first.project,
		                    shots=[first])
		group.add_to_session()
	group.shots.extend(others)
	update_name(group, False)
	group.commit()
	return group


def get_name(id):
	"""Returns the name of a single shotgroup"""
	querystr =  ("SELECT id, code, name FROM Shotgroup "
	             "WHERE retired=0 and id=%i") % id
	group = db.execute_query(querystr, scoped_session=True)
	if group:
		return group[0]['name']
	else:
		raise qshot.exc.FindOneError(querystr)

def find_one(shot, project=None, join_shots=True, join_versions=False,
             precommit=qshot.constants.precommit):
	from sqlalchemy.orm import joinedload
	shot = base.resolve('Shot', shot, project=project, precommit=precommit)
	#if not shot['shotgroup_id']:
	#	return None
	# multiple - implement later
	#query = m.Shotgroup.query().join(m.Shotgroup.shots)\
	#	    .filter(m.Shot.id.in_(shot_ids))

	if project:
		query = m.Shotgroup.query(precommit=False).filter(
		    m.Shotgroup.project_id==project['id'])
	else:
		query = m.Shotgroup.query(precommit=False).filter(
		    m.Shotgroup.id==shot['shotgroup_id'])

	if join_versions:
		query = query.options(joinedload('shots').joinedload('versions'))
	elif join_shots:
		query = query.options(joinedload('shots'))

	return query.one()


def update_name(group, commit=True, projectname=''):
	shotcodes = [s.code for s in group.shots]
	#if not name:
	if not shotcodes:
		group.retired = True
		return
	name = shotcodes[0]
	if len(shotcodes) > 1:
		if projectname=='knerten4': # hack
			numbers = map(int, [x.split(' ')[0] for x in shotcodes])
			import qshot.lib.helpers as h
			group.name = h.range_str(numbers)
		else:
			shotranges = qname.shotnum_groups(shotcodes, range_str=True)
			entries = []
			for k in sorted(shotranges.keys()):
				if k.endswith('.0'):
					seqname = k[:-2]
				else:
					seqname = k
				entries.append('%s s%s' % (k, shotranges[k].replace(', ', ',')))
				group.name = ' / '.join(entries)
	else:
		group.name = name
	#for s in group.shots:
	#	s.shotgroup_name = group.name
	if commit:
		group.commit()
	return group


##def maintenance():
##	shotgroups = m.Shotgroup.find(m.Shot.projectname=='solan2_animatic35',
##	                              joined_load=['shots'])
##	for sg in shotgroups:
##		for s in sg.shots:
##			s.shotgroup_name =


##def add_entity(group, shot, commit=True):
##	group = base.resolve('Shotgroup', group)
##	shot = base.resolve('Shot', shot)
##	shot.shotgroup = group
##
##	if shot not in group.shots:
##		group.shots.append(shot)
##	update_name(group, commit=False)
##	if commit:
##		group.commit()
##	return group

def add_entity(group, shot, commit=True):
	group = base.resolve('Shotgroup', group)
	shot = base.resolve('Shot', shot)
	shot.shotgroup = group

	if commit:
		shot.commit()
	update_name(group, commit=False, projectname=shot.projectname)
	if commit:
		shot.commit()
	return group

def remove_entities(group, shots, commit=True):
	if not isinstance(shots, (list, tuple)):
		shots = [shots]
	group = base.resolve('Shotgroup', group)
	for s in shots:
		for i, x in enumerate(group.shots):
			if x.id == s['id']:
				s = group.shots.pop(i)
				#s.shotgroup = None
	update_name(group, False)
	if commit:
		group.commit()
	return group

def find_empty_groups(project, one=True):
	"""
	Find one or multiple ShotGroups with no shots"""
	project = base.resolve('Project', project)
	shotgroups = m.Shotgroup.find(m.Shotgroup.project_id==project.id,
	                              joined_load=['shots'])
	groups = []
	for gr in shotgroups:
		shots = gr.shots
		if not shots:
			if one:
				return gr
			else:
				groups.append(gr)
	return groups