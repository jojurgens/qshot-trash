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
	shots = base.resolve('Shot', shots, joinedload=['sequence', 'assets']) if shots else []
	#sequences = list(set([x.sequence for x in shots]))
	takes = base.resolve('Take', takes,  project=project) if takes else []
	shotgroup = base.resolve('Shotgroup', shotgroup,  project=project) if shotgroup else None

	args = locals().copy()
	[args.pop(k, None) for k in ('add_to_session', 'commit', 'auto_set_name', 'x')]

	# Code is generated automatically when Slate is created, and can't be changed later
	# Get all existing slates on project to know what the next number will be
	# This is disabled wile we fix default sorting in Qshot
	##count = len(m.Slate.find(m.Slate.project_id==project.id, precommit=False))
	##args['code'] = '%s_%04d' % (project.code, count+1)

	# Create the slate
	slate = m.Slate(**args)

	# Add a bunch of data
	housekeeping(slate, commit=False)

	if add_to_session:
		slate.add_to_session(commit)
	return slate


def get_code(shotnames):
	if not shotnames:
		return 'Empty slate'
	seqs_shots = {}
	for s in sorted(shotnames):
		seqname = s.split('_')[0]
		seqs_shots.setdefault(seqname, [])
		seqs_shots[seqname].append(s)

	name = []
	for seq in sorted(seqs_shots.keys()):
		##if '.0' in seq and len(seqs_shots)>1:
		##	shortseq = seq[:-2]
		##else:
		shortseq = seq

		shotnames = [x.split('_')[1] for x in seqs_shots[seq]]
		name.append('%s_%s' % (shortseq, ' '.join(shotnames)))
	return '/'.join(name)

def get_shortname(shotnames):
	if not shotnames:
		return 'Empty slate'
	seqs_shots = {}
	for s in sorted(shotnames):
		seqname = s.split('_')[0]
		seqs_shots.setdefault(seqname, [])
		seqs_shots[seqname].append(s)

	name = []
	for seq in sorted(seqs_shots.keys()):
		# shorten seqname									assets=[s.assets for s

		shortseq = seq[1:]
		if '.0' in shortseq:
			shortseq = shortseq[:-2]
		if shortseq.startswith('0'):
			shortseq = shortseq[1:]
		if shortseq.startswith('0'):
			shortseq = shortseq[1:] # bah

		shot_shortnames = []
		try:
			shotranges = qname.shotnum_groups(seqs_shots[seq], range_str=True)
		except:
			shotranges = {seq: ','.join(seqs_shots[seq])}
			print('ShotRanges error: %s' % shotranges)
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

def housekeeping(slate, commit=True):
	shots = slate.shots
	slate.code      = get_code([s.code for s in shots])
	slate.shortname = get_shortname([s.code for s in shots])

	slate.sequences = list(set([s.sequence for s in shots if s.sequence])) or []
	slate.seqcount  = len(slate.sequences)
	slate.seqnames  = ','.join(sorted(set([s.code for s in slate.sequences])))

	slate.assets = []
	for s in shots:
		slate.assets.extend([a for a in s.assets
						   if a.type.lower()=='set' and not a.code.startswith('cg_')])
	slate.assetnames  = ','.join(sorted(set([s.code for s in slate.assets])))

	slate.takes = []
	for s in shots:
		slate.takes.extend([ t for t in s.takes if not t.retired])
	slate.takenames  = ','.join(sorted(set([s.code for s in slate.takes])))
	slate.takecount = len(slate.takes)

	if slate.takes:
		for k in ('animator', 'lighting_camera', 'camera_assistant', 'camera',
				  'lens', 'aperture', 'rotate', 'local_shoot', 'local_purged',
				  'moved', 'machine'):
			value = sorted(set([t[k] for t in slate.takes if t[k] is not None]))
			if value:
				slate[k] = value[0]

	slate.moco = any(['moco' in s.tagstr for s in shots])
	fucklength = sorted(set([s.sm_focallength for s in shots if s.sm_focallength]))
	if fucklength:
		slate.focal_length = fucklength[0]
	else:
		slate.focal_length = None
	slate.shotcount = len(shots)
	slate.shotnames = ','.join(sorted(set([s.code for s in shots])))
	slate._thumbnail = shots[0]._thumbnail

	if commit:
		slate.commit()

def add_entities(slate, entities, replace=False, auto_set_name=True, commit=True):
	slate, entities_by_type = _resolve_stuff(slate, entities)

	for enttype, entities in entities_by_type.items():
		colname = enttype.lower()+'s'
		if replace:
			setattr(slate, colname, entities)
		else:
			getattr(slate, colname).extend(entities)

	housekeeping(slate, False)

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

	housekeeping(slate, False)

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

