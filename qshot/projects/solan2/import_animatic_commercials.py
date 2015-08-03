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

from qshot import Path
import datetime as dt
from random import randint
from qshot.lib.edl.EDL import EditList
from qshot.sql.helpers import execute

from qshot.sql.model import Project, Sequence, Shot, Version
OVERWRITE_MOV = True

# C:\qvisten\solan2\editorial\animatic\animatic4\q162.7\q162.7.0_v001.mov

##def get_paths(seqname,
##              animatic_name = '',
##              version_number = 1,
##              audio_version_number = 1):
##
##	paths = {}
##	paths['root']      = 'C:/QVISTEN/solan2/'
##
##	# edl - eg C:/QVISTEN/solan2/editorial/publish/edl/q082.0_v001.edl
##	paths['edl']       = "editorial/publish/edl/%s_v%03d.edl" % (seqname, version_number)
##	if not Path(paths['edl']).exists():
##		paths['root'] + "editorial/publish/edl/%s.edl" % (seqname)
##
##	# audio - eg C:/QVISTEN/solan2/editorial/sequences/q082.0/audio/q082.0_v002.wav
##	paths['audio']     = ("editorial/sequences/{seqname}/"
##	                      "audio/{seqname}_v{audio_version_number:03d}.wav").format(**locals())
##
##	# imseq_path - C:/QVISTEN/solan2/editorial/animatic/q082.0/q082.0_%04d.%s
##	paths['imseq_path'] = paths['root']+"editorial/animatic/{0}/{0}_%04d.%s".format(seqname)
##
##	# C:/QVISTEN/solan2/editorial/animatic/{seqname}/v{version_number:03d}/{shotname}/{shotname}_animatic5.%05d.%s
##	imq = ("editorial/animatic/{seqname}/{shotname}/"
##	       "v{version_number:03d}/{shotname}ANIMATIC_NAME_v{version_number:03d}.%05d.%s")
##	paths['imseq_dest'] = imq.replace('ANIMATIC_NAME',
##	                                  '_'+animatic_name if animatic_name else '')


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
              animatic_name = '',
              version_number = 1,
              get_template = False):

	paths = {}
	paths['seqname'] = seqname
	paths['version_number'] = version_number
	paths['version_name'] = 'v{0:03d}'.format(version_number)
	paths['root']      = 'C:/QVISTEN/solan2'
	paths['seq']       = '{root}/editorial/sequences/{seqname}'

	# edl - eg C:/QVISTEN/solan2/editorial/publish/edl/q082.0_v001.edl
	paths['edl']       = "{seq}/publish/{seqname}_{version_name}.edl"

	# audio - eg C:/QVISTEN/solan2/editorial/sequences/q082.0/audio/q082.0_v002.wav
	paths['audio']     = "{seq}/audio/{seqname}_{version_name}.wav"

	# imseq_path - C:/QVISTEN/solan2/editorial/animatic/q082.0/q082.0_%04d.%s
	#paths['imseq_path'] = paths['root']+"editorial/animatic/{0}/{0}_%04d.%s".format(seqname)
	paths['animatic_imseq_dir']= '{root}/editorial/animatic/{seqname}'
	paths['imseq_path']= '{animatic_imseq_dir}/{seqname}_%04d.%s'

	# C:/QVISTEN/solan2/editorial/animatic/{seqname}/{version_name}/SHOT/SHOT_animatic5.%05d.%s
	# ??? "{version_name}
	imq = ("{seq}/animatic/SHOT/{version_name}/SHOTANIMATIC_NAME_{version_name}.%05d.%s")
	paths['imseq_dest'] = imq.replace('ANIMATIC_NAME',
	                                  '_'+animatic_name if animatic_name else '')

	path_template = paths
	paths = expand_paths(paths)
	for k, v in paths.items():
		if k != 'imseq_dest':
			if k not in ('version_number', 'seqname'):
				path = paths[k] = Path(v.format(**paths))
				print '{key}{path} - (exists: {exists})'.format(key=k.ljust(20,'.'),
					                                             path=path,
					                                             exists=(path.exists() if k in ('root','edl','audio')\
					                                                     else path.parent.exists()))

	if get_template:
		return path_template
	return paths
#if __name__=='__main__':
#	get_paths('q301.0')


class ImportSequence(object):
	def __init__(self, project,
	             seqname,
	             animatic_name = '',
	             version_number = 1,

	             #move_to_shotfolders = True,
	             sequence_record = None,
	             shot_records = None,

	             #create = True,
	             #DO_FOOTAGE = True,
	             #replace_audio = True, # HRE3UEUJ
	             #auto_name_shots = False,
	             get_paths_function = get_paths):
		self.args = locals().copy()
		for k in ('self','project','get_paths_function'):
			del(self.args[k])

		self.new_shots = []
		self.all_shots = []

		self.get_paths = get_paths_function

		self.project = project
		self.paths = get_paths_function(project.code, seqname, animatic_name, version_number)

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

		self.cuts = EditList(self.paths['edl'])


	def main(self,
	         move_to_shotfolders=True,
	         overwrite_data = False,
	         auto_name_shots = False,
	         ):
		if auto_name_shots:
			self.set_shotnames()
		else:
			self._fix_existing_names()

		VERSIONS = []
		all_shots = []

		if move_to_shotfolders:
			self.move_to_shotfolders()
		else:
			raise NotImplementedError('move_to_shotfolders is False')

		for i, cut in enumerate(self.cuts):
			self.create_or_update_shot(cut)

##			if 'animatic35' in cut.clip_name:
##				# matching shot in 35
##				source = A3_SHOTS.get(code)
##				if source:
##					SHOT.sm_anm_source = source.sm_anm_source
##					copy_breakdown_data(source, SHOT)
##			else:
##				SHOT.sm_anm_source = 4

		#if new_shots or overwrite_data:
		Project.commit()
		import qshot.gui.thumbnail.filmstrip as filmstrip

		submit_shots = []
		for s in all_shots:
			if not s._thumbnail :
				filmstrip.do_filmstrip_lalala('solan2_animatic4', True, s.versions, True)
			mov = Path('N:/solan2_animatic4/editorial/sequences/%s/shots/animatic/%s_animatic4.mov' % (seqname,s.code))
			if not mov.exists() or OVERWRITE_MOV:
				submit_shots.append({
					'audio_offset_frames': s.audio_offset,
					'audio':          s.audio,
					'cut_in':         s.cut_in,
					'cut_out':        s.cut_out,
					'edit_out':       s.edit_out,
					'cut_out':        s.cut_out,
					'image_sequence': s.versions[0].pathXX(),
					'output_dir':     'N:/solan2_animatic4/editorial/sequences/%s/shots/animatic' % seqname,
					'output_name':    '%s_animatic4.mov' % s.code})

		if submit_shots:
			EXPORT_ARGS = {
				'individual_files': True,
				'rv_max_height':    720,
				'rv_max_width':     1280,
				'rv_outfps':        24,
				'rv_outgamma':      0.8,
				'rv_quality':       0.9,
				'rv_rthreads':      6,
				'sequence_filename':'',
				'sequence_path':    '',
				'shots':            submit_shots}

			from qshot.apps.export_movie.export import ExportMovies

			ex = ExportMovies(**EXPORT_ARGS)
			ex.submit()

	def set_shotnames(self):
		names = []
		for i, cut in enumerate(self.cuts):
			num = i + 1
			seqname = self.sequence.code
			cut.CODE = '{seqname}_s{num:03d}.0'.format(**locals())
			names.append(cut.CODE)
		return names

	def _fix_existing_names(self):
		existing_names = {}
		for cut in self.cuts:
			code = cut.clip_name[:13]
			cut.CODE = code
			if code=='ERROR':
				return
			if code in existing_names:
				raise Exception('hey schackelakka')
				if 'a' not in existing_names[code].CODE:
					existing_names[code].CODE = code+'a'
				letters = list('bcdefghijhklmnopqrstuvwzyz')
				for x in list('bcdefghijhklmnopqrstuvwzyz'):
					if letters and code+x not in existing_names:
						cut.CODE = code+x
						letters = None
			existing_names[cut.CODE] = cut

	def move_to_shotfolders(self):
		for i, cut in enumerate(self.cuts):
			for framenum in range(cut.edit_in.frame, cut.edit_out.frame):
				dest = _copy_footage(self.paths, cut.CODE, framenum)

	def create_or_update_shot(self, cut):
		code = cut.CODE#clip_name[:13]
		print code, cut.edit_in.frame, cut.edit_out.frame

		SHOT = self.shots.get(code)
		if SHOT:
			if overwrite_data:
				SHOT.cut_in =   cut.edit_in.frame
				SHOT.cut_out =  cut.edit_out.frame-1
				SHOT.edit_in =  cut.edit_in.frame
				SHOT.edit_out = cut.edit_out.frame-1
				SHOT.audio =    paths['audio']
				SHOT.audio_offset = cut.edit_in.frame

			self.all_shots.append(SHOT)
		else:
			SHOT = create_shot(cut, project, sequence, code, paths['audio'])
			self.new_shots.append(SHOT)
			self.all_shots.append(SHOT)

		new_version = create_version(shot, cut, self.paths)




def _copy_footage(paths, shotname, framenum):
	# animatic shots frames are renamed but NOT renumbered!
	source = Path(paths['imseq_path'] % (framenum, 'jpg'))
	dest =  Path(paths['imseq_dest'] % (framenum, 'jpg'))
	dest = dest.replace('SHOT', shotname)
	if not source.exists():
		source = source.replace('0_0','0_')
	if not source.exists() and not dest.exists():
		raise OSError(str(source))

	if not dest.exists():
		source.copy(dest, errors='warn')
	return dest

def create_version(shot, cut, paths):
	version_args = dict(code = '%s_animatic_v001' % (cut.CODE, version_name),
	                    name = 'sviskeBOING',
	                    layer = 'main',
	                    #age_difference= 0,
	                    #days          = 0,
	                    master        = True,
	                    source_in     = cut.edit_in.frame,
	                    source_out    = cut.edit_out.frame-1,
	                    length        = cut.edit_length,
	                    #equal_length  = None,
	                    #_errors       = v.errors,
	                    _filetypes    = 'jpg',
	                    oldest        = dt.datetime.now(),
	                    newest        = dt.datetime.now(),
	                    #missing_frameranges = v.missing_frameranges,
	                    path_root     = path_root,
	                    path_base     = dest,
	                    #size          = v.size,
	                    step          = 'animatic',
	                    #type          = v.type
	                    shot          = shot,
	                    sequence      = shot.sequence,
	                    project       = shot.sequence,
	                    audio         = audio_path,
	                    audio_offset = cut.edit_in.frame
	                    )
	VERSION = Version(**version_args)
	VERSION.add_to_session()










def create_animatic_versions(projectname, seqname,
                             animatic_name = 'animatic',
                             version_number = 1,
                             replace_audio = True,
                             audio_version_number = 1,
                             create_versions = True,
                             move_to_shotfolders = True):
	# TODO: assert that version doesnt exist
	# Get the required paths from the path template system
	paths = get_paths(seqname,
	                  animatic_name = animatic_name,
		              version_number = version_number,
		              audio_version_number = audio_version_number)

	# Fetch shots from db
	shots = Shot.find(Shot.projectname==projectname,
	                  Shot.seqname==seqname,
	                  joinedload=['versions', 'sequence'])

	if move_to_shotfolders:
		for i, shot in enumerate(shots):
			# Move imseqs from animatic/sequence to shot subfolder
			for i in range(shot.edit_in, shot.edit_out+1):
				dest = _copy_footage(i, seqname, shot.code,
					                 version_number, paths)

	# update shot audio
	if replace_audio:
		for shot in shots:
			shot.audio = r'C:/qvisten/solan2/editorial/sequences/q082.0/audio/q082.0_v002.wav'
			#shot.audio_offset = shot.edit_in

	if create_versions:
		for shot in shots:
			create_version(shot, animatic_name, version_number, paths)
		Version.commit()


##		EXPORT_ARGS = {
##			 'individual_files': True,
##			 'rv_max_height':    720,
##			 'rv_max_width':     1280,
##			 'rv_outfps':        24,
##			 'rv_outgamma':      0.8,
##			 'rv_quality':       0.9,
##			 'rv_rthreads':      6,
##			 'sequence_filename':'',
##			 'sequence_path':    '',
##			 'shots':            submit_shots
##		}
##
##		from qshot.apps.export_movie.export import ExportMovies
##
##		ex = ExportMovies(**EXPORT_ARGS)
##		ex.submit()

##def create_version(shot, animatic_name, version_number, paths):
##	name = '%s_%s_v%03d' % (shot.code, animatic_name, version_number)
##	imseq_dest = paths['imseq_dest'].format(shotname = shot.code,
##	                                        seqname = shot.seqname,
##	                                        version_number = version_number)
##
##	version_args = dict(code = name,
##		                name = name,
##		                layer = 'main',
##		                master        = True,
##		                source_in     = shot.edit_in,
##		                source_out    = shot.edit_out-1,
##		                length        = shot.cut_duration,
##		                _filetypes    = 'jpg',
##		                oldest        = dt.datetime.now(),
##		                newest        = dt.datetime.now(),
##		                path_root     = paths['root'],
##		                path_base     = imseq_dest,
##		                step          = 'animatic',
##		                shot          = shot,
##		                sequence      = shot.sequence,
##		                project       = shot.project,
##		                audio         = 'C:/qvisten/solan2/editorial/sequences/q082.0/audio/q082.0_v002.wav',
##		                audio_offset = shot.edit_in
##		                )
##	VERSION = Version(**version_args)
##	VERSION.add_to_session()
##	print VERSION
##	return VERSION



if __name__=='__main__':
	project = Project.find_one(Project.code=='solan2')
	importer = ImportSequence(project, 'q301.0',
	                          animatic_name = '',
	                          version_number = 1)
	importer.main(move_to_shotfolders=False,
	              auto_name_shots=True)
	importer