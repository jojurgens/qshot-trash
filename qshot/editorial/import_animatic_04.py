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
import pprint
from qshot.lib.edl.EDL import EditList
from qshot.sql.helpers import execute
from qshot.sql.model import Project, Sequence, Shot, Version, Activity

IMPORT_ANIMATIC_VERSION = int(Path(__file__).stem.split('_')[-1])
USE_MOVIE = True
OVERWRITE_MOV = True
DRY_RUN = False
PROJECT_ROOT = {
    'solan2': 'C:/QVISTEN/solan2',
    'hakkebakke': 'N:/hakkebakke'
}
PRINT_CREATE_VERSION = True
PRINT_PATHS = False


def _pickle_shots(seqname, **data):
	f = Path(r'C:\qvisten_pipeline\qshot-dev\qshot\editorial\%s_{0}.pcl'
	         % (seqname)).append_date(now=True)
	pickle_cutlist, pickle_data = None, None
	try:
		picklefile_cutlist = Path(f.format('cutlist'))
		picklefile_cutlist.write(data.pop('cutlist'), pickle=True)
		pickle_cutlist = picklefile_cutlist.read(pickle=True)
	except Exception as err1:
		print 'picklefuck', repr(err1), picklefile_cutlist

	try:
		picklefile_data = Path(f.format('data'))
		picklefile_data.write(data, pickle=True)
		pickle_data = picklefile_data.read(pickle=True)
	except Exception as err2:
		print 'picklefuck', repr(err2), picklefile_cutlist

	text = 'import datetime\nfrom qshot import Path\n\n'+pprint.pformat(data)
	prettyprinted = Path(f.replace('.pcl','.py').replace('_{0}','')).write(text)

	del(f, seqname, data)

	return locals()


def _extract_shots(shots, strip_thumbnails=False):
	pickleshots = {}
	for k,s in shots.items():
		s = s.extract()
		#s['CUT'] = s['CUT'].__dict__
		s.pop('CUT', None)
		s.pop('thumbnail', None)
		s['sequence'] = s.get('sequence',{}).get('ID')
		s['project'] = s['project']['ID']
		s['versions'] = [v['id'] for v in s.get('versions', {})]
		pickleshots[s['code']] = s
	return pickleshots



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
		self.changes = []
		self.messages = {}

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


	def main(self,
	         move_to_shotfolders = False,
	         overwrite_data = True,
	         auto_name_shots = False,
	         #create_versions = Fa
	         ):
		if DRY_RUN:
			Project.session.DONT_EVEN_THINK_ABOUT_IT = True

		_pickle_shots_before = _extract_shots(self.shots)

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

		#picklefile.write(pickledata, pickle=True)


		if not DRY_RUN:
			Project.commit()

			# Make thumbnails
			#self.do_imseq_thumbnails()


		_pickle_shots_after = _extract_shots(self.shots)
		self.pickle_result = _pickle_shots(self.sequence.code,
		                                   shots_before = _pickle_shots_before,
		                                   shots_after  = _pickle_shots_after,
		                                   changes = self.changes,
		                                   messages = self.messages,
		                                   args = self.args,
		                                   cutlist = self.cuts)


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
		if len(cuts_by_name) != len(self.cuts):
			raise Exception('duplicate names in edl')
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
				msg = ('<font color=red>  Remove <b>%s</b><br>' % (s.code))
				self.messages[s.code] = msg
		return orphans


	def create_or_update_shot(self, cut, overwrite_data):
		"""Create shots in db if they dont exist; update existing ones with data from edl"""
		code = cut.CODE#clip_name[:13]
##		print code, cut.edit_in.frame, cut.edit_out.frame

		SHOT = self.shots.get(code)
		if SHOT:
			if overwrite_data:
				changes = apply_cutdata_to_shot(self, SHOT, cut, self.paths['audio'])
				if changes:
					self.changes.append(changes)
			self.all_shots.append(SHOT)
		else:
			SHOT = create_shot(self, self.project, self.sequence, cut, self.paths['audio'])
			self.new_shots.append(SHOT)
			self.all_shots.append(SHOT)
			msg = ('<font color=blue>  Create <b>%s</b> (%i frames)</font><br>' % (SHOT.code, SHOT.cut_duration))
			self.messages[SHOT.code] = msg
		return SHOT


	def do_imseq_thumbnails(self):
		#if USE_MOVIE:
		#	raise Exception('using movie, bitch')
		import qshot.gui.thumbnail.filmstrip as filmstrip
		for s in self.all_shots:
			for v in s.versions:
				if not v._thumbnail:
					filmstrip.Version__create_thumbnail_and_filmstrip(v)


def create_shot(SELF, project, sequence, cut, audio_path):
	shot = Shot(code=cut.CODE, status='rdy')
	if not DRY_RUN:
		shot.project = project
		shot.sequence = sequence
		shot.add_to_session()
	changed = apply_cutdata_to_shot(SELF, shot, cut, audio_path)
	return shot


def apply_cutdata_to_shot(SELF, shot, cut, audio_path):
	# not sure if cut_in/out should be same
	change_values = {
	    'cut_in':   cut.edit_in.frame,
	    'cut_out':  cut.edit_out.frame-1,
	    'edit_in':  cut.edit_in.frame,
	    'edit_out': cut.edit_out.frame-1,
	}
	changed = {'shotname': shot.code,
	           'old_length': shot.cut_duration}
	for k, new_value in change_values.items():
		old_value = getattr(shot, k)
		if old_value != new_value:
			changed[k] = [old_value, new_value]
			setattr(shot, k, new_value)
			shot.cut_duration

	if len(changed) == 2:
		changed = None
	else:
		changed['new_length'] = shot.cut_duration
		if shot.id and changed['new_length'] != changed['old_length']:
			msg = '<font color=green>  Change <b>%s</b> length from %s to %s</font><br>' \
			    % (changed['shotname'],
			       changed['old_length'],
			       changed['new_length'])
			SELF.messages[shot.code] = msg

####	shot.audio =    audio_path
####	shot.audio_offset = cut.edit_in.frame
##	#if changed and (shot.cut_duration != cut.edit_length):
##	print (('%s/%s source in/out: %s/%s, edit in/out: %s/%s - '
##           'length: %s > %s') % (shot.code, cut.clip_name,
##	                             cut.source_in.frame, cut.source_out.frame,
##	                             cut.edit_in.frame, cut.edit_out.frame,
##	                             shot.cut_duration, cut.edit_length))
	return changed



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

	if not DRY_RUN and not version.id:
		version.add_to_session()
		if PRINT_CREATE_VERSION:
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

	if PRINT_PATHS:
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


def batch_import(projectname, entries, prompt=False):
	result = {}
	project = Project.find_one(Project.code==projectname)
	for seqname, edit_version in entries:
		importer = ImportSequence(project, seqname,
		                          edit_version = edit_version)
		importer.main(move_to_shotfolders = False,
		              auto_name_shots = False,
		              overwrite_data = True)
		result[seqname] = importer

	print '<body style="font-family:courier">'
	for seq in sorted(result.keys()):
		importer = result[seq]
		print '<h3>%s</h3>' % seq
		for shot in sorted(importer.messages.keys()):
			print importer.messages[shot]
		print '<hr>'
	return result

##if __name__=='__main__':
##	if DRY_RUN:
##		Project.session.DONT_EVEN_THINK_ABOUT_IT = True
##		Project.session.commit = 'DONT_EVEN_THINK_ABOUT_IT'
##	changes = []
##	NEW_SHIT = [('q001.0', 3),
##              ('q003.0', 2),
##              ('q004.0', 2),
##              ('q010.0', 2),
##              ('q011.0', 2),
##              ('q013.0', 2),
##              ('q015.5', 2),
##              ('q017.0', 2),
##              ('q018.0', 3),
##              ('q019.0', 2),
##              ('q020.4', 2),
##              ('q021.0', 2),
##              ('q022.0', 3)]
##	result = batch_import('hakkebakke', NEW_SHIT)

#('q018.0', 3),
"""
if __name__=='__main__':
	if DRY_RUN:
		Project.session.DONT_EVEN_THINK_ABOUT_IT = True
	project = Project.find_one(Project.code=='hakkebakke')
	importer = ImportSequence(project,
	                          'q001.0',
	                          edit_version = 'v003',
	                          custom_edit_name= False)
	if 'qshot-dev' not in __file__:
		raw_input('Happy monkey?')
	importer.main(move_to_shotfolders = False,
	              auto_name_shots = False,
	              overwrite_data = True)
	check_cut_duration()
"""

CREATED = """q019.0_s017.6
q019.0_s017.8
q019.0_s033.3
q019.0_s033.7
q020.4_s040.5
q020.4_s045.5
q020.4_s047.5
q020.4_s053.5
q020.4_s067.3
q020.4_s067.7
q020.4_s091.5
q020.4_s093.5
q020.4_s099.2
q020.4_s099.4
q020.4_s099.5
q020.4_s099.6
q020.4_s099.8
q020.4_s100.3
q020.4_s100.7
q021.0_s053.5
q022.0_s023.5
q022.0_s030.3
q022.0_s030.7
q022.0_s031.3
q022.0_s031.7
q022.0_s034.3
q022.0_s034.7
q022.0_s037.5
q022.0_s042.5
q022.0_s044.0"""


CHANGED = """q001.0_s028.0
q003.0_s001.0
q003.0_s008.0
q004.0_s003.0
q004.0_s004.0
q004.0_s006.0
q004.0_s008.0
q004.0_s009.0
q004.0_s010.0
q004.0_s027.0
q004.0_s030.0
q010.0_s001.0
q010.0_s002.0
q010.0_s005.0
q010.0_s006.0
q010.0_s008.0
q011.0_s014.0
q013.0_s005.0
q013.0_s010.0
q013.0_s011.0
q013.0_s013.0
q013.0_s014.0
q013.0_s015.0
q013.0_s016.0
q013.0_s018.0
q013.0_s024.0
q013.0_s025.0
q013.0_s027.0
q013.0_s028.0
q013.0_s029.0
q015.5_s033.0
q015.5_s034.0
q015.5_s035.0
q015.5_s036.0
q015.5_s042.0
q015.5_s044.0
q015.5_s045.0
q015.5_s046.0
q015.5_s047.0
q015.5_s048.0
q015.5_s049.0
q015.5_s050.0
q015.5_s051.0
q017.0_s005.0
q017.0_s006.0
q017.0_s007.0
q017.0_s010.0
q017.0_s013.0
q017.0_s014.0
q017.0_s015.0
q017.0_s016.0
q017.0_s018.0
q017.0_s021.0
q017.0_s024.0
q017.0_s035.0
q017.0_s037.0
q017.0_s042.0
q018.0_s001.0
q018.0_s002.0
q018.0_s009.0
q018.0_s010.0
q018.0_s016.0
q018.0_s017.0
q018.0_s019.0
q018.0_s033.0
q018.0_s040.0
q018.0_s042.0
q018.0_s043.0
q018.0_s044.0
q018.0_s045.0
q018.0_s046.0
q018.0_s047.0
q019.0_s003.0
q019.0_s004.0
q019.0_s005.0
q019.0_s009.0
q019.0_s011.0
q019.0_s012.0
q019.0_s013.0
q019.0_s014.0
q019.0_s017.0
q019.0_s018.0
q019.0_s030.0
q019.0_s031.0
q019.0_s032.0
q019.0_s033.0
q019.0_s034.0
q019.0_s035.0
q019.0_s037.0
q020.4_s009.0
q020.4_s010.0
q020.4_s013.0
q020.4_s014.0
q020.4_s017.0
q020.4_s025.0
q020.4_s026.0
q020.4_s027.0
q020.4_s029.0
q020.4_s030.0
q020.4_s032.0
q020.4_s033.0
q020.4_s039.0
q020.4_s041.0
q020.4_s042.0
q020.4_s043.0
q020.4_s044.0
q020.4_s045.0
q020.4_s047.0
q020.4_s054.0
q020.4_s055.0
q020.4_s056.0
q020.4_s057.0
q020.4_s058.0
q020.4_s059.0
q020.4_s064.0
q020.4_s065.0
q020.4_s066.0
q020.4_s067.0
q020.4_s069.0
q020.4_s070.0
q020.4_s072.0
q020.4_s073.0
q020.4_s074.0
q020.4_s075.0
q020.4_s076.0
q020.4_s078.0
q020.4_s079.0
q020.4_s080.0
q020.4_s081.0
q020.4_s082.0
q020.4_s083.0
q020.4_s084.0
q020.4_s086.0
q020.4_s087.0
q020.4_s089.0
q020.4_s090.0
q020.4_s091.0
q020.4_s092.0
q020.4_s093.0
q020.4_s094.0
q020.4_s097.0
q020.4_s098.0
q020.4_s099.0
q020.4_s100.0
q020.4_s101.0
q020.4_s104.0
q020.4_s105.0
q020.4_s110.0
q020.4_s112.0
q020.4_s113.0
q020.4_s114.0
q020.4_s115.0
q020.4_s116.0
q020.4_s117.0
q020.4_s118.0
q020.4_s119.0
q021.0_s017.0
q021.0_s020.0
q021.0_s021.0
q021.0_s026.0
q021.0_s047.0
q021.0_s052.0
q021.0_s053.0
q021.0_s054.0
q022.0_s001.0
q022.0_s002.0
q022.0_s003.0
q022.0_s004.0
q022.0_s005.0
q022.0_s008.0
q022.0_s009.0
q022.0_s011.0
q022.0_s012.0
q022.0_s013.0
q022.0_s014.0
q022.0_s015.0
q022.0_s016.0
q022.0_s017.0
q022.0_s018.0
q022.0_s019.0
q022.0_s020.0
q022.0_s022.0
q022.0_s024.0
q022.0_s025.0
q022.0_s026.0
q022.0_s028.0
q022.0_s029.0
q022.0_s030.0
q022.0_s031.0
q022.0_s032.0
q022.0_s033.0
q022.0_s034.0
q022.0_s035.0
q022.0_s036.0
q022.0_s038.0
q022.0_s039.0
q022.0_s040.0
q022.0_s041.0
q022.0_s042.0
q022.0_s043.0"""


REMOVED = """q001.0_s029.0
q001.0_s033.0
q001.0_s034.0
q001.0_s035.0
q004.0_s029.0
q010.0_s003.0
q010.0_s004.0
q010.0_s007.0
q011.0_s015.0
q013.0_s008.0
q013.0_s009.0
q013.0_s017.0
q013.0_s019.0
q013.0_s020.0
q013.0_s026.0
q017.0_s025.0
q017.0_s026.0
q017.0_s031.0
q017.0_s032.0
q017.0_s038.0
q017.0_s043.0
q018.0_s018.0
q019.0_s036.0
q019.0_s038.0
q020.4_s015.0
q020.4_s016.0
q020.4_s018.0
q020.4_s019.0
q020.4_s020.0
q020.4_s021.0
q020.4_s022.0
q020.4_s023.0
q020.4_s024.0
q020.4_s035.0
q020.4_s036.0
q020.4_s037.0
q020.4_s040.0
q020.4_s062.0
q020.4_s063.0
q020.4_s068.0
q020.4_s071.0
q020.4_s077.0
q020.4_s085.0
q020.4_s088.0
q020.4_s096.0
q020.4_s102.0
q020.4_s103.0
q020.4_s106.0
q020.4_s107.0
q020.4_s108.0
q020.4_s109.0
q020.4_s111.0
q021.0_s018.0
q021.0_s025.0
q022.0_s010.0
q022.0_s027.0
x001.0_s002.0"""


SEQS = ['q001.0',
        'q003.0',
        'q004.0',
        'q010.0',
        'q011.0',
        'q013.0',
        'q015.5',
        'q017.0',
        'q018.0',
        'q019.0',
        'q020.4',
        'q021.0',
        'q022.0']

from qshot.sql.model import Sequence
seqs = Sequence.find(Sequence.projectname=='hakkebakke',
                     Sequence.code.in_(SEQS),
                     joinedload=['shots'])
for q in seqs:
	print '-'*80
	print q
	shots = [s for s in q.shots if not s.retired and s.status!='omt']
	shots = sorted(shots, key=lambda s: s.cut_in)
	if not shots[0].cut_in==86400:
		print 'FUCKFACE', q, shots[0], shots[0].cut_in
	else:
		for s in shots:
			if not s.cut_in >= 86400:
				print 'WRONG NUMBERS', s, s.cut_in
			else:
				print s.cut_in, s.cut_in - 86400
				s.edit_in  = s.edit_in - 86400
				s.edit_out = s.edit_out - 86400
				s.cut_in   = s.cut_in - 86400
				s.cut_out  = s.cut_out - 86400
s.commit()