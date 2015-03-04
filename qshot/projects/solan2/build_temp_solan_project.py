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

from qshot.sql.model_sqlite import Project, Sequence, Shot, Version, set_sqlite_session
set_sqlite_session()
Project

PROJECT = Project('solan_temp', technique='Stop Motion')
PROJECT.add_to_session()
SEQ = Sequence('q001.0', project=PROJECT)




def get_paths(seqname,
              animatic_name = '',
              version_number = 1,
              audio_version_number = 1):

	paths = {}
	paths['root']      = 'C:/QVISTEN/solan2/'

	# edl - eg C:/QVISTEN/solan2/editorial/publish/edl/q082.0_v001.edl
	paths['edl']       = "editorial/publish/edl/%s_v%03d.edl" % (seqname, version_number)
	if not Path(paths['edl']).exists():
		paths['root'] + "editorial/publish/edl/%s.edl" % (seqname)

	# audio - eg C:/QVISTEN/solan2/editorial/sequences/q082.0/audio/q082.0_v002.wav
	paths['audio']     = ("editorial/sequences/{seqname}/"
		                  "audio/{seqname}_v{audio_version_number:03d}.wav").format(**locals())

	# imseq_path - C:/QVISTEN/solan2/editorial/animatic/q082.0/q082.0_%04d.%s
	paths['imseq_path'] = paths['root']+"editorial/animatic/{0}/{0}_%04d.%s".format(seqname)

	# C:/QVISTEN/solan2/editorial/animatic/{seqname}/v{version_number:03d}/{shotname}/{shotname}_animatic5.%05d.%s
	imq = ("editorial/animatic/{seqname}/{shotname}/"
	       "v{version_number:03d}/{shotname}ANIMATIC_NAME_v{version_number:03d}.%05d.%s")
	paths['imseq_dest'] = imq.replace('ANIMATIC_NAME',
	                                  '_'+animatic_name if animatic_name else '')


	# printing
	def exists(k, v):
		if k=='root':
			return Path(v).exists()
		else:
			return Path(v).parent.exists()
	for k, v in paths.items():
		if k != 'imseq_dest':
			print '%s%s - (exists: %s)' % (k.ljust(16,'.'), v,
						                   (Path(v).exists() if k in ('root','edl','audio')\
						                    else Path(v).parent.exists()))
		else:
			print '%s%s' % (k.ljust(16,'.'), v)
	return paths


def create_animatic_versions(projectname, seqname,
                             animatic_name = 'animatic',
                             version_number = 1,
                             replace_audio = True,
                             audio_version_number = 1,
                             create_versions = True,
                             move_to_subfolders = True):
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

	if move_to_subfolders:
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


def _copy_footage(i, seqname, shotname, version_number, paths):
	source = Path(paths['imseq_path'] % (i, 'jpg'))
	dest = paths['root'] + paths['imseq_dest'].format(**locals())
	dest_path =  dest % (i, 'jpg')
	#print source,'\n',dest

	if not Path(dest_path).exists():
		if source.exists():
			print '   ',source
			print ' ->',dest_path
			source.copy(dest_path, errors='warn')
		else:
			source = source.replace('0_0','0_')
			if source.exists():
				print '   ',source
				print ' ->',dest_path
				source.copy(dest_path)
			else:
				source
	return dest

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

def create_version(shot, animatic_name, version_number, paths):
	name = '%s_%s_v%03d' % (shot.code, animatic_name, version_number)
	imseq_dest = paths['imseq_dest'].format(shotname = shot.code,
	                                        seqname = shot.seqname,
	                                        version_number = version_number)

	version_args = dict(code = name,
		                name = name,
		                layer = 'main',
		                master        = True,
		                source_in     = shot.edit_in,
		                source_out    = shot.edit_out-1,
		                length        = shot.cut_duration,
		                _filetypes    = 'jpg',
		                oldest        = dt.datetime.now(),
		                newest        = dt.datetime.now(),
		                path_root     = paths['root'],
		                path_base     = imseq_dest,
		                step          = 'animatic',
		                shot          = shot,
		                sequence      = shot.sequence,
		                project       = shot.project,
		                audio         = 'C:/qvisten/solan2/editorial/sequences/q082.0/audio/q082.0_v002.wav',
		                audio_offset = shot.edit_in
		                )
	VERSION = Version(**version_args)
	VERSION.add_to_session()
	print VERSION
	return VERSION



if __name__=='__main__':
	create_animatic_versions(projectname='solan2',
		                     seqname='q082.0',
		                     animatic_name = 'animatic5',
		                     version_number = 2,
		                     audio_version_number = 2,
	                         replace_audio = True,
	                         move_to_subfolders = False,
	                         create_versions = True)