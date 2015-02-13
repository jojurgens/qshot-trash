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

def get_paths(seqname,
              animatic_name = '',
              version_number = 1,
              audio_version_number = 1):
	_animatic_name = '_'+animatic_name if animatic_name else ''

	paths = {}
	paths['root']      = 'C:/QVISTEN/solan2/'
	paths['edl']       = paths['root']+"editorial/publish/edl/%s_v%03d.edl" % (seqname, version_number)
	paths['imseq_path']= paths['root']+"editorial/animatic/{0}/{0}_%04d.%s".format(seqname)
	paths['imseq_dest']= paths['root']+"editorial/animatic/{seqname}/v{version_number:03d}/{code}/{code}{_animatic_name}.%05d.%s"
	paths['audio']     = (paths['root']+"editorial/sequences/{seqname}/"
	                      "audio/{seqname}_{audio_version_number:03d}.wav").format(**locals())
	if not Path(paths['edl']).exists():
		paths['root'] + "editorial/publish/edl/%s.edl" % (seqname)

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
                             version_number=1,
                             replace_audio = True,
                             audio_version_number=1):
	# TODO: assert that version doesnt exist
	# Get the required paths from the path template system
	paths = get_paths(seqname,
	                  version_number=version_number,
	                  audio_version_number=audio_version_number)

	# Fetch shots from db
	shots = Shot.find_by(projectname=projectname, seqname=seqname)

	for i, shot in enumerate(shots):
		# Move imseqs from animatic/sequence to shot subfolder
		for i in range(shot.edit_in, shot.edit_out+1):
			dest = _copy_footage(i, seqname, shot.code, paths)

		# update shot audio
		if replace_audio:
			SHOT.audio = paths['audio']


		if SHOT:
			if overwrite_data:
				SHOT.values_in =   values.edit_in.frame
				SHOT.values_out =  values.edit_out.frame-1
				SHOT.edit_in =  values.edit_in.frame
				SHOT.edit_out = values.edit_out.frame-1
				SHOT.audio =    paths['audio']
				SHOT.audio_offset = values.edit_in.frame

			all_shots.append(SHOT)
			continue


def _copy_footage(i, seqname, shotname, version_number, paths):
	source = Path(paths['imseq_path'] % (i, 'jpg'))
	dest = paths['imseq_dest'].format(seqname=seqname, code=shotname)
	dest_path =  dest % (i, 'jpg')

	if not Path(dest_path).exists():
		if source.exists():
			source.copy(dest_path, errors='warn')
		else:
			source = source.replace('0_0','0_')
			if source.exists():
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

def create_version(cut, code, SHOT, sequence, dest, PROJECT, version_name, audio_path, path_root):
	version_args = dict(code = '%s_animatic35_%s' % (code, version_name),
		                name = version_name,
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
		                shot          = SHOT,
		                sequence      = sequence,
		                project       = PROJECT,
		                audio         = audio_path,
		                audio_offset = cut.edit_in.frame
		                )
	VERSION = Version(**version_args)
	VERSION.add_to_session()

def create_shot(cut, project, sequence, code, audio):
	shot_args = {
	   'code':     code,
	   'project':  project,
	   'sequence': sequence,
	   'cut_in':   cut.edit_in.frame,
	   'cut_out':  cut.edit_out.frame-1,
	   'edit_in':  cut.edit_in.frame,
	   'edit_out': cut.edit_out.frame-1,
	   'audio':    audio,
	   'audio_offset': cut.edit_in.frame
	}
	SHOT = Shot(**shot_args)
	SHOT.add_to_session()
	return SHOT


def copy_breakdown_data(source, dest):
	keys, skip = [],[]
	keys = sorted([k for k in source.columns() if k.startswith('sm_') or k.startswith('vfx_')])
	skip = sorted([k for k in source.columns() if not k.startswith('sm_') and not k.startswith('vfx_')])
	keys.extend(['title','time_of_day','location','has_dialogue'])
	for k in keys:
		if k in ('sm_breakdown_status', 'sm_match', 'sm_anm_cuts'):
			continue
		#print k, getattr(source, k)
		setattr(dest, k, getattr(source, k))


if __name__=='__main__':
	create_animatic_versions(projectname='solan2',
	                seqname='q082.0',
	                animatic_name = 'animatic5',
	                version_number = 1,
	                audio_version_number = 2)