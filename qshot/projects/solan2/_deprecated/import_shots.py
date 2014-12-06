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

def get_paths(seqname, version_name='v001'):
	SEQNAME   = seqname
	VERSION_NAME   = version_name
	STEP = 'animatic2'
	EDL       = "N:/solan2/editorial/publish/edl/%s_%s.edl" % (SEQNAME, VERSION_NAME)
	ROOT      = 'N:/solan2'
	IMSEQ_PATH= "editorial/animatic/{0}/{1}/{1}_%04d.%s".format(STEP, SEQNAME)
	IMSEQ_DEST= "editorial/animatic/{step}/{seqname}/{code}/{code}.%05d.%s"
	#IMSEQ_FILE= 'q015.0_0000.jpg'
	AUDIO     = "N:/solan2/editorial/sequences/%s/audio/%s_%s.wav" % (SEQNAME, SEQNAME, 'v001')

	missing = []
	if not Path(EDL).exists():
		missing.append(EDL)
	if not Path(ROOT, IMSEQ_PATH % (1,'jpg')).exists():
		IMSEQ_PATH = IMSEQ_PATH.replace('04d', '03d')
		if not Path(ROOT, IMSEQ_PATH % (1,'jpg')).exists():
			missing.append(ROOT+'/'+IMSEQ_PATH)
	if not Path(AUDIO).exists():
		missing.append(AUDIO)
	if missing:
		print 'MISSING:'
		print '\n'.join(missing)
		#raise OSError('missing files')

def import_sequence(seqname, version_name='v001', create=True):
	SEQNAME   = seqname#'q163.0'#'q%03d.0' % randint(1, 999)
	VERSION_NAME   = version_name
	STEP = 'animatic2'
	EDL       = "N:/solan2/editorial/publish/edl/%s_%s.edl" % (SEQNAME, VERSION_NAME)
	ROOT      = 'N:/solan2'
	IMSEQ_PATH= "editorial/animatic/{0}/{1}/{1}_%04d.%s".format(STEP, SEQNAME)
	IMSEQ_DEST= "editorial/animatic/{step}/{seqname}/{code}/{code}.%05d.%s"
	#IMSEQ_FILE= 'q015.0_0000.jpg'
	AUDIO     = "N:/solan2/editorial/sequences/%s/audio/%s_%s.wav" % (SEQNAME, SEQNAME, 'v001')

	#execute("DELETE FROM `Version` WHERE projectname='solan2'; DELETE FROM Shot WHERE projectname='solan2';")

	from qshot.sql.model import Project, Sequence, Shot, Version
	PROJECT = Project.find_one(Project.code=='solan2')
	sequences = Sequence.find(Sequence.project==PROJECT,
		                      Sequence.code==SEQNAME)
	if sequences:
		SEQUENCE = sequences[0]
	else:
		SEQUENCE = Sequence(code=SEQNAME, project=PROJECT)
		SEQUENCE.add_to_session()

	cuts = EditList(EDL)
	VERSIONS = []
	SHOTS = []
	for i, c in enumerate(cuts):
		code = '%s_s%03d.0' % (SEQNAME, (i+1))
		print code, c.edit_in.frame, c.edit_out.frame

		for i in range(c.edit_in.frame, c.edit_out.frame):
			source = Path(ROOT, IMSEQ_PATH % (i, 'jpg'))
			dest = IMSEQ_DEST.format(step=STEP, seqname=SEQNAME, code=code)
			dest_path =  ROOT + '/' + dest % (i, 'jpg')

			if source.exists():
				source.rename(dest_path)
			else:
				source = source.replace('0_0','0_')
				if source.exists():
					source.rename(dest_path)
				elif seqname not in (u'q167.0',):
					source

	for i, c in enumerate(cuts):
		code, dest, SHOT = create_shot(SEQNAME, i, IMSEQ_DEST, STEP, c, SEQUENCE, PROJECT, AUDIO, Shot)

		create_version(c, code, SHOT, SEQUENCE, dest, PROJECT, VERSION_NAME, AUDIO, ROOT, Version)
		#shot['version'] = version_args
		SHOTS.append(SHOT)

	for s in SHOTS:
		print s
		print s.versions
		print

	Project.commit()
	import qshot.gui.thumbnail.filmstrip as filmstrip

	submit_shots = []
	for s in SHOTS:
		filmstrip.do_filmstrip_lalala('solan2', True, s.versions, True)
		submit_shots.append({
			'audio_offset_frames': s.audio_offset,
			'audio':          s.audio,
			'cut_in':         s.cut_in,
			'cut_out':        s.cut_out,
			'edit_out':       s.edit_out,
			'cut_out':        s.cut_out,
			'image_sequence': s.versions[0].pathXX(),
			'output_dir':     'N:/solan2/editorial/sequences/%s/shots/animatic2' % SEQNAME,
			'output_name':    '%s_animatic2.mov' % s.code})
		print s
		print s.versions
		print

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
		 'shots':            submit_shots
	}

	from qshot.apps.export_movie.export import ExportMovies

	ex = ExportMovies(**EXPORT_ARGS)
	ex.submit()

def create_version(c, code, SHOT, SEQUENCE, dest, PROJECT, VERSION_NAME, AUDIO, ROOT, Version):
	version_args = dict(code = '%s_animatic2_%s' % (code, VERSION_NAME),
		                name = VERSION_NAME,
		                layer = 'main',
		                #age_difference= 0,
		                #days          = 0,
		                master        = True,
		                source_in     = c.edit_in.frame,
		                source_out    = c.edit_out.frame-1,
		                length        = c.edit_length,
		                #equal_length  = None,
		                #_errors       = v.errors,
		                _filetypes    = 'jpg',
		                oldest        = dt.datetime.now(),
		                newest        = dt.datetime.now(),
		                #missing_frameranges = v.missing_frameranges,
		                path_root     = ROOT,
		                path_base     = dest,
		                #size          = v.size,
		                step          = 'animatic2',
		                #type          = v.type
		                shot          = SHOT,
		                sequence      = SEQUENCE,
		                project       = PROJECT,
		                audio         = AUDIO,
		                audio_offset = c.edit_in.frame
		                )
	VERSION = Version(**version_args)
	VERSION.add_to_session()

def create_shot(SEQNAME, i, IMSEQ_DEST, STEP, c, SEQUENCE, PROJECT, AUDIO, Shot):
	code = '%s_s%03d.0' % (SEQNAME, (i+1))
	dest = IMSEQ_DEST.format(step=STEP, seqname=SEQNAME, code=code)

	shot_args = {
	   'code': code,
	   'project': PROJECT,
	   'sequence': SEQUENCE,
	   'cut_in': c.edit_in.frame,
	   'cut_out': c.edit_out.frame-1,
	   'edit_in': c.edit_in.frame,
	   'edit_out': c.edit_out.frame-1,
	   'audio': AUDIO,
	   'audio_offset': c.edit_in.frame
	}
	SHOT = Shot(**shot_args)
	SHOT.add_to_session()
	return code, dest, SHOT


if __name__=='__main__':
	existing_seqs = execute("SELECT `code` FROM Sequence WHERE projectname = 'solan2'")
	existing_seqs = [q['code'] for q in existing_seqs]
	edls = Path('N:/solan2/editorial/publish/edl/').files('*.edl')
	all_seqs = [edl.stem.split('_')[0] for edl in edls]
	new_seqs = [q for q in all_seqs if q not in existing_seqs]
	for seq in new_seqs:
		if seq=='q359.1':
			continue
		print seq
		get_paths(seq)
		import_sequence(seq)
