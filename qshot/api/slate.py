"""Exlusive collections of entities. Each entity can belong to ONE group"""

import qshot
import qshot.sql.model as m
import qshot.sql.helpers as sqh
import qconfig.naming as qname
import db
import _base as base


def create_slate(project, shots=None, unit='', setup='', shoot_start=None, shoot_end=None,
				 optitrack=False, moco=False, shotgroup=None, name='', code='',
				 auto_set_name=True, add_to_session=True, commit=True, **kwargs):
	if commit and not add_to_session:
		raise qshot.ArgumentError('Cannot commit without adding to session')

	if project is None:
		raise qshot.ArgumentError('Project not specified')
	if kwargs:
		unknown = [k for k in kwargs if k not in m.Slate.columns()]
		if unknown:
			raise qshot.exc.SchemaError('Unknown column%s: %s'
							% ('' if len(unkown)==1 else 's', ', '.join(unknown)))

	project = base.resolve('Project', project)
	shots = base.resolve('Shot', shots, joinedload=['sequence', 'assets'],
						 force_return_list=True) if shots else []
	shotgroup = base.resolve('Shotgroup', shotgroup,  project=project) if shotgroup else None

	args = locals().copy()
	[args.pop(k, None) for k in ('add_to_session', 'commit',
								 'auto_set_name', 'x', 'shots')]

	if not code:
		code = _get_code(project)

	args['code'] = code
	args['name'] = name or code
	args.update(kwargs)

	# Create the slate
	slate = m.Slate(**args)
	if shots:
		set_shots(slate, shots)

	if add_to_session:
		slate.add_to_session(commit)
	return slate

def _get_code(project):
	# Code is generated automatically when Slate is created, and can't be changed later
	# Get all existing slates on project to know what the next number will be
	# This is disabled wile we fix default sorting in Qshot
	codes = m.Slate.query(m.Slate.code, include_retired=True,
						  precommit=False)\
				   .filter(m.Slate.project_id==project.id)\
				   .order_by(m.Slate.code)
	codes = codes.all()
	if not codes:
		code = 'slate_0001'
	else:
		codes = [c[0] for c in codes
				 if c[0].startswith('slate_')
				 and all([x.isdigit() for x in c[0][-4:]])]
		last_num = int(codes[-1][-4:])
		code = 'slate_%04d' % (last_num + 1)
	return code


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
		##if '.0' in seq and len(seqs_shots)>1:
		##	shortseq = seq[:-2]
		##else:
		shortseq = seq

		shotnames = [x.split('_')[1] for x in seqs_shots[seq]]
		name.append('%s_%s' % (shortseq, ' '.join(shotnames)))
	return '/'.join(name)

def _is_default_name(name):
	if not name:
		return True
	if len(name)==10 and name.startswith('slate_') and all([x.isdigit() for x in name[6:]]):
		return True
	if len(name) > 8:
		return (name[0], name[4]) == ('q', '.') and 's' in name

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
			raise TypeError('Unsupported entity type: %s' % ent['entity_type'])
		entities_by_type.setdefault(ent['entity_type'], [])
		entities_by_type[ent['entity_type']].append(ent)

	for enttype, entities in entities_by_type.items():
		entities_by_type[enttype] = base.resolve(enttype, entities)
	return slate, entities_by_type


def add_entities(slate, entities, replace=False, auto_set_name=True, commit=True):
	slate, entities_by_type = _resolve_stuff(slate, entities)

	for enttype, entities in entities_by_type.items():
		entities = sorted(set(entities), key=lambda x: x.code.lower())
		if enttype=='Shot':
			if replace:
				set_shots(slate, entities, commit=False)
			else:
				set_shots(slate, slate.shots + entities, commit=False)
		else:
			colname = enttype.lower()+'s'
			if replace:
				entities = sorted(set(entities),
								  key=lambda x: x.code.lower())
				setattr(slate, colname, entities)
			else:
				entities2 = sorted(set(entities + getattr(slate, colname)),
								  key=lambda x: x.code.lower())
				setattr(slate, colname, entities2)
			_set_name_and_count_columns(slate, colname)

	if commit:
		slate.commit()
	return slate

def remove_entities(slate, entities, commit=True):
	slate, entities_by_type = _resolve_stuff(slate, entities)
	for enttype, entities in entities_by_type.items():
		colname = enttype.lower()+'s'
		current_entities = getattr(slate, colname)[:]
		remaining_entities = [x for x in current_entities if x not in entities]
		print('Remove %i of %i entities' % (len(entities), len(remaining_entities)))

		#setattr(slate, colname, []) # dammnit - validator trouble
		if enttype=='Shot':
			set_shots(slate, remaining_entities)
			for s in remaining_entities:
				s.slatenames = ' '.join([sl.code for sl in shot.slates
									if sl.status not in ('omt', 'rej')])
				s.slate_count = len(s.slates)
		elif enttype=='Asset':
			slate.assets = []
		else:
			raise NotImplementedError(enttype)

	if commit:
		slate.commit()
	return slate


def set_shots(slate, shots, commit=False):
	slate._API_UPDATE_SLATE = True

	shots = sorted(set(shots), key=lambda x: x.code)
	slate.shots = shots
	shotnames = [s.code for s in shots]
	for shot in slate.shots: # need to update shlatenames/slatecount on any shots that are disconnected from slate here
		#shot.slatenames = ' '.join([sl.code for sl in shot.slates
		#							if sl.status not in ('omt', 'rej', 'purge')])
		_set_shot_slatenames_slatecount(shot)

	# Cheap hack to figure out if slate has default name (seqs/shots).
	# If so, auto update the code
	if _is_default_name(slate.name) or slate.name=='Empty Slate':
		slate.name = get_name(shotnames)

	slate.shortname = get_shortname(shotnames)
	slate.shotnames = ','.join(shotnames)
	slate.time_of_day = ','.join(sorted(set([s.time_of_day for s in shots if s.time_of_day])))
	slate.shotcount = len(shots)

	tags = '#'.join([s.tagstr for s in slate.shots if s.tagstr])
	tagstr = '#'.join(sorted(set(tags.split('#'))))
	slate.shot_tags = tagstr

##
##	# Add all sets assigned to shots in slate as assets on slate

	# Add seqs and takes from shots in slate
	#sequences = list(set([s.sequence for s in shots if s.sequence])) or []
	#if sequences:
	seqs = list(set([s.sequence for s in slate.shots if s.sequence]))
	slate.sequences = seqs
	_set_name_and_count_columns(slate, 'sequences')

	# Assign takes that exist on shot to new slate.
	# No, wait, wjaaaaaaaT+???! You Eeeeeediot
	#################takes = []
	#################for s in shots:
	#################	if s.takes:
	#################		takes.extend([t for t in s.takes if not t.retired])
	##if takes:
	##	#takes2 = []
	##	#for t in sorted(takes, key=lambda x: x.id):
	##	#	if t not in takes2:
	##	#		takes2.append(t)
	##	slate.takes = takes
	##	_set_name_and_count_columns(slate, 'takes', commit=False)

	slate.moco = any(['moco' in str(s.tagstr) for s in shots])
	foclength = sorted(set([s.sm_focallength for s in shots if s.sm_focallength]))
	if foclength:
		slate.focal_length = foclength[0]
	else:
		slate.focal_length = None
	if shots:
		slate._thumbnail = shots[0]._thumbnail
	else:
		slate._thumbnail = ''
	sync_shot_assets(slate, commit=False)
	if commit:
		slate.commit()
	del slate._API_UPDATE_SLATE
	return slate

def sync_shot_assets(slate, commit=True): # Add all sets assigned to shots in slate as assets on slate
	assets = []
	for s in slate.shots:
		assets.extend([a for a in s.assets
					   if (a.type.lower()=='set'
						   and not a.retired
						   and not a.code.startswith('cg_'))])
	slate.assets = sorted(set(assets),
						  key=lambda x: x.code.lower())

	_set_name_and_count_columns(slate, 'assets', commit=commit)


def _set_name_and_count_columns(slate, what, commit=True):#, entities):
	# maybe auto ignore assets that aren't sets
	#if value not in getattr(slate, key):
	entities = [x for x in getattr(slate, what) if not x.retired]
	if what=='assets':
		slate.assetnames  = ','.join(sorted(set([x.code for x in entities])))
	elif what=='sequences':
		slate.seqcount  = len(set(entities))
		slate.seqnames  = ','.join(sorted(set([x.code for x in entities])))
	elif what=='shots':
		for s in entities:
			assert isinstance(s, m.Shot), TypeError('Expected shot')
			_set_shot_slatenames_slatecount(s, dry_run=False, echo=False)
	else:
		slate.takenames  = ','.join(sorted(set([x.code for x in entities])))
		slate.takecount  = len(set(entities))

		for k in ('animator', 'lighting_camera', 'camera_assistant', 'camera',
				  'lens', 'aperture', 'rotate',  'machine'):
			value = sorted(set([t[k] for t in slate.takes if t[k] is not None]))
			if value:
				slate[k] = value[0]
	if commit:
		slate.commit()


def _set_shot_slatenames_slatecount(shot, dry_run=False, echo=False):
	shotslates = [sl for sl in shot.slates if sl.status not in ('omt', 'purge')]
	shotslates = sorted(set(shotslates), key=lambda x: x.code)
	slatenames = ' '.join([sl.code for sl in shotslates])

	if shot.slatenames != slatenames:
		if echo:
			print("Update slatenames on shot %s: '%s' > '%s'"
			      % (shot.code, shot.slatenames, slatenames))
		if not dry_run:
			shot.slatenames = slatenames
	if shot.slate_count != len(shotslates):
		if echo:
			print("Update slate_count on shot %s: %s > %i"
			      % (shot.code, shot.slate_count, len(shotslates)))
		if not dry_run:
			shot.slate_count = len(shotslates)
	return slatenames


def merge_slates(slates):
	sqh.replace_sessions(caller='api.merge_slates')
	slates = base.resolve('Slate', slates)#, joinedload=['shots', 'takes'])
	all_shots = []
	shots_w_multi_slates = []
	for slate in slates:
		for shot in slate.shots:
			shotslates = [sl for sl in shot.slates if not sl.status=='rej']
			if len(shotslates)>1:
				#raise Exception('Cannot merge slates when any of the connected shots have more than one slate')
				shots_w_multi_slates.append(shot.code)
				continue
		all_shots.append(sl.shots[0])
	if shots_w_multi_slates:
		raise Exception(('Cannot merge slates when any of the connected'
						' shots have more than one slate.\n(%s)')
						% ', '.join(sorted(set(shots_w_multi_slates))))

	all_shots = sorted(set(all_shots), key=lambda x: x.code)

	# First see if any of the slates have takes
	slates_w_takes = []
	for sl in slates:
		takes = [t for t in sl.takes if not t.retired]
		if takes:
			slates_w_takes.append(sl)

	if len(slates_w_takes)>1:
		raise Exception('Cannot merge slates when more than one of them has takes (%s)'
						% ', '.join([sl.code for sl in slates_w_takes]))
	elif slates_w_takes:
		main_slate = slates_w_takes[0]
	else:
		main_slate = slates[0]

	set_shots(main_slate, all_shots)
	main_slate.status = 'new'

	import retire
	for sl in slates:
		if sl is not main_slate:
			if sl.notes:
				main_slate.notes.extend(sl.notes)
				sl.notes = []
			if sl.shotgroups:
				main_slate.shotgroups.extend(sl.shotgroups)
			#retire.retire_slate(sl, commit=False)
			sl.status = 'purge'

	main_slate.commit()
	return main_slate


