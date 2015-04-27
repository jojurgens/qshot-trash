from qshot.api.entitylist import *
from qshot.api.find import find as _find

if 1:
	def fetch_takes(self):
		#oh_for_fucks_sake = db.e
		tm = time.time()
		shots_by_id = dict((s.id,s) for s in self._raw)
		shot_ids = shots_by_id.keys()
		#from qshot.sql.model
	##	takes1 = api_find.fancyfind('Take',
	##	                           ['shots>Shot.id', 'is', shot_ids])

		tm = time.time()
		takes = _find('Take',
		               ['shots>#>Shot.id', 'is', shot_ids])
		print '    TAKE QUERY', round(time.time()-tm, 3)
		takes_by_id = dict((t.id, t) for t in takes)

##		from qshot.sql.model import Take, Shot
##		takes3 = Take.query().join(Take.shots).filter(Shot.id.in_(shot_ids)).all()
##
##		assert len(takes2) == len(takes3)
##		takes2dict = dict((t.id,t) for t in takes2)
##		takes3dict = dict((t.id,t) for t in takes3)
##
##		t = Take.find(Take.id==2903)
##
##		DUPES, ORPHANS2,ORPHANS3 = {}, [],[]
##		for t in takes2:
##			DUPES.setdefault(t.id, [])
##			DUPES[t.id].append(t)
##			DUPES = [d for d in DUPES.values() if len(d)>1]
##
##		for t in takes2:
##			if t.id not in takes3dict:
##				ORPHANS2.append(t)
##		for t in takes3:
##			if t.id not in takes2dict:
##				ORPHANS3.append(t)
##

		import qshot.api.db as db

		tm = time.time()
		shot_ids = map(str, shot_ids)
		relations = db.execute('SELECT * FROM x_Shot_Take WHERE Shot_id in (%s)' \
		                       % ','.join(shot_ids))
		print '    TAKE RELATIONS', round(time.time()-tm, 3)

		tm = time.time()
		for s in self:
			s.takes = []
		shot_take_relations = dict((s.id, []) for s in self)
		TAKES = []
		y,x,u = 0,0,0
		for rel in relations:
			x += 1
			shot_id, take_id = rel['Shot_id'], rel['Take_id']
			if take_id in takes_by_id:
				TAKES.append(takes_by_id[take_id])
				shots_by_id[shot_id].takes.append(takes_by_id[take_id])
		print '    TAKE THINGS', round(time.time()-tm, 3)
		return TAKES
##
##			shot_take_relations.setdefault(rel['Shot_id'], [])
##			#take = takes_by_id.get(
##			shot_take_relations[rel['Shot_id']].append(rel['Take_id'])
##
####		relations_take = dict((rel['Take_id'], rel['Shot_id']) for rel in relations)
####		relations_shot = dict((rel['Shot_id'], rel['Take_id']) for rel in relations)
####		shots_by_id = dict((s.id, s) for s in self)
####		takes_by_id = dict((t.id, t) for t in takes)
##		takes_by_id = dict((t.id, t) for t in takes)
##
####		shots_takes = {}
##
##		TAKE_ORPHANS = []
##		SHOT_ORPHANS = []
##		TAKES = []
##		for s in self:
##			s.takes = []
##			if s.id not in shot_take_relations:
##				SHOT_ORPHANS.append(s)
##				s.takes = []
##			else:
##				for take_id in shot_take_relations[s.id]:
##					y += 1
##					if take_id in takes_by_id:
##						s.takes.append(takes_by_id[take_id])
##						TAKES.append(takes_by_id[take_id])
##					else:
##						TAKE_ORPHANS.append(take_id)
##		print '    TAKE THINGS', round(time.time()-tm, 3)
##		return TAKES

##			take_ids = [rel['Take_id'] for rel in relations if rel['Shot_id']==s.id]
##			for take_id in take_ids:
##
##			s.takes = [takes_by_id[x] for x in take_ids]
##			for t in s.takes:
##				t.shots = [s]
##				t.shot = s



	@property
	def frames(self):
		dur = 0
		for x in self:
			if not x.cut_duration:
				raise ValueError('cut_duration not set on all shots')
			dur += x.cut_duration
		return int(dur)

class TaskEntity(Entity):
	_entity_type = 'Task'

class TaskList(EntityList):
	_entity_type = 'Task'
	__entity_class__ = TaskEntity

	def __init__(self, *args, **kwargs):
		super(TaskList, self).__init__(*args, **kwargs)



class MovieEntity(Entity):
	_entity_type = 'Movie'
	@property
	def info(self):
		if self._info:
			return eval(self._info)
		return {}

	@property
	def size(self):
		if self.size_bytes:
			import qshot.lib.qpath.pathstr as pathstr
			return pathstr.size_pretty(None, self.size_bytes)

	def set_movie_info(self):
		"""Uses MediaInfo to store various information about the movie. Equivalent
		to ``api.movie.set_movie_info``."""
		import qshot.api.movie
		qshot.api.movie.set_movie_info(self)


class MovieList(EntityList):
	_entity_type = 'Movie'
	__entity_class__ = MovieEntity

	def __init__(self, *args, **kwargs):
		super(MovieList, self).__init__(*args, **kwargs)

	def set_movie_info(self):
		"""Uses MediaInfo to store various information about the movies in list.
		Same as ``api.movie.set_movie_info``."""
		import qshot.api.movie
		qshot.api.movie.set_movie_info(self)

class VersionEntity(Entity):
	_entity_type = 'Version'

	def __init__(self, *args, **kwargs):
		Entity.__init__(self, *args, **kwargs)
		self.PATH = vmodel.pathXX(self.__dict__)

	def edit_info(self, separator=''):
		from qshot.lib.edl import f2t
		if 'shot' in self:
			v,s = self, self.shot
			text = \
			"""{code}
	Shot/Version Start: {s_in}/{v_in} - {tc_s_in} / {tc_v_in}
	Shot/Version End:   {s_out}/{v_out} - {tc_s_out} / {tc_v_out}
	Shot Edit In:       {edit_in} - {tc_edit_in}
	Shot Edit Out:      {edit_out} - {tc_edit_out}""".format(
			    code = v.code,
			    s_in=s.cut_in,            s_out=s.cut_out,
			    v_in=v.source_in,         v_out=v.source_out,
			    edit_in=s.edit_in,        edit_out=s.edit_out,
			    tc_edit_in=f2t(s.edit_in or 0),tc_edit_out=f2t(s.edit_out or 0),
			    tc_s_in=f2t(s.cut_in or 0),    tc_s_out=f2t(s.cut_out or 0),
			    tc_v_in=f2t(v.source_in or 0), tc_v_out=f2t(v.source_out or 0))
			if v.length is not None and s.cut_duration is not None and v.length != s.cut_duration:
				text += '\n\tShot/Version Length: {0}/{1} - DIFFERENCE: {2}'.format(s.cut_duration, v.length,
				                                                                    (v.length-s.cut_duration))
			else:
				text += '\n\tLength: %s' % s.cut_duration
		else:
			text = \
			"""{code}
	Start: {v_in} - {tc_v_in}
	End: {v_out} - {tc_v_out}
	Length: {v_length}""".format(
			                 code = v.code,
			                 v_in=v.source_in,         v_out=v.source_out,
			                 tc_v_in=f2t(v.source_in), tc_v_out=f2t(v.source_out))

		if separator:
			text += '\n'+separator*50
		return text

class VersionList(EntityList):
	_entity_type = 'Version'
	__entity_class__ = VersionEntity

	def __init__(self, *args, **kwargs):
		EntityList.__init__(self, *args, **kwargs)

##	def _add_some_shit_and_make_nice(self):
##		super(VersionList, self)._add_some_shit_and_make_nice()
##		import qshot.entities.version.model as vmodel
##		for v in self._raw:
##			# temp
##			v['PATH'] = vmodel.pathXX(v)


	def _fetch(self, link_type, return_class,
	           relation_column='', connection=None):
		if self.data == []:
			return []
		relation_column = relation_column or link_type.lower()+'_id' # shot_id

		this_side_versions = dict((x[relation_column],x) for x in self._raw)
		ids = map(str, [x[relation_column] for x in self._raw if x[relation_column]])

		connection = connection or _db.ConnectionWrapper()
		statement = 'SELECT * FROM %s WHERE id IN (%s)'\
		              % (link_type, ','.join(map(str,ids)))

		other_side = connection.execute(statement, entity_type=link_type)
		entitylist = return_class()._inject_data(other_side)
		return entitylist

	def fetch_shots(self, connection=None):
		other_side = self._fetch('Shot', ShotList)

		orphans = [x for x in self._raw if not x['shot_id']]
		if orphans:
			print 'WARNING: Orphan Version:', [x['id'] for x in orphans]

		# Merge versions and shot, so that each version has a shot entry.
		# DO NOT do the same on the shot side, since we can't be certain that we
		# have all versions
		_base.merge_one_to_many(other_side, None,
		                        self, 'shot', 'shot_id')
		return other_side

	def fetch_movies(self, connection=None):
		ids = [x['id'] for x in self._raw]
		movies = _api_find.find('Movie', version_id=ids).execute()
		_base.merge_one_to_many(self._raw, 'movie',
		                        movies._raw, 'version', 'version_id')
		for x in self._raw:
			if x['movie']:
				x['movie'] = x['movie'][0]
		return movies

##		link_type = 'Shot'
##		relation_column = link_type.lower()+'_id' # shot_id
##
##		this_side_versions = dict((x[relation_column],x) for x in self._raw)
##		ids = map(str, [x[relation_column] for x in self._raw if x[relation_column]])
##
##		orphans = [x for x in self._raw if not x[relation_column]]
##		if orphans:
##			print 'WARNING: Orphan Version:', [x['id'] for x in orphans]
##
##		connection = connection or _db.ConnectionWrapper()
##
##		other_side = connection.execute('SELECT * FROM Shot WHERE id IN (%s)'\
##		                                % ','.join(map(str,ids)),
##		                                entity_type = 'Shot')
##
##		# Merge versions and shot, so that each version has a shot entry.
##		# DO NOT do the same on the shot side, since we can't be certain that we
##		# have all versions
##		_base.merge_one_to_many(other_side, None,
##		                        self._raw, 'shot', 'shot_id')
##		#by_code = dict((v['code'],v) for v in self._raw)
##		for v in self._raw:
##			v['shot']['project'] = v['project']
##		shotlist = ShotList()
##		shotlist._raw = other_side
##		return shotlist


class NoteEntity(Entity):
	_entity_type = 'Note'

class NoteList(EntityList):
	_entity_type = 'Note'
	__entity_class__ = NoteEntity

	"""Just trying out"""
##	def __init__(self, data):
##		super(NoteList, self).__init__(data)
##		import datetime as dt
##		self._object_created = dt.datetime.now()

	def fetch_replies(self, connection=None):
		if not self._raw:
			return self
		notedict = dict((x['id'],x) for x in self._raw)
		connection = connection or _db.ConnectionWrapper()
		replies = connection.execute('SELECT * FROM Reply where note_id IN (%s)'\
			                         % ','.join(map(str,notedict.keys())))
		for rep in replies:
			note = notedict[rep['note_id']]
			rep['note'] = note
			note.setdefault('replies',[])
			note['replies'].append(rep)
		return self

ENTITY_TYPES = {
    'Project':  [ProjectList,  ProjectEntity],
    'User':     [UserList,     UserEntity],
    'Asset':    [AssetList,    AssetEntity],
    'Sequence': [SequenceList, SequenceEntity],
    'Shot':     [ShotList,     ShotEntity],
    'Assetfile':[GalleryList,  GalleryEntity],
    'Version':  [VersionList,  VersionEntity],
    'Note':     [NoteList,     NoteEntity],
    'Movie':    [MovieList,    MovieEntity],
    'Task':     [TaskList,     TaskEntity]
}

def _get_class(entity_type, entitylist=True):
	if entity_type in ENTITY_TYPES:
		listclass, entityclass = ENTITY_TYPES[entity_type]
	else:
		listclass, entityclass = EntityList, Entity
	if entitylist:
		return listclass or EntityList
	else:
		return entityclass or Entity

if __name__=='__main__':
	assets = _api_find.find('Asset', projectname='knutsen',
	                       type='char')
	tasks =  assets.fetch_tasks()
	assets[1]
	for s in assets:
		print s['code']
	assets

##if __name__=='__main__':
##	shots = _api_find.find('Shot', projectname='knutsen',
##	                       seqname='q002.0')
##	shot_tasks =  shots.fetch_tasks()
##	shots[1]
##	for s in shots:
##		print s['code']
##	shots