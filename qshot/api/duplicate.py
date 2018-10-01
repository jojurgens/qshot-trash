# -*- coding: utf-8-*-
import qshot
import qshot.sql.model as m
import qshot.sql.events
qshot.sql.events.NO_EVENTS2 = True
from qshot.sql.model import Project, Shot, Sequence, Version
from qshot.api._base import resolve

COLUMNS_IGNORE = {
    'all': ['id','sg','code','retired',
            'project_id', 'projectname',
            'created_at', 'created_by_id','created_by_str',
            'updated_at','updated_by_id','updated_by_str',
            '__path_thumbnail', '__path_thumbnail_source',


             'sequence_id', 'seqname', # shot, version
             'scene_id', 'scenename', # shot
             'shot_id', 'shotname', # version
             ],
    'Shot': ['_cache_parent_child', 'parent_id',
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
	_comment_column = None

	def __init__(self, entity, project=None, suffix='-duplicate',
	             columns=None, columns_ignore=None, **kwargs):

		# Get columns whose data will be copied (in addition to any column values
		# passed through kwargs)
		self.columns, self.columns_ignore = self._get_columns(columns, columns_ignore)
		# Get SqlAlchemy instance
		self.original = resolve(self.entity_type, entity)
		self.duplicate = None
		self.suffix = suffix
		self.values = kwargs
		isinstance(entity, m._b.EntityBase)

		#if hasattr(self.original, 'project'):
		self.project = project or self.original.project
		isinstance(entity, m._b.EntityBase)
		isinstance(self.project, m.Project)

		# Ensure that no existing entity in current project has the same code
		if 'code' in self.values:
			self._assert_unique(self.values['code'])
		else:
			self._assert_unique(self.original.code + self.suffix)

		# Copying relations is disabled by default. The following is a hack.
		# Perhaps with m2m we should always copy, then deal with o2o manually?
		relations = {'shot': ('Shot', kwargs.pop('shot', None)),
		             'sequence': ('Sequence', kwargs.pop('sequence', None))}


		# TODO: We really need to deal with relations, particularly on shots
		# 'assets',
		# 'tasks',
		# 'versions'
		# #'audio_file',
		# #'children',
		# ##'created_by',
		# #'files',
		# #'media',
		# #'movies',
		# #'notes',
		# #'parent',
		# #'playlistentries',
		# #'playlists',
		# ##'project',
		# #'project_files',
		# #'publish_events',
		# #'scene',
		# ##'sequence',
		# #'shotgroup',
		# #'takes',
		# ##'updated_by',

		if entity.entity_type=='Shot' \
		   and 'assets' not in self.columns_ignore and 'assets' not in kwargs:
			relations['assets'] = ('Asset', self.original.assets)

		for relcolumn, (etype, rel) in relations.items():
			if hasattr(self.original, relcolumn):
				if rel:
					rel = resolve(etype, rel, project=self.project)
					qshot.PRINT('resolve relation: %s = %s' % (relcolumn, rel))
				else:
					rel = getattr(self.original, relcolumn)
					qshot.PRINT('copy relation: %s = %s' % (relcolumn, rel))
				if rel:
					self.values[relcolumn] = rel
			elif rel:
				raise qshot.exc.ArgumentError("%s has no '%s' column" % (self.entity_type,relcolumn))
		self

	def _assert_unique(self, code):
		"""Ensure that no existing entity in current project has the same code"""
		# ToDo: How to handle commit()?
		table = self.table
		ents_w_same_name = table.find(table.project_id==self.project.id,
		                              table.code==code, precommit=qshot._NOCOMMIT)
		if ents_w_same_name:
			msg = ("A{n} {entity_type} named '{code}' already exists in project '{projectname}'"
		           .format(n = 's' if any([self.entity_type.startswith(x) for x in ('A','E','I','O')]) else '',
		                   entity_type = self.entity_type.lower(),
		                   code = code,
		                   projectname = self.project.code))
			raise qshot.exc.UniqueNameError(msg)


	@property
	def table(self):
		return  m.TABLES[self.entity_type]


	def _get_columns(self, columns, columns_ignore):
		"""
		Get columns whose data will be copied (in addition to any column values
		# passed through kwargs).

		TODO: Copying relations is disabled by default. The following is a hack.
		Perhaps with m2m we should always copy, then deal with o2o manually?
		"""
		db_columns = self.table.columns(relationships=False)

		if columns:
			if columns_ignore:
				raise qshot.exc.ArgumentError("Cannot pass 'columns_ignore' when also passing 'columns'")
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


	def execute(self, add_comment=True):
		dupe = self.duplicate = self.create_duplicate()

		data = self.get_data()
		data.update(self.values)

		print '-' * 120
		print self.duplicate
		columns = sorted(set(self.columns.keys()+self.values.keys()))
		for colname in columns:# sorted(self.columns.keys()):
			value = data.get(colname)
			if value not in ('', None) and value != getattr(self.duplicate, colname):
				print_value = unicode(value).replace('\n','\\n')
				if len(print_value)>120:
					print_value = print_value[:100] + '...'
				qshot.PRINT(u'    {etype}.{colname}{value}'.format(etype=self.entity_type,
								                                   colname=colname.ljust(22,'.'),
								                                   value=print_value))
				dupe[colname] = value

		dupe.project = self.project

		if add_comment and self._comment_column:
			orig = self.original
			message = 'Duplicate of %s/%s(%s)' % (orig.projectname, orig.code, orig.id)
			if orig[self._comment_column]:
				message = '%s\n%s' % (orig[self._comment_column], message)
			orig[self._comment_column] = message

		return dupe

	def commit(self):
		self.duplicate.add_to_session()
		self.duplicate.commit()


class DuplicateShot(DuplicateEntity):
	entity_type = 'Shot'
	_comment_column = 'description'

	def duplicate_versions(self, steps=None, master=False):
		if not self.duplicate:
			raise Exception('execute() must be run first')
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
			code = self.duplicate.code + v.code.replace(self.original.code,'')
			dupeversion = DuplicateVersion(v, code=code, shot=self.duplicate,
			                               sequence=self.duplicate.sequence)
			dupeversion.execute()
			versions.append(dupeversion.duplicate)
		return versions





class DuplicateVersion(DuplicateEntity):
	entity_type = 'Version'
	_comment_column = 'comment'

	def execute(self):
		dupe = super(DuplicateVersion, self).execute()
##		dupe.shot = self.values['shot']
##		dupe.shotname = self.shot.code
##		dupe.sequence = self.shot.sequence
##		dupe.project = self.shot.project
##		dupe.projectname = self.shot.projectname

		orig = self.original
		message = 'Duplicate of %s/%s(%s)' % (orig.projectname, orig.code, orig.id)
		if orig.comment:
			message = '%s\n%s' % (orig.comment, message)
		orig.comment = message
		self

if __name__=='__main__':
	DuplicateEntity.__init__
	dupe = DuplicateShot(21716)
	#dupe.execute()
	dupe.duplicate_versions(steps='animatic')
	data



	# misc testing
	# Error when new shot has duplicate name
	from qshot.lib.helpers import assert_raises
	assert_raises(qshot.exc.UniqueNameError, DuplicateShot, 21716, code='q021.0_s001.1')

	# pass columns or columns_ignore
	dupe = DuplicateShot(21716, columns=['code','id'])
	assert dupe.columns.keys() == ['code','id']
	assert dupe.get_data() == {'code': dupe.original.code,
	                           'id': dupe.original.id}

	assert_raises(qshot.exc.ArgumentError, DuplicateShot, 21716,
	              columns=['code','id'], columns_ignore=[1,2,3])

	skip = ['audio','cut_in','cut_out','cut_duration']
	dupe = DuplicateShot(21716, columns_ignore=skip)
	for x in skip:
		assert x not in dupe.columns
		assert len(dupe.columns)>40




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
##	purgeproject = resolve('Project', purgeproject)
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
