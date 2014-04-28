import os, sys, time
from datetime import datetime
import UserDict
import copy

# --------------------------------------------
# set paths
force = True
dirname = os.path.dirname
here = dirname(dirname(__file__))
if __name__=='__main__':
	sys.path.insert(0, here)
else:
	for i, p in enumerate(sys.path):
		if 'qshot' in p and p!=here:
			sys.path[i] = here
			break
	if not any(['qshot' in x for x in sys.path]):
		sys.path.append(here)
	try:
		del(dirname,  here, i, p, x)
	except:
		pass
# --------------------------------------------


import qshot.programs.shotgun_model.entity_core
import qshot.programs.shotgun_model.entities.shot_mixin
from qshot.lib.qpath import Path
from qshot.lib.dicts import sdict
import qshot.config as CONFIG
f = CONFIG.fieldnames
#import qshot.reader2
import qshot.sql.model as model
import qshot.__init__ as _init
import qshot.loggers as loggers

# ------------------------------------------------------------------------------





def get_sequences(projectname):
	print 'get_sequences() is decrepated - use get_seqnames()'
	return []
	#return get_seqnames(projectname)


class Data(sdict):
	def __init__(self, data):
		self.__dict__ = data

	def setattr(self, key, value, secret_argument=None):
		self[key] = value

	def extract(self, deepcopy=True, pickleable=False):
		data_orig = self.__dict__
		if deepcopy:
			1
##			#self.__debug('
##			# copy before deepcopy. Some thread may happen to update
##			# the original data at the exact same moment
##			data = data_orig.copy()
##			# don't ddepcopy SqlAlchemy objects
##			#sq,, sql_imseq = False, False
##			data.pop('_sql', None)
##			data.pop('_source_obj', None)
##			if 'imseq' in data and '_sql' in data['imseq']:
##				data['imseq'] = data['imseq'].copy()
##				data['imseq'].pop('_sql', None)
##			data = copy.deepcopy(data)
		return data_orig

class EntityCore(object):
	def setattr(self, k, v):
		self.__dict__[k] = v

class _shared_mixin(object):
	__debug = loggers.register_logger('qshot.shotlist._shared_mixin').debug

	@property
	def projectpaths(self):
		if not self._projectpaths or CONFIG.reload_scripts:
			import qshot.projectpaths as projectpaths
			if CONFIG.reload_scripts: reload(qshot.projectpaths)

			self.setattr('_projectpaths',
			        qshot.projectpaths.ProjectPaths(projectname=self.projectname))
		return self._projectpaths


	@property
	def projectpaths_imq(self): # decrepate!
		if not hasattr(self, '_projectpaths_imq') or CONFIG.reload_scripts:

			import qshot.projectpaths as prp
			if CONFIG.reload_scripts: reload(prp)

			self.setattr('_projectpaths_imq',
			        prp.GetImageSequence(projectname=self.projectname))
		return self._projectpaths_imq


	def setvalue(self, what, value):# qshot only - just to make it easier to do breakpoints
		self.__debug('')
		setattr(self, what, value)





def _shared__set_list(self, data): # rename to set_list
	#self.__calls['set_list'] += 1
	#self.__debug(self.__calls['set_list'])
	if not data:
		#self.__debug('no data; call super')
		#super(ShotList, self).set_data(None)
		self.data = []
		self.named = {}
	else:
		#def get_entity_class(entity_type):
		#	#self.__debug('')
		#	if entity_type=='Shot':
		#		return Shot
		#	raise Exception(entity_type)

		entities = []
		#entity_class = Shot#get_entity_class(self.type)# hahaha

		for entity_data in data:
			#self.__debug('instance entity %s/%s' % (entity_data.get('name', entity_data.get('code')), entity_data.get('id')))
			kwargs = {'data': entity_data}
			if self.type=='Shot':
				kwargs.update({
				    # dpnt init projectpaths for every bloody shot
					  #'projectpaths': self.projectpaths,
					  'projectname': self.projectname,
				      'step': self.step})

			entity_obj = self.entity_class(**kwargs)
			entities.append(entity_obj)

		# todo: unhinge from old sg_model mess
		self.data = entities
		from qshot.lib.dicts import sdict
		self.named = sdict(dict([(e.data['code'], e) for e in entities]))


class Seq(_shared_mixin, qshot.programs.shotgun_model.entity_core.Entity):
	type = 'Sequence'
	__persistent__ = False
	_schema_strict = False

	def __init__(self, data=None, projectpaths=None, **kwargs):
		self.__dict__.update({
		    '_projectpaths': projectpaths,
		    'playback_source': 'server',
		    'data': data,
		})
		super(Seq, self).__init__(data=data, **kwargs)

		#for k in 'code seqname projectname edit_in edit_out cut_in cut_out scene'.split(' '):
		for k in self.schema.keys():
			if not hasattr(self, k):
				self.data.setattr(k, None, True, secret_argument=289209)
		self.CODE = self.data['code']



class SeqList(qshot.programs.shotgun_model.entity_core.EntityList, _shared_mixin):
	type = 'Sequence'
	entity_class = Seq # hmmm

	__debug = loggers.register_logger('qshot.shotlist.SeqList').debug

	set_list = _shared__set_list

	def __init__(self, projectname='', empty=False):
		self.__debug("SeqList('%s'" % projectname)
		self.projectname = projectname

		if not empty:
			data = self.read()
			self.set_list(data)

	def read(self):
		self.__debug('call reader')
		import qshot.sql.find as find

		if 'jj' in __file__:
			return find.find_seqs('Sequence', self.projectname)
		else:
			try:
				# Careful with that session, Eugene
				return find.find_shots('Shot', self.projectname,
			                                      self.seqname, self.db_filters)
			except Exception as err:
				#if "Too many connections" in str(err):
				raise CONFIG.DatabaseError(err)




class Shot(qshot.programs.shotgun_model.entity_core.Entity):
	type = 'Shot'
	__persistent__ = False
	_schema_strict = False
	__debug = loggers.register_logger('qshot.shotlist.Shot').debug

	# __data_class__ =
	def __init__(self, data=None, projectpaths=None, step='', **kwargs):
		# don't call super._init__
		#qshot.programs.shotgun_model.entity_core.Entity.__init__(self, data, **kwargs)
		#self.__debug('')
		self.__dict__.update({
		    '_projectpaths': None,
		    'projectname': None,
		    'step': step,
		    'playback_source': 'server',
		    'data': None,
		    'ID': {'type': self.type, 'id': data.get('id')},
		    'CODE': data.get('code', data.get('name'))
		})

		self.__dict__['projectname'] = kwargs.get('projectname')
		if not self.projectname:
			if 'project' in data:
				if isinstance(data['project'], qshot.programs.shotgun_model.entity_core.Entity):
					self.__dict__['projectname'] = data['project'].name
				else:
					self.__dict__['projectname'] = data['project']['name']
			elif 'projectname' in data:
				self.__dict__['projectname'] = data['projectname']
			else:
				raise Exception('projectname missing')

		if 'Row' in data.__class__.__name__:
			# if passed data is already Data. Todo: handle this in data; raise for now
			raise TypeError('data is Data, not dict')
			#self.data = data
		else:
			self.data = Data(data)

		#self.get_current_version()


	def __getattr__(self, key):
		if key=='paths':
			if hasattr(self, '_raised_exception'):
				raise (self._raised_exception)
			raise Exception('%s.paths raised an Exception' % self.__class__.__name__)

		return getattr(self.data, key)

##	@property
##	def seqname(self):
##		# this is such a mess
##		# seqname is passed except when using Shotgun, since we don't have the seqname yet
##		# get sename from shotname
##		# FIX THIS
##		if 'seqname' in self.data:
##				return self.data['seqname']
##		elif 'sequence' in self.data:
##			return self.data['sequence']['name']
##
##	@property
##	def shotname(self):
##		# this is such a mess
##		# seqname is passed except when using Shotgun, since we don't have the seqname yet
##		# get sename from shotname
##		# FIX THIS
##		if 'shotname' in self.data:
##			return self.data['shotname']
##		elif 'name' in self.data:
##			return self.data['name']
##
##	@property
##	def name(self):
##		return self.data.code

	@property
	def projectpaths(self): # todo: decrepate - use self.paths
		return self._paths()

	def _stacktrace(self, name, err):
		'''pretty print the stacktrace for an Exception'''
		print '-'*80
		print 'ERROR: ' + name
		from qlib.error_handling import stacktrace
		stack = stacktrace(err)
		print '\n'.join(stack)
		print '-'*80

	@property
	def paths(self):
		'''Returns a ``ProjectPaths`` object.
		'''
		try:
			return self._paths()
		except Exception as err:
			'''
			If an Exception occurs inside a property method, it will be
			swallowed and we and up with an AttributeError claiming self.paths does not
			exist So print the error here, and use self._paths internally'''
			self._raised_exception = err
			self._stacktrace('instance qshot.projectpaths.ProjectPaths', err)
			raise err

	def _paths(self):
		if not self._projectpaths or CONFIG.reload_scripts:
			import qshot.projectpaths as projectpaths
			if CONFIG.reload_scripts:
				reload(qshot.projectpaths)

			try:
				qshot.projectpaths.ProjectPaths(projectname=self.projectname,
			                                        seqname=self.seqname,
			                                        shotname=self.shotname)
			except Exception as err:
				raise err

			self.setattr('_projectpaths',
			        qshot.projectpaths.ProjectPaths(projectname=self.projectname,
			                                        seqname=self.seqname,
			                                        shotname=self.shotname))
		return self._projectpaths


	@property
	def projectpaths_imq(self): # todo: decrepate - merge with self.paths
		if not hasattr(self, '_projectpaths_imq') or CONFIG.reload_scripts:

			import qshot.projectpaths as prp
			if CONFIG.reload_scripts:
				reload(prp)

			self.setattr('_projectpaths_imq',
			        prp.GetImageSequence(projectname=self.projectname,
			                             seqname=self.seqname,
			                             shotname=self.shotname))
		return self._projectpaths_imq


	def __setattr__(self, key, value):
		if key in ('data', '_source_obj'):
			self.__dict__[key] = value
		else:
			self.data[key] = value


	def get_current_version(self, step='', setvalue=True, __middle_frame=False):
		if self.versions:
			self.data[f.version_path] = self.versions[-1].path
			self.data[f.current_version] = self.versions[-1]
		else:
			self.data[f.version_path] = ''
			self.data[f.current_version] = None

##		if step != 'comp':
##			self.data[f.version_path] = ''
##			self.data[f.current_version] = None
##
##		self.search_for_image_sequences(step)
##
##		if setvalue:
##			if self.versions:
##				self.data[f.version_path] = self.versions[-1].path
##				self.data[f.current_version] = self.versions[-1]
##		else:
##			print 'hey bitch'
##
##	get_current_version = get_image_sequence


##	def find_versions_on_disk(self, step='', setvalue=False, middle_frame=False):
##		'''Scans shot folders for new image sequeneces'''
##
##		prp = self.projectpaths_imq
##		args = dict(
##		    seqname = self.seqname,
##		    shotname = self.name,
##		    step = step,
##		    cut_in = self.cut_in,
##		    cut_out = self.cut_out,
##		    edit_in = self.edit_in,
##		    edit_out = self.edit_out,
##		    middle_frame = middle_frame,
##		    local = self.playback_source=='server',
##		    get_info=True)
##
##		imseq = prp.get_image_sequence(**args)
##
##		if setvalue:
##			self.data[f.version_path] = imseq
##			self.data[f.current_version] = imseq_info
##
##		# todo: save to sql
##
##		return imseq, imseq_info


	def get_movie(self, step='', setvalue=True):
		#print 'get_latest_version', shot['name'],
		#step = step or self.st
		prp = self.projectpaths
		args = dict(
		    seqname = self.seqname,
		    shotname = self.name,
		    step = step,
		    local = self.playback_source=='server',
		    get_info=True)

		get_movie = prp.get_movie('Shot', **args)

		movie = get_movie
		movie_info = get_movie.__dict__

		if setvalue:
			self.data['movie'] = movie
			self.data['movie_info'] = movie_info

		return movie, movie_info


	def get_thumbnail(self, step, size=64, check_exists=False, DO_BANANA=False,
	                  setvalue=False):
		self.__debug('')
		if not CONFIG._SKIP_THUMBNAILS:
			thumb = self._paths().get('thumbnail', seqname=self.seqname,
		                             shotname=self.name, step=step)
		else:
			thumb = ''
		if setvalue:
			self.data['thumbnail'] = thumb

		return thumb


	def get_audio(self, check_file=False, setvalue=True):
		self.__debug('get_audio')
		audio_file = self.projectpaths.get('audio_sequence',
		                                   **self._projectpath_args())

		if check_file:
			if not audio_file.exists():
				name = audio_file.stem.splitstr('.')
				audio_file = Path(audio_file.parent, ('_'.join(name) + audio_file.ext))
				if not audio_file.exists():
					audio_file = 'AUDIO NOT FOUND'

		if self.playback_source=='local':
			audio_file = self.projectpaths.get_local_path(audio_file, check_exists=True)

		if setvalue:
			self.audio = audio_file
			self.audio_offset_frames = self.edit_in

		self.__debug('get_audio; result: %s' % audio_file)

		return {
		    'audio': audio_file,
		    'audio_offset_frames': self.edit_in
		}


	def _projectpath_args(self):
		return dict(
		    projectname = self.projectname,
		    seqname = self.seqname,
		    shotname = self.name,
		    step = getattr(self, 'step'), # ahhrggj STEP FUCK
		    cut_in = self.cut_in,
		    cut_out = self.cut_out,
		    edit_in = self.edit_in,
		    edit_out = self.edit_out,
		    #DO_BANANA = DO_BANANA,
		    #size=size,
		    #check_exists=check_exists)
		)


	def play(self, **playback_options):
		'''Plays single shot in Rv'''
		self.__debug('')

		import qshot.programs.rv.play
		if CONFIG.reload_rv:
			reload(qshot.programs.rv.play)

		return qshot.programs.rv.play.play(self, s.data.extract(), **playback_options)



class ShotList(qshot.programs.shotgun_model.entity_core.EntityList, _shared_mixin):
	__logname = 'qshot.ShotList'
	__debug = loggers.register_logger(__logname).debug
	__calls = {'set_list':0}

	type = 'Shot'
	__persistent__ = False
	_schema_strict = False
	entity_class = Shot # hmmm

	set_list = _shared__set_list


	def __init__(self,
		         projectname = '',
		         seqname = '',
	             db_filters = None,
		         #datafile = '',
		         #datasource = '',
		         data = None,
		         fps = 24,
		         step = 'animatic',
	             #playback_source = 'server',
	             get_audio = False,
	             get_image_sequence = False,
	             get_movie = False,
	             get_thumbnails = False,
	             get_audio_exists = True,
	             get_versions = False,
	             classes = None,
		         empty = False,
	             #FUCK_YEAH = False,
	             beta = None,

	             reader = None,
	             source_obj = None,
	             _object_id = None,

		         **kwargs):
		self.__debug('')

		if seqname:
			if db_filters.get('seqnames'):
				raise ValueError('seqname, seqnames')
			db_filters['seqnames'] = [seqname]

		# hackadoodle: force image_sequence if comp
##		if step=='comp':
##			get_image_sequence = True

		#assert_type('datafile', datafile, expect_instance = [basestring])
		#assert_type('datasource', datasource, [basestring])
		assert_type('data', data, [list])
		assert_type('projectname', projectname, expect_instance = [basestring])
		#assert_type('seqname', seqname, expect_instance = [basestring])
		assert_type('fps', fps, [int, float])
		assert_type('step', step, expect_instance = [basestring])
		assert_type('get_image_sequence', get_image_sequence, [bool])
		assert_type('get_thumbnails', get_thumbnails, [bool])
		assert_type('empty', empty, [bool])
		#assert_type('FUCK_YEAH', FUCK_YEAH, [bool])

		get_thumbnails, get_audio_exists = False, False

##		if projectname=='pelle2' and not datasource:
##			datasource = 'sql'

		if not projectname:
			if data and 'projectname' in data:
				projectname = data['projectname']
			elif not empty:
				raise ValueError('missing projectname')

		self.__dict__.update(dict(
		    #datafile = datafile,
		    #datasource = datasource,
		    projectname = str(projectname),
		    #seqname = str(seqname),
		    fps = fps,
		    step = str(step),
		    playback_source = 'server', # DECREPATE!
		    classes = classes,
		    empty = empty,
		    #FUCK_YEAH = FUCK_YEAH,
		    _beta = beta,
		    db_filters = db_filters,
		    reader = reader,
		    _source_obj = source_obj,
		    _projectpaths = None,

		    data = None,
		    named = None,
		    maya = False,
		    imageplanes_create = None,
		    args = None,
		    shots = None,
		    _object_id = _object_id

		))

		if empty:
			self.data = []
			self.named = {}
			return

		if not data:
			self.__debug('no data passed - call read()')
			data = self.read()

		#self.seqname = seqname # decrepate - arbitrary shots

		self.set_list(data) # rename to set_list <-- yes, I did, bitch

		if get_versions:
			self.__debug('call __set_versions()')
			self.__set_versions()

##		if get_image_sequence:
##			#print 'get_image_sequence  DISABLED'
##			self.__debug('call get_latest_versions()')
##			#self.get_image_sequences(self.step)

##		if get_movie:
##			self.__debug('call get_movies()')
##			self.get_movies(self.step)
##
##		if get_thumbnails:
##			self.__debug('call get_thumbnails()')
##			self.get_thumbnails(self.step)
##
##		if projectname=='pelle2' and get_audio:
##			self.get_audio(get_audio_exists)


	def __set_versions(self, versions=None):
		self.__debug('')
		if not versions:
			from qshot.programs.shotgun_model import VersionList
			versions = get_shotgun_versions(self.projectname, self.names())
		self.setattr('versions', versions)

		versions_by_shot = {}
		for ver in versions:
			shotn = ver.entity['name'] # todo: return entity object, BITCH.
			versions_by_shot.setdefault(shotn, [])
			versions_by_shot[shotn].append(ver)

		for s in self:
			shot_versions = versions_by_shot.get(s.code)
			if shot_versions:
				s.setattr('versions', VersionList(shot_versions))
			else:
				s.setattr('versions', None)


	def read(self):
##		self.__debug('')
##		if (not self.seqname or not self.projectname) \
##		   and not [x for x in self.db_filters.values() if x]:
##			return []
##
##		else:

		self.__debug('call reader')
		import qshot.reader2
		return qshot.reader2.find_shots(project=self.projectname,
	                                **self.db_filters)


	# --------------------------------------------------------------------------
	# SHARED

	@property
	def shots(self):
		return self.data

##	def __get_image_sequences(self, step=None):
##		self.__debug('')
##		step = step or self.step
##		#return self.get_latest_versions(step)
##		x = []
##		for s in self:
##			x.append(s.get_image_sequence(step, setvalue=True))
##		return x
##
##	def get_movies(self, step=None):
##		self.__debug('')
##		step = step or self.step
##		x = []
##		for s in self:
##			x.append(s.get_movie(step, setvalue=True))
##		return x
##
##	def get_thumbnails(self, step=None):
##		self.__debug('')
##		if not self.data:
##			return
##		step = step or self.step
##		for s in self.data:
##			s.get_thumbnail(step, setvalue=True)
##
##	def get_audio(self, check_file=False):
##		self.__debug('')
##		for s in self.data:
##			s.get_audio(check_file=check_file, setvalue=True)
##
##
##	def thumbnails_refresh(self, execute=True, sizes=None):
##		# todo: push down to shot, refactor,
##		self.__debug()
##		#seqname = self.get_seqname()
##		file_paths = self.projectpaths
##		thumbs = []
##
##		for shot in self.shots:
##			source, source_info = shot.get_latest_version(self.step, middle_frame=True)
##			dest = shot.get_thumbnail(self.step, setvalue=True)
##			thumbs.append((source, dest))
##
##		if execute:
##			import thumbnails
##			if CONFIG.reload_scripts: reload(thumbnails)
##
##			for source, dest in thumbs:
##				thumbnails.convert(source, dest, sizes)
##
##		return thumbs


##	def find_in_range(self, edit_in=None, edit_out=None, outside=False): # Shot.find(1,2).cuts.find(22)
##		'''Find shots by position in edit.
##
##		 * If only ``edit_in`` is given, returns all shots from that point and after.
##		 * Same with ``edit_out``
##		 * If ``outside`` is True, also returns shots where either start or end
##		   of shot is within given range.
##		 '''
##		return find_shot_in_range(edit_in=edit_in, edit_out=edit_out, outside=outside)

	#---------------------------------------------------------------------------

	def play(self, shots=None, **playback_options):
		'''Plays sequence in Rv.

		If ``shots`` is passed (subset of shots in ShotList), plays only those
		shots. Otherwise, plays entire sequence.'''
		self.__debug('')
		import qshot.scratch as scratch
		scratch.PLAY(self, shots, playback_options)
		return

##		shotdata = []#[s.data.extract() for s in shots]
##		for s in shots:
##			shotdata.append(
##
##		# silly shit: Pelle uses cut in/out on shot, on Solan, thats the EDIT in/out, not the version in/out
##		# this must be consolidated with export_movie code
##		if self.projectname == 'solan':
##			for s in shotdata:
##				del(s['cut_in'], s['cut_out'])
##
##		for s in shotdata:
##			if s['version_latest'] is not None:
##				fullres = playback_options.get('playback_format')=='fullres'
##				imseq = s['version_latest'].pathXX(fullres=fullres)
##				s['imseq_path'] = s['image_sequence'] = imseq
##
####		if self.projectname=='solan':
####			# solan shot hack: include Take
####			for i, s in enumerate(shotdata):
####				if 'takes' not in shots[i]:
####					shotdata[i]['takes'] = []
####				shotdata[i]['takes'] = shots[i].takes

##		if playback_options.get('vfxdesktop'):
##			pytt = Path(r'C:\Users\joju\Downloads\vfxDesktop_Beta_0.2010-09-21.1\run-once.py')
##			text = 'import vfxd\n'
##			for s in shotdata:
##				if s['version_latest']:
##					pth = s['version_latest'].path
##					text += '\nvfxd.importClip("%s")' % Path(pth).splitnum('#', join=True)
##			pytt.write(text)
##			os.startfile(r"C:\Users\joju\Downloads\vfxDesktop_Beta_0.2010-09-21.1\vfxdesktop.exe")
##			return
##
##		import qshot.programs.rv.play
##		if CONFIG.reload_rv:
##			reload(qshot.programs.rv.play)
##		playlist = qshot.programs.rv.play.PlayList(self.projectname, shotdata, **playback_options)
##		playlist.play()
##
##
##		return True

	def play_takes(self, shotnames=None, takenames=None):
		if self.type=='Take':
			self.play()
			return
		import qshot.programs.rv.play
		if CONFIG.reload_rv:
			reload(qshot.programs.rv.play)
		qshot.programs.rv.play.ShotList__play_takes(self, shotnames, takenames)


def assert_type(name, value, expect_type=None, expect_instance=None):
	expect_instance = expect_instance or []
	if expect_type and value is not None:
		if type(value) in (basestring, str, unicode):
			expect_instance.append(basestring)
		elif type(value) not in expect_type:
			expect_str = ', '.join([str(x) for x in expect_type])
			raise TypeError("Argument '%s' is %s; expected instance of %s" % (name, type(value), expect_str))

	if expect_instance and value is not None:
		if not any([isinstance(value, x) for x in expect_instance]):
			expect_str = ', '.join([str(x) for x in expect_instance])
			raise TypeError("Argument '%s' is %s; expected instance of %s"\
			                      % (name, type(value), expect_str))



if __name__=='__main__':
	shots = ShotList(
	    projectname = 'pelle2',
	    seqname = 'q002.0',
	    get_image_sequence = False,
	    step = 'comp'
	)
	shots