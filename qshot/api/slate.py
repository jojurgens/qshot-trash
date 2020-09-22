"""Exlusive collections of entities. Each entity can belong to ONE group"""

import qshot
import qshot.sql.model as m
import qconfig.naming as qname
import db
import _base as base

def create_slate(project,
				 shots=None, unit='', setup='', shoot_start=None, shoot_end=None,
				 optitrack=False, moco=False, shotgroup=None, takes=None, name='',
				 auto_set_name=True, add_to_session=True, commit=True):

	if commit and not add_to_session:
		raise qshot.ArgumentError('Cannot commit without adding to session')
	if project is None:
		raise qshot.ArgumentError('Project not specified')

	project = base.resolve('Project', project)
	shots = base.resolve('Shot', shots) if shots else []
	takes = base.resolve('Take', takes,  project=project) if takes else []
	shotgroup = base.resolve('ShotGroup', shotgroup,  project=project) if shotgroup else None

	args = locals().copy()
	[args.pop(k) for k in ('add_to_session', 'commit', 'auto_set_name')]

	# Code is generated automatically when Slate is created, and can't be changed later
	# Get all existing slates on project
	count = db.execute_query('SELECT count(id) FROM Slate WHERE project_id=%i' % project.id)
	args['code'] = '%s_%04d' % (project.code, count[0]['count(id)']+1)

	if not name and auto_set_name and shots:
		# FixMe: What about slates that have no shots - only takes?
		# Like genertic backgrounds. We'll probably just use extra
		# placeholder shots for those
		shotnames = [s.code for s in shots] if shots else []
		args['name'] = get_name([s.code for s in shots])

	# Create the slate
	slate = m.Slate(**args)

	if add_to_session:
		slate.add_to_session(commit)
	return slate


def get_name(shotnames):
	if not shotnames:
		return 'Empty slate'
	seqs_shots = {}
	for s in sorted(shotnames):
		seqname = s.split('_')[0]
		seqs_shots.setdefault(seqname, [])
		seqs_shots[seqname].append(s)

	name = []
	for seq in sorted(seqs_shots.keys()):
		# shorten seqname
		shortseq = seq[1:]
		if '.0' in shortseq:
			shortseq = shortseq[:-2]
		if shortseq.startswith('0'):
			shortseq = shortseq[1:]
		if shortseq.startswith('0'):
			shortseq = shortseq[1:] # bah

		shot_shortnames = []
		shotranges = qname.shotnum_groups(seqs_shots[seq], range_str=True)
		name.append('q%s_s%s' % (shortseq, shotranges[seq].replace(' ', '')))
	return '/'.join(name)

def _resolve_stuff(slate, entities):
	slate = base.resolve('Slate', slate)
	if not isinstance(entities, (list, tuple)):
		entities = [entities]

	entities_by_type = {}
	for ent in entities:
		if ent['entity_type'] not in ('Shot', 'Take'):
			raise TypeError('Unsupported entity type: %s' % ent['entuty_type'])
		entities_by_type.setdefault(ent['entity_type'], [])
		entities_by_type[ent['entity_type']].append(ent)

	for enttype, entities in entities_by_type.items():
		entities_by_type[enttype] = base.resolve(enttype, entities)
	return slate, entities_by_type

def add_entities(slate, entities, replace=False, auto_set_name=True, commit=True):
	slate, entities_by_type = _resolve_stuff(slate, entities)

	for enttype, entities in entities_by_type.items():
		colname = enttype.lower()+'s'
		if replace:
			setattr(slate, colname, entities)
		else:
			getattr(slate, colname).extend(entities)

	if 'Shot' in entities_by_type.keys() and slate.shots:
		slate.name = get_name([s.code for s in slate.shots])

	if commit:
		slate.commit()
	return slate

def remove_entities(slate, entities, commit=True):
	slate, entities_by_type = _resolve_stuff(slate, entities)

	for enttype, entities in entities_by_type.items():
		colname = enttype.lower()+'s'
		current_entities = getattr(slate, colname)
		remaining_entities = [x for x in current_entities if x not in entities]
		setattr(slate, colname, remaining_entities)

	if 'Shot' in entities_by_type.keys() and slate.shots:
		slate.name = get_name([s.code for s in slate.shots])

	if commit:
		slate.commit()
	return slate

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

