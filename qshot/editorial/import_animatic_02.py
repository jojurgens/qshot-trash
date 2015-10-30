# ------------------------------------------------------------------------------
# set sys.path
import os,sys,imp
x = os.path.dirname(__file__)
while os.path.basename(x) != 'qshot':
	x = os.path.dirname(x)
startup = imp.load_module('startup', *imp.find_module('startup', [x]))
startup.startup()
del(imp, startup)
# ------------------------------------------------------------------------------

import qshot
from qshot import Path
import datetime as dt
from random import randint
from qshot.lib.edl.EDL import EditList
from qshot.sql.helpers import execute
from qshot.sql.model import Project, Sequence, Shot, Version, Activity

IMPORT_ANIMATIC_VERSION = int(Path(__file__).stem.split('_')[-1])
USE_MOVIE = True
OVERWRITE_MOV = True
TESTRUN = False
PROJECT_ROOT = {
    'solan2': 'C:/QVISTEN/solan2',
    'hakkebakke': 'N:/hakkebakke'
}

class ImportSequence(object):
	def __init__(self, project,
	             seqname,
	             animatic_version = 1,
	             edit_version = 1,
	             sequence_record = None,
	             shot_records = None):
		self.args = locals().copy()
		for k in ('self','project'):
			del(self.args[k])

		self.new_shots = []
		self.all_shots = []
		self.new_versions = []
		self.all_versions = []

		self.project = project
		self.paths = self.get_paths(project.code, seqname,
		                            animatic_version, edit_version)

		if sequence_record:
			self.sequence = sequence_record
		else:
			sequences = Sequence.find(Sequence.project==project,
				                      Sequence.code==seqname)
			if sequences:
				self.sequence = sequences[0]
			else:
				self.sequence = Sequence(code=seqname, project=project)
				self.sequence.add_to_session()

		self.shots = shot_records or Shot.find(Shot.sequence==self.sequence)
		self.shots = dict((s.code,s) for s in self.shots)

		self.cuts = EditList(self.paths['edl'])
		#self.cuts = self.cuts[:3]
		self

	def main(self,
	         move_to_shotfolders = False,
	         overwrite_data = True,
	         auto_name_shots = False,
	         #create_versions = Fa
	         ):
		if auto_name_shots:
			# Auto rename shots in cutlist according to Qvisten standard - {seqname}_s001.0 etc
			self.set_shotnames() # todo: set cut.ORPHAN
		else:	
			self.match_cuts_to_shots()
##		else:
##			# Broken
##			self._fix_existing_names()

		if not USE_MOVIE and move_to_shotfolders:
			# Copy each shot chunk of whole sequence imseq into corresponding shot folders
			self.move_to_shotfolders()

		for i, cut in enumerate(self.cuts):
			# Create shots in db if they dont exist; update existing ones with data from edl
			shot = self.create_or_update_shot(cut, overwrite_data)

			if USE_MOVIE:
				version = create_version_MOVIE(shot, cut, self.paths)
			else:
				version = create_version_IMSEQ(shot, cut, self.paths)

		#if self.new_shots or overwrite_data:
		if not TESTRUN:
			Project.commit()

		# Make thumbnails
		self.do_imseq_thumbnails()

##		# and movie
##		if not USE_MOVIE:
##			self.export_shot_movies()

	def get_paths(self, *args, **kwargs):
		return get_paths(*args, **kwargs)


	def set_shotnames(self):
		"""Auto rename shots in cut list according to Qvisten standard - {seqname}_s001.0 etc"""
		# TODO: Check if names are correct already
		names = []
		for i, cut in enumerate(self.cuts):
			num = i + 1
			seqname = self.sequence.code
			cut.CODE = '{seqname}_s{num:03d}.0'.format(**locals())
			names.append(cut.CODE)
		return names

	def match_cuts_to_shots(self):
		cuts_by_name = dict((x.clip_name[:13],x) for x in self.cuts)
		orphans = []
		for name, cut in cuts_by_name.items():
			if name in self.shots.keys():
				cut.CODE = name
				self.shots[name].CUT = cut # not needed
				cut.NEW = False
			else:
				orphans.append(cut)
				cut.CODE = name
				cut.NEW = True

		for s in self.shots.values():
			if not hasattr(s, 'CUT'):
				s.status = 'omt'
		return orphans
		                    

# let's try to avoid solan2 pain
##	def _fix_existing_names(self):
##		existing_names = {}
##		for cut in self.cuts:
##			code = cut.clip_name[:13]
##			cut.CODE = code
##			if code=='ERROR':
##				return
##			if code in existing_names:
##				raise Exception('hey schackelakka')
##				if 'a' not in existing_names[code].CODE:
##					existing_names[code].CODE = code+'a'
##				letters = list('bcdefghijhklmnopqrstuvwzyz')
##				for x in list('bcdefghijhklmnopqrstuvwzyz'):
##					if letters and code+x not in existing_names:
##						cut.CODE = code+x
##						letters = None
##			existing_names[cut.CODE] = cut


	def create_or_update_shot(self, cut, overwrite_data):
		"""Create shots in db if they dont exist; update existing ones with data from edl"""
		code = cut.CODE#clip_name[:13]
		print code, cut.edit_in.frame, cut.edit_out.frame

		SHOT = self.shots.get(code)
		if SHOT:
			if overwrite_data:
				apply_cutdata_to_shot(SHOT, cut, self.paths['audio'])
			self.all_shots.append(SHOT)
		else:
			SHOT = create_shot(self.project, self.sequence, cut, self.paths['audio'])
			self.new_shots.append(SHOT)
			self.all_shots.append(SHOT)
		return SHOT


	def move_to_shotfolders(self):
		"""Copy each shot chunk of whole sequence imseq into corresponding shot folders"""
		if USE_MOVIE:
			raise Exception('using movie, bitch')
		for i, cut in enumerate(self.cuts):
			for framenum in range(cut.edit_in.frame, cut.edit_out.frame):
				dest = _copy_footage(self.paths, cut.CODE, framenum)


	def do_imseq_thumbnails(self):
		#if USE_MOVIE:
		#	raise Exception('using movie, bitch')
		import qshot.gui.thumbnail.filmstrip as filmstrip
		for s in self.all_shots:
			for v in s.versions:
				if not v._thumbnail:
					filmstrip.Version__create_thumbnail_and_filmstrip(v)


	def export_shot_movies(self):
		submit_shots = []

		for s in self.all_shots:
			source = Path(self.paths['movie_seq'])
			dest = Path(self.paths['movie_shot'].replace('SHOT', s.code))
			if not dest.exists() or OVERWRITE_MOV:
				submit_shots.append({
			        'audio_offset_frames': s.audio_offset,
			        'audio':          s.audio,
			        'cut_in':         s.cut_in,
			        'cut_out':        s.cut_out,
			        'edit_out':       s.edit_out,
			        'edit_out':        s.cut_out,
			        'image_sequence': s.versions[0].pathXX(),
			        'output_dir':     dest.parent.str,
			        'output_name':    dest.name})

		if submit_shots:
			EXPORT_ARGS = {
		        'individual_files': True,
		        'rv_max_height':    720,
		        'rv_max_width':     1280,
		        'rv_outfps':        24,
		        'rv_outgamma':      0.8,
		        'rv_quality':       0.9,
		        'rv_rthreads':      8,
		        'sequence_filename':'',
		        'sequence_path':    '',
		        'shots':            submit_shots}

			from qshot.apps.export_movie.export import ExportMovies

			ex = ExportMovies(**EXPORT_ARGS)
			ex.submit()


##			if 'animatic35' in cut.clip_name:
##				# matching shot in 35
##				source = A3_SHOTS.get(code)
##				if source:
##					SHOT.sm_anm_source = source.sm_anm_source
##					copy_breakdown_data(source, SHOT)
##			else:
##				SHOT.sm_anm_source = 4



def create_shot(project, sequence, cut, audio_path):
	shot = Shot(code=cut.CODE, status='rdy')
	if not TESTRUN:
		shot.project = project
		shot.sequence = sequence
		shot.add_to_session()
	apply_cutdata_to_shot(shot, cut, audio_path)
	return shot


def apply_cutdata_to_shot(shot, cut, audio_path):
	#def set_if_changed(key, value):
	#	if getattr(column)
	change_values = {
	    'cut_in':   cut.edit_in.frame,
	    'cut_out':  cut.edit_out.frame-1,
	    'edit_in':  cut.edit_in.frame,
	    'edit_out': cut.edit_out.frame-1,
	}
	changed = []
	for k,v in change_values.items():
		if getattr(shot, k) != v:
			setattr(shot, k, v)
			changed.append([shot, k,v])
	#shot.audio =    audio_path
	#shot.audio_offset = cut.edit_in.frame
	if changed:
		print '%s/%s source in/out: %s/%s, edit in/out: %s/%s' % (shot.code, cut.clip_name,
			                                                      cut.source_in.frame, cut.source_out.frame,
			                                                      cut.edit_in.frame, cut.edit_out.frame)
	                                                       


def create_version_IMSEQ(shot, cut, paths):
	# todo: Check if version exists
	path_base = paths['imseq_dest'].replace('SHOT', shot.code)\
	                               .replace(paths['root']+'/', '')
	version_code = '%s_animatic_v001' % shot.code
	if shot.versions:
		version = shot.versions[0] # hack hack hack - todo: Check if version exists
	else:
		version = Version(version_code,
		                  project = shot.project,
		                  sequence = shot.sequence,
		                  shot = shot,
		                  layer = 'main',
		                  oldest = dt.datetime.now(), # cheap whore
		                  newest = dt.datetime.now(), # cheap whore
		                  master = True)
##	files = Path(paths['root'], path_base).parent.files('*jpg')
	version_args = dict(code = '%s_animatic_v001' % shot.code,
	                    name = 'animatic_v001',
	                    source_in     = cut.source_in.frame,
	                    source_out    = cut.source_out.frame-1,
	                    length        = cut.edit_length,
	                    #equal_length  = None,
	                    #_errors       = v.errors,
	                    _filetypes    = 'jpg',
	                    #missing_frameranges = v.missing_frameranges,
	                    path_root     = paths['root'],
	                    path_base     = path_base,
	                    #size          = v.size,
	                    step          = 'animatic',
	                    #type          = v.type
	                    #audio         = paths['audio'],
	                    #audio_offset = cut.edit_in.frame
	                    )
	for k, v in version_args.items():
		if getattr(version, k) != v:
			setattr(version, k, v)

	if not TESTRUN and not version.id:
		version.add_to_session()
	print '    ',version
	return version


def create_version_MOVIE(shot, cut, paths):
	# todo: Check if version exists	
	movie = Path(paths['movie_seq'])
	movie_date = movie.modified().datetime
	version_code = '%s_%s' % (shot['code'], movie.stem[7:]) # goddamn hack whore
	version = None 
	if shot.versions:
		for shot_version in shot.versions:
			if version_code == shot_version.code:
				version = shot_version
				break

	if not version:
		version = Version(version_code,
		                  project = shot.project,
		                  sequence = shot.sequence,
		                  shot = shot,
		                  layer = 'main',
		                  oldest = movie_date, # cheap whore
		                  newest = movie_date, # cheap whore
		                  master = True)
	else:
		version

	version_args = dict(code          = version_code,
	                    name          = movie.stem[7:],
	                    source_in     = cut.edit_in.frame,
	                    source_out    = cut.edit_out.frame-1,
	                    length        = cut.edit_length,
	                    _filetypes    = 'mov',
	                    path_root     = paths['root'],
	                    path_base     = (paths['movie_seq']).replace(paths['root']+'/', '').replace('.mov', '.%s'),
	                    size          = movie.size_bytes(),
	                    step          = 'animatic',
	                    _metadata = str({'import_animatic': IMPORT_ANIMATIC_VERSION,
	                                     'user': qshot.LoggedInUser.name,
	                                     'qshot_version': qshot.__detailed_version__})
	                    )
	for k, v in version_args.items():
		if getattr(version, k) != v:
			setattr(version, k, v)

	if not TESTRUN and not version.id:
		version.add_to_session()
	print '    ',version
	return version

def _copy_footage(paths, shotname, framenum):
	# animatic shots frames are renamed but NOT renumbered!
	source = Path(paths['imseq_path'] % (framenum, 'jpg'))
	dest =  Path(paths['imseq_dest'] % (framenum, 'jpg'))
	dest = dest.replace('SHOT', shotname)
	if not source.exists(): # print '%s\n%s' % (source,dest)
		source = source.replace('0_0','0_')
	if not source.exists() and not dest.exists():
		raise OSError(str(source))

	if not dest.exists():
		source.copy(dest, errors='warn')
	return dest



# ------------------------------------------------------------------------------

def expand_paths(paths):
	paths = paths.copy()
	i = 0
	while any(['{' in p for p in paths.values() if isinstance(p, basestring)]):
		for k,v in paths.items():
			if isinstance(v, basestring):
				paths[k] = v.format(**paths)
		i += 1
		if i > 1000:
			raise StopIteration('GODDAMNIT')
	return paths

def get_paths(projectname,
              seqname,
              animatic_version = 1,
              edit_version = 1,
              get_template = False):

	paths = {}
	paths['seqname'] = seqname
	paths['edit_version'] = edit_version
	paths['edit_version_name'] = 'v{0:03d}'.format(edit_version)
	paths['animatic_name'] = 'animatic%i_%s' % (animatic_version, paths['edit_version_name'])
	paths['root']      = PROJECT_ROOT[projectname]
	paths['seq']       = '{root}/editorial/sequences/{seqname}'

	paths['edl']       = "{root}/editorial/publish/edl/{seqname}_{animatic_name}.edl"
	paths['audio']     = "{seq}/audio/{seqname}_{edit_version_name}.wav"
	#paths['audio']     = "{seq}/audio/{seqname}_{animatic_name}.wav"
	paths['movie_seq'] = "{seq}/animatic/{seqname}_{animatic_name}.mov"
	paths['movie_shot']= "{seq}/animatic/shots/SHOT_animatic.mov"

	if not USE_MOVIE:
		paths['animatic_imseq_dir']= '{root}/editorial/animatic/{seqname}'
		paths['imseq_path']= '{animatic_imseq_dir}/{seqname}_%04d.%s'

		imq = ("{seq}/animatic/SHOT/{edit_version_name}/SHOT_{animatic_name}.%05d.%s")

	path_template = paths
	paths = expand_paths(paths)

	paths['movie_seq'] =_find_movie(paths['movie_seq'])

	for k in sorted(paths.keys()):
		if k != 'imseq_dest':
			v = paths[k]
			if k not in ('edit_version', 'seqname', 'edit_version_name'):
				path = Path(v.format(**paths))
				print '{key}{path} - (exists: {exists})'.format(key=k.ljust(20,'.'),
					                                             path=path,
					                                             exists=(path.exists() if k in ('root','edl','audio')\
					                                                     else path.parent.exists()))
	if get_template:
		return path_template
	return paths

def _find_movie(moviepath):
	#if retry > 10:
	#	raise Exception('goddamn')
	moviepath = Path(moviepath)
	name = moviepath.stem
	movies = Path(moviepath).parent.movies()
	for f in Path(moviepath).parent.movies():
		if f.stem.startswith(name):
			return f
	#return _find_movie(moviepath.replace('animatic1','amimatic'), retry+1)

if __name__=='__main__':
	project = Project.find_one(Project.code=='hakkebakke')
	importer = ImportSequence(project, 'q016.0',
	                          animatic_version = 1,
	                          edit_version = 2)
	importer.main(move_to_shotfolders = False,
	              auto_name_shots = False,
	              overwrite_data = True)