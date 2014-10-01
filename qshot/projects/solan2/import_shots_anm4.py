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


PROJECT = Project.find_one(Project.code=='solan2_animatic4')

A3_SHOTS = Shot.find(Shot.projectname=='solan2_animatic35')
A3_SHOTS = dict((s.code, s) for s in A3_SHOTS)

A4_SHOTS = Shot.find(Shot.projectname=='solan2_animatic4')
A4_SHOTS = dict((s.code, s) for s in A4_SHOTS)

OVERWRITE_MOV = True

def get_paths(seqname, version_name='v001'):
	seqname   = seqname
	version_name   = version_name

	paths = {}
	paths['edl']       = "N:/solan2_animatic4/editorial/publish/edl/%s_%s.edl" % (seqname, version_name)
	paths['root']      = 'N:/solan2_animatic4'
	paths['imseq_path']= "editorial/animatic/{0}/{0}_%04d.%s".format(seqname)
	paths['imseq_dest']= "editorial/animatic/{seqname}/{code}/{code}.%05d.%s"
	#IMSEQ_FILE= 'q015.0_0000.jpg'
	paths['audio']     = "N:/solan2_animatic4/editorial/sequences/%s/audio/%s_%s.wav" % (seqname, seqname, 'v001')

	missing = []
	if not Path(paths['edl']).exists() \
	   and not Path(paths['edl'].replace('_v001','')).exists():
		missing.append(paths['edl'])
	if not Path(paths['root'], paths['imseq_path'] % (1,'jpg')).exists():
		paths['imseq_path'] = paths['imseq_path'].replace('04d', '03d')
		if not Path(paths['root'], paths['imseq_path'] % (1,'jpg')).exists():
			missing.append(paths['root']+'/'+paths['imseq_path'])
	if not Path(paths['audio']).exists():
		missing.append(paths['audio'])
	if missing:
		print 'MISSING:'
		print '\n'.join(missing)
		return False
		#raise OSError('missing files')


def import_sequence(seqname, version_name='v001', create=True,
                    DO_FOOTAGE=True, overwrite_data=False):
	paths = {}
	paths['edl']        = "N:/solan2_animatic4/editorial/publish/edl/%s_%s.edl" % (seqname, version_name)
	if not Path(paths['edl']).exists():
		paths['edl']    = "N:/solan2_animatic4/editorial/publish/edl/%s.edl" % (seqname)
	paths['root']       = 'N:/solan2_animatic4'
	paths['imseq_path'] = "editorial/animatic/{0}/{0}_%04d.%s".format(seqname)
	paths['imseq_dest'] = "editorial/animatic/{seqname}/{code}/{code}.%05d.%s"
	paths['audio']     = "N:/solan2_animatic4/editorial/sequences/%s/audio/%s_%s.wav" % (seqname, seqname, 'v001')

	sequences = Sequence.find(Sequence.project==PROJECT,
		                      Sequence.code==seqname)
	if sequences:
		sequence = sequences[0]
	else:
		sequence = Sequence(code=seqname, project=PROJECT)
		sequence.add_to_session()
	del(sequences)

	cuts = EditList(paths['edl'])

	existing_names = {}
	for cut in cuts:
		code = cut.clip_name[:13]
		cut.CODE = code
		if code=='ERROR':
			return
		if code in existing_names:
			if 'a' not in existing_names[code].CODE:
				existing_names[code].CODE = code+'a'
			letters = list('bcdefghijhklmnopqrstuvwzyz')
			for x in list('bcdefghijhklmnopqrstuvwzyz'):
				if letters and code+x not in existing_names:
					cut.CODE = code+x
					letters = None
		existing_names[cut.CODE] = cut


	VERSIONS = []
	new_shots = []
	all_shots = []
	#cuts = cuts[3],
	for i, cut in enumerate(cuts):
		code = cut.CODE#clip_name[:13]
		print code, cut.edit_in.frame, cut.edit_out.frame

		#if CREATE_SHOT:
		for i in range(cut.edit_in.frame, cut.edit_out.frame):
			dest = _copy_footage(i, paths, code, seqname)

		SHOT = A4_SHOTS.get(code)
		if SHOT:
			if overwrite_data:
				SHOT.cut_in =   cut.edit_in.frame
				SHOT.cut_out =  cut.edit_out.frame-1
				SHOT.edit_in =  cut.edit_in.frame
				SHOT.edit_out = cut.edit_out.frame-1
				SHOT.audio =    paths['audio']
				SHOT.audio_offset = cut.edit_in.frame

			all_shots.append(SHOT)
			continue


		SHOT = create_shot(cut, PROJECT, sequence, code, paths['audio'])
		new_shots.append(SHOT)
		all_shots.append(SHOT)
		new_version = create_version(cut, code, SHOT, sequence, dest, PROJECT,
		                             version_name, paths['audio'], paths['root'])

		if 'animatic35' in cut.clip_name:
			# matching shot in 35
			source = A3_SHOTS.get(code)
			if source:
				SHOT.sm_anm_source = source.sm_anm_source
				copy_breakdown_data(source, SHOT)
		else:
			SHOT.sm_anm_source = 4

	if new_shots or overwrite_data:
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


def _copy_footage(i, paths, code, seqname):
	source = Path(paths['root'], paths['imseq_path'] % (i, 'jpg'))
	dest = paths['imseq_dest'].format(seqname=seqname, code=code)
	dest_path =  paths['root'] + '/' + dest % (i, 'jpg')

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


##def copy_fuckshitbang(shotname):
##	shot_3 = A3_SHOTS.get(shotname)
##	shot_4 = A4_SHOTS.get(shotname)
##	if shot_3 and shot_4:
##		copy_breakdown_data(shot_3, shot_4)
##		if shot_3.takes:
##			shot_4.takes = shot_3.takes

if __name__=='__main__':
	existing_seqs = execute("SELECT `seqname` FROM Shot "
	                        "WHERE projectname = 'solan2_animatic4' AND seqname IS NOT NULL "
	                        "GROUP BY seqname ORDER BY seqname")
	existing_seqs2 = execute("SELECT * FROM Sequence WHERE projectname = 'solan2' "
	                         " AND old_name IS NOT NULL AND retired!=1 ORDER BY old_name ")

	existing_seqs = [q['seqname'] for q in existing_seqs] +  [q['old_name'] for q in existing_seqs2]
	edls = Path('N:/solan2_animatic4/editorial/publish/edl/').files('*.edl')
	all_seqs = [edl.stem.split('_')[0] for edl in edls]
	new_seqs = [q for q in all_seqs if q not in existing_seqs]
	print new_seqs


	for seq in new_seqs:
		if seq in ('q020.0','q026.0','q082.0','q083.0'):
			continue
		print seq
		get_paths(seq)
		#import_sequence(seq, overwrite_data=True)
	if not new_seqs:
		raw_input('Press any key to continue')
		sys.exit(0)

	seq

	for seq in new_seqs:
		if seq in ('q020.0','q026.0','q082.0','q083.0'):
			continue
		print seq
		import_sequence(seq, overwrite_data=True)

##seqs = Sequence.find(Sequence.projectname=='solan2_animatic4', joinedload=['shots'])
##for q in seqs:
##	if not q.shots:
##		print q
##		q.retired = True
##Sequence.commit()

"""
q026.0
q043.0
q044.0
q051.0
q059.0
q060.0
q065.0
q066.0
q068.0
q070.0
q072.0
q074.0
q075.0
q076.0
q077.0
q078.0
q080.0
q096.7
q097.0
q097.5
q097.7
q097.8
q097.9
q098.0
q106.0
q117.0
q118.0
q119.0
q122.0
q123.0
q124.0
q141.5
q153.0
q154.0
q155.0
q157.0
"""
