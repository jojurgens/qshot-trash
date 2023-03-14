"""
ShotGroups were used a lot on the Grini movies, for the 'same as' fucntionality.
They were superseded by slates on Kardemommeby.
ShotGroups are exclusive groups of shots, where each shot can only belong to a single
group - with som half assed gui support, automatic naming of groups, and so on.
They will probably be deprecated, or refactored into something more generic,
like `ExclusiveGroup`.
"""
import qshot
import qshot.sql.model as m
import qshot.config.naming as qname

import qshot.api._base as base
import qshot.api.db as db
from qshot.qsix import map2

def create(first, *others):
	'''Add all ``others`` shot to the same collections as ``first``.
	Create a new group if it doesn't have one.'''
	all_shots = [first] + list(others)
	all_shots = base.resolve('Shot', all_shots)
	first, others = all_shots[0], all_shots[1:]

	#group = first.shot_group
	if first.shotgroup_id:
		group = first.shotgroup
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
	if not shotcodes:
		group.retired = True
		return
	name = shotcodes[0]
	if len(shotcodes) > 1:
		if projectname=='knerten4': # hack
			numbers = map2(int, [x.split(' ')[0] for x in shotcodes])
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
	if commit:
		group.commit()
	return group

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