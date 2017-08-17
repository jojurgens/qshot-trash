import qshot.sql.model as m
import qshot.sql.events
qshot.sql.events.NO_EVENTS2 = True
from qshot.sql.model import Project, Shot, Sequence, Version
from qshot.api._base import resolve_entity, resolve_entities

DONT_COPY_COLUMNS = ['id','sg','code','project_id', 'projectname', 'retired',
                     'created_at', 'created_by_id','created_by_str',
                     'updated_at','updated_by_id','updated_by_str',

                     '__path_thumbnail', '__path_thumbnail_source']



##def purge_shots(shots, purgeproject='hakkebakke_purgatory'):
##	purgeproject = resolve_entity('Project', purgeproject)
##	shots = resolve('Shot', shots, joinedload=['versions','tasks','sequence'])
##	purgeseqs = dict((q.code, q) for q in purgeproject.sequences)
##	if not isinstance(shots, list):
##		shots = [shots]
##	for shot in shots: # shot = shots[0]
##		if shot.seqname in purgeseqs:
##			purgeseq = purgeseqs[shot.seqname]
##		else:
##			purgeseq = m.Sequence(shot.seqname, project=purgeproject)
##			purgeseq.add_to_session()
##
##		shot.sequence = purgeseq
##		shot.project = purgeproject
##		shot.assets = []
##
##		for x in shot.versions:
##			x.project = purgeproject
##			x.sequence = purgeseq
##		for x in shot.tasks:
##			x.project = purgeproject
##		for x in shot.takes:
##			x.project = purgeproject
##			x.sequence = purgeseq
##		for x in shot.notes:
##			x.project = purgeproject
##		m.Shot.commit()





def duplicate_sequence(entity, project, suffix='', commit=True):
	new_entity = Sequence(entity.code + suffix,
                          project = project)
	columns = entity.columns(relationships=False)
	print '-' * 80
	print new_entity

	for code in sorted(columns.keys()):
		column = columns[code]
		if code in DONT_COPY_COLUMNS:
			continue
		value = getattr(entity, code)
		if value not in (None, ''):
			#print '    ',code.ljust(20), value
			setattr(new_entity, code, value)

	message = 'Duplicate of %s/%s (%s)' % (entity.projectname, entity.code, entity.id)
	if entity.description:
		message = '%s\n%s' % (entity.description, message)
	entity.description = message
	if commit:
		entity.add_to_session()
		entity.commit()
	return new_entity


class DuplicateEntity(object):

	def __init__(self, shot, project=None, sequence=None, suffix='-duplicate',
	             columns=None, skip_columns=None, **kwargs):

		self.columns = self._get_columns(columns, skip_columns)

		self.original = resolve_entity(self.entity_type, shot)
		self.suffix = suffix
		self.values = kwargs

		if hasattr(self.original, 'project'):
			self.project = project or self.original.project
		if hasattr(self.original, 'sequence'):
			self.sequence = sequence or self.original.sequence

		self._assert_unique()

	def _assert_unique(self):
		if 'code' in self.values:
			table = self.table
			ents_w_same_name = table.find(table.project_id==self.project.id,
			                   table.code==self.values['code'])
			if ents_w_same_name:
				raise qshot.UniqueNameError("A %s named '%s' already exists in project '%s'"
					                        % (self.entity_type.lower(), self.values['code'], self.project.code))


	@property
	def table(self):
		return  m.TABLES[self.entity_type]


	def _get_columns(self, columns, skip_columns):
		db_columns = self.table.columns(relationships=False)

		if columns:
			if skip_columns:
				raise qshot.ArgumentError("Cannot pass 'skip_columns' when also passing 'columns'")
			columns = dict((x, db_columns[x]) for x in db_columns.keys() if x in columns)

		if not columns:
			skip_columns = skip_columns or DONT_COPY_COLUMNS
			if 'sequence_id' not in skip_columns:
				skip_columns.append('sequence_id')
			columns = dict((x, db_columns[x]) for x in db_columns.keys() if x not in skip_columns)

		return columns


class DuplicateShot(DuplicateEntity):
	entity_type = 'Shot'

	def execute(self, commit=True):
		self



if __name__=='__main__':
	from qshot.lib.helpers import assert_raises
	assert_raises(qshot.UniqueNameError, DuplicateShot, 21716, code='q021.0_s001.1')

	dupe = DuplicateShot(21716, columns=['code','id'])
	dupe = DuplicateShot(21716, columns=['code','id'], skip_columns=[1,2,3])
	assert len(dupe.columns)==2

	assert_raises(qshot.UniqueNameError, DuplicateShot, 21716, code='q021.0_s001.1')

	skip = ['audio','cut_in','cut_out','cut_duration']
	dupe = DuplicateShot(21716, skip_columns=skip)
	for x in skip:
		assert x not in dupe.columns
		assert len(dupe.columns)>40


	dupe


def duplicate_shot(shot, project=None, sequence=None, suffix='-duplicate',
                   columns=None, skip_columns=None, commit=True, **kwargs):
	kwargs.update(locals())
	del(kwargs['kwargs'])
	dupe = DuplicateShot(**locals())
	return dupe.execute()
if 0:
	project = project or shot.project
	sequence = sequence or shot.sequence
	s

	if 'code' in kwargs:
		shots = m.Shot.find(m.Shot.project_id==project.id, m.Shot.code==kwargs['code'])
		if shots:
			raise qshot.UniqueNameError("A shot named '%s' already exists in project '%s'"
			                            % (kwargs['code'], project.code))

	new_entity = Shot(kwargs.get('code', shot.code + suffix),
	                  project = project or shot.project,
	                  sequence = sequence or shot.sequence)
	#print '-' * 80
	#print new_entity

	for name in sorted(columns.keys()):
		colums = columns[name]
		if name in kwargs:
			setattr(new_entity, name, kwargs[name])
		else:
			value = getattr(shot, name)
			if value not in (None, ''):
				try:
					print '    ',name.ljust(20), value
				except:
					print name.ljust(20), 'unicode print error (doesnt matter)'
				setattr(new_entity, name, value)

	#if 'code' in kwargs:
	#	new_entity.code = kwargs['code']
	#else:
	#	new_entity.code += '-duplicate'

	message = 'Duplicate of %s/%s (%s)' % (shot.projectname, shot.code, shot.id)
	if shot.description:
		message = '%s\n%s' % (shot.description, message)
	shot.description = message

	if commit:
		shot.add_to_session()
		shot.commit()
	return new_entity


def duplicate_version(entity, new_shot, suffix='', commit=True):
	new_entity = Version(entity.code + suffix,
	                     project = new_shot.project,
	                     sequence = new_shot.sequence,
	                     shot = new_shot)
	columns = entity.columns(relationships=False)
	#print '-' * 80
	#print new_entity
	skip_columns = DONT_COPY_COLUMNS + ['shot_id']
	columns = [x for x in sorted(columns.keys()) if x  not in skip_columns]

	for code in columns:
		column = columns[code]
		value = getattr(entity, code)
		if value not in (None, ''):
			#print '    ',code.ljust(20), value
			setattr(new_entity, code, value)

	message = 'Duplicate of %s/%s (%s)' % (entity.projectname, entity.code, entity.id)
	if entity.comment:
		message = '%s\n%s' % (entity.comment, message)
	entity.comment = message
	if commit:
		entity.add_to_session()
		entity.commit()
	return new_entity


if __name__=='__main__':
	PROJECT = m.Project.find_one(m.Project.code=='solan1_textless2')
	old_shots = m.Shot.find(m.Shot.tagstr.like('%q_imgText%'),
	                        m.Shot.projectname=='solan',
	                        joinedload=['sequence','versions'])
	new_seqs  = dict((x.code,x) for x in PROJECT.sequences)
	new_shots = dict((x.code,x) for x in PROJECT.shots)
	old_seqs = sorted(set([x.sequence for x in old_shots]))

	create_seqs = {}
	for seq in old_seqs:
		if seq.code not in new_seqs:
			create_seqs[seq.code] = duplicate_sequence(seq, PROJECT, commit=False)

	if create_seqs:
		[entity.add_to_session() for entity in create_seqs.values()]
		Sequence.commit()
		new_seqs  = dict((x.code,x) for x in PROJECT.sequences)


	create_shots, create_versions = {}, {}
	for shot in old_shots:
		if shot.code not in new_shots:
			new_shot = create_shots[shot.code] = duplicate_shot(shot, PROJECT,
			                                                    new_seqs[shot.seqname],
			                                                    commit=False)
			versions = [v for v in shot.versions if v.step=='comp']
			for v in versions:
				create_versions[v.code] = duplicate_version(v, new_shot, '-old',
				                                            commit=False)

	if create_shots:
		[entity.add_to_session() for entity in create_shots.values()]
		#Shot.commit()
		#new_shots  = dict((x.code,x) for x in PROJECT.shots)

	if create_versions:
		[entity.add_to_session() for entity in create_shots.values()]
		#Shot.commit()
		#new_shots  = dict((x.code,x) for x in PROJECT.shots)

	if create_shots or create_versions:
		Shot.commit()



##def duplicate_version(version, project, shot, suffix=''):
##	#new_versions = []
##	#for version in versions:
##	new_version = Version(version.code + suffix,
##                          shot = shot,
##                          project = project)
##
##		#print '\nVERSION', version
##		for code in sorted(version_columns.keys()):
##			column = version_columns[code]
##			if code in DONT_COPY_COLUMNS\
##			   or code in ('length','shot_id','source_in'):
##				continue
##			value = getattr(version, code)
##			if value not in (None, ''):
##				print '    ',code.ljust(20), value
##				setattr(new_version, code, value)
##		new_version.source_in = second_shot_startframe
##		new_version.shot = new_shot

if __name__=='__main__':
	shot = resolve_entity('Shot', 33079)
	duplicate_shot(shot, code='q019.0_s032.7')