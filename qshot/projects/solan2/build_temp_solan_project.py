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
import qshot.gui.thumbnail.filmstrip as filmstrip

from qshot.sql.model import Project, Sequence, Shot, Version
P,Q,S,V = Project, Sequence, Shot, Version

SOURCE_FILETYPE = 'jpg'
DEST_FILETYPE = 'jpeg'

def get_paths():

	paths = {}
	paths['root']      = 'C:/QVISTEN/solan2/'

##	# edl - eg C:/QVISTEN/solan2/editorial/publish/edl/q082.0_v001.edl
##	paths['edl']       = "editorial/publish/edl/%s_v%03d.edl" % (seqname, version_number)
##	if not Path(paths['edl']).exists():
##		paths['root'] + "editorial/publish/edl/%s.edl" % (seqname)

	paths['edl']   = "c:/qvisten/solan2/editorial/publish/edl_movie/2015_03_04_Solan2_maipo-redit/2015_03_04_Solan2_onlyAnimaticAndNewShots.edl"
	paths['audio'] = "c:/qvisten/solan2/editorial/publish/edl_movie/2015_03_04_Solan2_maipo-redit/2015_03_04_Solan2_mainEdit.wav"

	paths['imseq_path'] = "c:/qvisten/solan2/editorial/publish/edl_movie/2015_03_04_Solan2_maipo-redit/jpeg/2015_03_04_Solan2_mainEdit%06d.%s"
	paths['imseq_dest'] = "c:/qvisten/solan2/editorial/animatic/animatic6/{shotname}/{shotname}_animatic6.%05d.%s"
	return paths

OFFSET = 86400 # from qshot.lib.edl import t2f; t2f('01:00:00:00')

def create_shots():
	PROJECT = Project.find_by(code='solan_temp')[0]#,name='Solan Temp', technique='Stop Motion')
##	PROJECT.add_to_session()
	SEQ = Sequence.find_by(code='q001.0', project_id=PROJECT.id)[0]
##	SEQ.commit()
	SHOTS = SEQ.shots
	SHOTS = dict((s.code,s) for s in SHOTS)
	paths = get_paths()

	cutlist = EditList(paths['edl'])
	cutlist, happyfuck = map_shots_to_cuts(cutlist)

	for i, s in enumerate(happyfuck):
		#s = happyfuck[s]
		#print i, s['code'], s['frame'], s['timecode']
		if s['code'] in SHOTS:
			shot = SHOTS[s['code']]
		else:
			shot = Shot(s['code'], sequence=SEQ, project=PROJECT)
		shot.cut_in = s['edit_in']
		shot.cut_out = s['edit_out']
		shot.edit_in = s['edit_in']
		shot.edit_out = s['edit_out']
		shot.audio = paths['audio']
		shot.audio_offset = s['edit_in']
	Shot.commit()

def map_shots_to_cuts(cutlist):
	paths = get_paths()
	shotnames = []
	happyfuck = []
	for c in cutlist:
		shotname = c.clip_name[:13]
		if shotname in shotnames:
			print 'DUPE', shotname
		c.code = shotname
		shotnames.append(shotname)
		#happyfuck[shotname] = {
		happyfuck.append({
		    'cut': c,
		    'code': shotname,
		    'cut_in':   c.source_in.frame,
		    'cut_out':  c.source_out.frame-1,
		    'edit_in':  c.edit_in.frame-OFFSET,
		    'edit_out': c.edit_out.frame-OFFSET-1,
		    'timecode': '%s - %s' % (c.edit_in,c.edit_out),
		    'frame': paths['imseq_path'] % (c.edit_in.frame - OFFSET, DEST_FILETYPE)
		})
	return cutlist, happyfuck


def create_animatic_versions(projectname, seqname,
                             shots = None,
                             animatic_name = 'animatic',
                             version_number = 1,
                             replace_audio = True,
                             audio_version_number = 1,
                             create_versions = True,
                             move_to_subfolders = True):
	# TODO: assert that version doesnt exist
	# Get the required paths from the path template system
	paths = get_paths()

	# Fetch shots from db
	shots = shots or Shot.find(S.projectname=='solan_temp',
	                           #S.code=='q003.0_s002.0',
	                           joinedload=['versions', 'sequence'])
##	if move_to_subfolders:
##		for i, shot in enumerate(shots):
##			# Move imseqs from animatic/sequence to shot subfolder
##			for i in range(shot.edit_in, shot.edit_out+1):
##				dest = _copy_footage(i, seqname, shot.code,
##					                 version_number, paths)

	# update shot audio
##	if replace_audio:
##		for shot in shots:
##			shot.audio = paths['audio']
##			shot.audio_offset = shot.edit_in

	if create_versions:
		for i, shot in enumerate(shots):
			if not shot.versions: # assumes only one version!!!
				version = create_version(shot, animatic_name, version_number, paths)
				version.commit()
				filmstrip.do_filmstrip_lalala('solan_temp',
					                  refresh=True,
					                  versions=[version],
					                  print_=True)

def do_thumbnails():
	versions = Version.find_by(projectname='solam_temp')
	import qshot.gui.thumbnail.filmstrip as filmstrip
	filmstrip.do_filmstrip_lalala('solan_temp',
	                              refresh=True,
	                              versions=versions,
	                              print_=True)

def _copy_footage(i, seqname, shotname, version_number, paths):
	source = Path(paths['imseq_path'] % (i, SOURCE_FILETYPE))
	dest = paths['imseq_dest'].format(**locals()) % (i, DEST_FILETYPE)
	#print source,'\n',dest

	if not Path(dest).exists():
		if source.exists():
			print '   ',source
			print ' ->',dest
			source.copy(dest, errors='warn')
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
		                _filetypes    = DEST_FILETYPE,
		                oldest        = dt.datetime.now(),
		                newest        = dt.datetime.now(),
		                path_root     = paths['root'],
		                path_base     = imseq_dest,
		                step          = 'animatic',
		                shot          = shot,
		                sequence      = shot.sequence,
		                project       = shot.project,
		                audio         = paths['audio'],
		                audio_offset = shot.edit_in
		                )
	VERSION = Version(**version_args)
	VERSION.add_to_session()
	print VERSION
	return VERSION



##if __name__=='__main__':
##	create_shots()
####	create_animatic_versions(projectname = 'solan_temp',
####		                     seqname = 'q001.0',
####		                     animatic_name = 'animatic6',
####	                         replace_audio = True,
####	                         move_to_subfolders = True,
####	                         create_versions = True)
####	#do_thumbnails()
"""
so2 = Shot.find_by(projectname='solan2')
so6 = Shot.find_by(projectname='solan_temp')

so2 =  dict((s.code,s) for s in so2)

for s in so6:
	if s.code not in so2.keys():
		s.title = 'NEW SHOT'
	else:
		difference = s.cut_duration - so2[s.code].cut_duration
		if difference > 0:
			s.title = 'old/new: %i/%i' % (so2[s.code].cut_duration, s.cut_duration)
			s.description = ('+' * difference)
			print s.code, s.title, s.description
		elif difference < 0:
			s.title = 'old/new: %i/%i' % (so2[s.code].cut_duration, s.cut_duration)
			difference *= -1
			s.description = '-' * difference
			print s.code, s.title, s.description
		else:
			s.title = ''
			s.description = ''
##
##
Shot.commit()
"""
