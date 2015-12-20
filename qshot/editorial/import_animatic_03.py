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
	             shot_records = None,
	             custom_edit_name = False):
		self.args = locals().copy()
		for k in ('self','project'):
			del(self.args[k])

		self.new_shots = []
		self.all_shots = []
		self.new_versions = []
		self.all_versions = []

		self.project = project
		self.paths = self.get_paths(project.code, seqname,
		                            animatic_version, edit_version,
		                            custom_edit_name=custom_edit_name)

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

		if not USE_MOVIE and move_to_shotfolders:
			# Copy each shot chunk of whole sequence imseq into corresponding shot folders
			self.move_to_shotfolders()

		for i, cut in enumerate(self.cuts):
			# Create shots in db if they dont exist; update existing ones with data from edl
			shot = self.create_or_update_shot(cut, overwrite_data)
			version = create_version(shot, cut, self.paths)

		if not TESTRUN:
			Project.commit()

		# Make thumbnails
		self.do_imseq_thumbnails()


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


	def do_imseq_thumbnails(self):
		#if USE_MOVIE:
		#	raise Exception('using movie, bitch')
		import qshot.gui.thumbnail.filmstrip as filmstrip
		for s in self.all_shots:
			for v in s.versions:
				if not v._thumbnail:
					filmstrip.Version__create_thumbnail_and_filmstrip(v)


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
##	shot.audio =    audio_path
##	shot.audio_offset = cut.edit_in.frame
	#if changed and (shot.cut_duration != cut.edit_length):
	print (('%s/%s source in/out: %s/%s, edit in/out: %s/%s - '
           'length: %s > %s') % (shot.code, cut.clip_name,
                               cut.source_in.frame, cut.source_out.frame,
                               cut.edit_in.frame, cut.edit_out.frame,
                               shot.cut_duration, cut.edit_length))


def create_version(shot, cut, paths):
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
              get_template = False,
              custom_edit_name=False):

	paths = {}
	paths['seqname'] = seqname
	paths['edit_version'] = edit_version
	if custom_edit_name:
		paths['edit_version_name'] = edit_version
	else:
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
	if not paths['movie_seq']:
		raise OSError('Could not find sequence movie in %s/animatic' % paths['seq'])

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

def check_cut_duration():
	shots = m.Shot.find(m.Shot.projectname=='hakkebakke')
	for s in shots:
		if s.cut_duration != s.cut_out - s.cut_in + 1\
		   and (s.cut_out, s.cut_in) != (0,0):
			raise Exception('cut_duration')

if __name__=='__main__':
	project = Project.find_one(Project.code=='hakkebakke')
	importer = ImportSequence(project,
	                          'q016.0',
	                          edit_version = 'v003',
	                          custom_edit_name= True)
	raw_input('Happy monkey?')
	importer.main(move_to_shotfolders = False,
	              auto_name_shots = False,
	              overwrite_data = True)
	check_cut_duration()