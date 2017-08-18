# -*- coding: utf-8-*-

import qshot.sql.model as m
import qshot.sql.events
qshot.sql.events.NO_EVENTS2 = True
from qshot.sql.model import Project, Shot, Sequence, Version
from qshot.api._base import resolve_entity, resolve_entities

COLUMNS_IGNORE = {
    'all': ['id','sg','code','retired',
            'project_id', 'projectname',
            'created_at', 'created_by_id','created_by_str',
            'updated_at','updated_by_id','updated_by_str',
            '__path_thumbnail', '__path_thumbnail_source'],
    'Shot': ['_cache_parent_child', 'parent_id',
             'sequence_id', 'seqname',
             'scene_id', 'scenename',
             'shotgroup_id',]
}



def duplicate_sequence(entity, project, suffix='', commit=True):
	new_entity = Sequence(entity.code + suffix,
                          project = project)
	columns = entity.columns(relationships=False)
	print '-' * 80
	print new_entity

	for code in sorted(columns.keys()):
		column = columns[code]
		if code in COLUMNS_IGNORE:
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
	"""Duplicate a shot with all data"""

	def __init__(self, entity, project=None, suffix='-duplicate',
	             #shot = None, # Version only
	             #sequence = None, # Shot only
	             columns=None, columns_ignore=None, **kwargs):

		self.columns, self.columns_ignore = self._get_columns(columns, columns_ignore)

		self.original = resolve_entity(self.entity_type, entity)
		self.duplicate = None
		self.suffix = suffix
		self.values = kwargs

		if 'code' in self.values:
			self._assert_unique()

		if hasattr(self.original, 'project'):
			self.project = project or self.original.project

		relations = {'shot': ('Shot', kwargs.pop('shot', None)),
		             'sequence': ('Sequence', kwargs.pop('sequence', None))}

		for relcolumn, (etype, rel) in relations.items():
			if hasattr(self.original, relcolumn):
				if rel:
					rel = resolve_entity(etype, rel, project=self.project)
					qshot.PRINT('resolve relation: %s = %s' % (relcolumn, rel))
				else:
					rel = getattr(self.original, relcolumn)
					qshot.PRINT('copy relation: %s = %s' % (relcolumn, rel))
				if rel:
					self.values[relcolumn] = rel
			elif rel:
				raise qshot.ArgumentError("%s has no '%s' column" % (self.entity_type,relcolumn))
		self

	def _assert_unique(self, code):
		table = self.table
		ents_w_same_name = table.find(table.project_id==self.project.id,
	                       table.code==code)
		if ents_w_same_name:
			msg = ("A{n} {entity_type} named '{code}' already exists in project '{projectname}'"
		           .format(n = any([self.entity_type.startswith(x) for x in ('A','E','I','O')]),
		                   entity_type = self.entity_type.lower(),
		                   code = code,
		                   projectname = self.project.code))
			raise qshot.UniqueNameError(msg)


	@property
	def table(self):
		return  m.TABLES[self.entity_type]


	def _get_columns(self, columns, columns_ignore):
		db_columns = self.table.columns(relationships=False)

		if columns:
			if columns_ignore:
				raise qshot.ArgumentError("Cannot pass 'columns_ignore' when also passing 'columns'")
			columns = dict((x, db_columns[x]) for x in db_columns.keys() if x in columns)

		if not columns:
			if not columns_ignore:
				columns_ignore = (COLUMNS_IGNORE['all']
				                  + COLUMNS_IGNORE.get(self.entity_type, []))
			columns = dict((x, db_columns[x]) for x in db_columns.keys() if x not in columns_ignore)

		return columns, columns_ignore


	def get_data(self):
		data = {}
		for code, column in self.columns.items():
			data[code] = self.original[code]
		return data


	def create_duplicate(self):
		code = self.values.get('code', self.original.code + self.suffix)
		duplicate = self.table(code = code,
		                       project = self.project)
		isinstance(self.duplicate, m._b.EntityBase)
		return duplicate


	def execute(self):
		dupe = self.duplicate = self.create_duplicate()

		data = self.get_data()
		data.update(self.values)

		print '-' * 120
		print self.duplicate
		for colname in sorted(self.columns.keys()):
			value = data.get(colname)
			if value not in ('', None) and value != getattr(self.duplicate, colname):
				print_value = unicode(value).replace('\n','\\n')
				if len(print_value)>120:
					print_value = print_value[:100] + '...'
				qshot.PRINT(u'    {etype}.{colname}{value}'.format(etype=self.entity_type,
								                                   colname=colname.ljust(22,'.'),
								                                   value=print_value))

		dupe.project = self.project
		return dupe

	def commit(self):
		self.duplicate.add_to_session()
		self.duplicate.commit()


class DuplicateShot(DuplicateEntity):
	entity_type = 'Shot'

	def duplicate_versions(self, steps=None, master=False):
		if isinstance(steps, basestring):
			steps = [steps]
		#V = m.Version
		#query = m.Version.query().filter(V.shot
		orig_versions = self.original.versions
		if steps:
			orig_versions = [v for v in orig_versions if v.step in steps]
		if master:
			orig_versions = [v for v in orig_versions if v.master]

		versions = []
		for v in orig_versions:
			dupeversion = DuplicateVersion(v, shot=self.duplicate)
			dupeversion.execute()
			versions.append(dupeversion.duplicate)


##	def __init__(self, shot, project=None, sequence=None, suffix='-duplicate',
##	            columns=None, columns_ignore=None, **kwargs):
##		super(DuplicateShot, self).__init__(shot, project, suffix, columns, columns_ignore, **kwargs)
##		if sequence:
##			self.sequence = resolve_entity('Sequence', sequence, project=self.project)
##		else:
##			self.sequence = self.original.sequence
##
##	def execute(self, commit=True):
##		dupe = super(DuplicateShot, self).execute(commit=False)
##		dupe.sequence = self.sequence
##		if commit:
##			self.commit()


class DuplicateVersion(DuplicateEntity):
	entity_type = 'Version'

	def execute(self):
		dupe = super(DuplicateVersion, self).execute()


		message = 'Duplicate of %s/%s (%s)' % (entity.projectname, entity.code, entity.id)
		if entity.comment:
			message = '%s\n%s' % (entity.comment, message)
		entity.comment = message
		self

if __name__=='__main__':
	DuplicateEntity.__init__
	dupe = DuplicateShot(21716)
	dupe.execute()
	dupe.duplicate_versions(steps='animatic')
	data



	# misc testing
	# Error when new shot has duplicate name
	from qshot.lib.helpers import assert_raises
	assert_raises(qshot.UniqueNameError, DuplicateShot, 21716, code='q021.0_s001.1')

	# pass columns or columns_ignore
	dupe = DuplicateShot(21716, columns=['code','id'])
	assert dupe.columns.keys() == ['code','id']
	assert dupe.get_data() == {'code': dupe.original.code,
	                           'id': dupe.original.id}

	assert_raises(qshot.ArgumentError, DuplicateShot, 21716,
	              columns=['code','id'], columns_ignore=[1,2,3])

	skip = ['audio','cut_in','cut_out','cut_duration']
	dupe = DuplicateShot(21716, columns_ignore=skip)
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
	skip_columns = COLUMNS_IGNORE + ['shot_id']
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
	old_seqs  = sorted(set([x.sequence for x in old_shots]))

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
##			if code in COLUMNS_IGNORE\
##			   or code in ('length','shot_id','source_in'):
##				continue
##			value = getattr(version, code)
##			if value not in (None, ''):
##				print '    ',code.ljust(20), value
##				setattr(new_version, code, value)
##		new_version.source_in = second_shot_startframe
##		new_version.shot = new_shot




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
