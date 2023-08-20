"""
This is a refactor/upgrade of qshot.programs.dragon.sm_export_audio. The
dragon script has only been tested with stop motion - whereas this will
hopefully work with everything.

Export the audio from a SINGLE wav file to individual shot files for ALL the shots in a movie.

"""
from __future__ import print_function
# ...
# THIS SCRIPT IS BASED ON C:\qvisten_pipeline\qshot-dev\qshot\programs\dragon\export_audio.py
# ...

# ------------------------------------------------------------------------------
# set sys.path
from __future__ import division
import os,sys,imp
x = os.path.dirname(__file__)
while os.path.basename(x) != 'qshot':
	x = os.path.dirname(x)
startup = imp.load_module('startup', *imp.find_module('startup', [x]))
startup.startup()
del(imp, startup, x)
# ------------------------------------------------------------------------------


import subprocess
from qshot import Path
from qshot.qsix import long
from qshot import loggers
LOG = loggers.getLogger(__name__)

import qshot.config.environment as env
ffmpeg = env.getenv('ffmpeg') + '/bin/ffmpeg.exe'
RVIO   = env.get_rv(rvio_hw=True)

MINIMUM_AUDIO_LENGTH = 30
"""Rv has a bug with extracting very short audio, so enforce minimum length"""


#length_audio = 'DEPRECTAED',
#audio_offset=-1,

def export_shot_audio(audio_seq    = '',
                      audio_shot   = '',
                      shot_start   = None,
                      shot_end     = None,
                      audio_offset = None,
                      fps          = None,
                      skip_existing= True,
                      overwrite    = False,
                      callback     = None,
                      dry_run      = False):
	"""
	-------------   --------  -----------------------------------------------------------------------
    audio_seq       str       Source
    audio_shot      str       Destination
    shot            record    Shot database record
    shot_start      int       Source audio in point
    length_audio    int       Length of chunk to export
    audio_offset    float     Offset in seconds
    callback        callable  DISABLED. Optional callback function to print or display warning messages
    skip_existing   bool      Silenty skip audio files that already exist
    overwrite       bool      Overwrite existing files, or raise OSError if ``False`` and file exists

    -------------   --------  -----------------------------------------------------------------------
	"""
	# Rv has a bug with extracting very short audio, so enforce minimum length
	##if (shot_end-shot_start+1) < MINIMUM_AUDIO_LENGTH:
	##	shot_end = MINIMUM_AUDIO_LENGTH
	ARGS = {'rvio':           RVIO,
            'fps':            fps,
	        'audio_length':   shot_end - shot_start, # NOT +1!
	        'audio_start':    shot_start - audio_offset,
            #'audio_offset-WRONG': float(shot_start - audio_offset) / -fps,
            'audio_offset':   audio_offset,
            'audio_seq':      audio_seq,
            'audio_shot':     audio_shot}

	# Rv has a bug with extracting very short audio, so enforce minimum length
	# TODO: Test if this still is the case
	##if ARGS['audio_start'] < MINIMUM_AUDIO_LENGTH:
	##	ARGS['audio_start'] = MINIMUM_AUDIO_LENGTH

	ARGS['movieproc'] = ('solid,red=1,green=1,blue=1,start=0,'
	                     'end={audio_length},fps={fps}.movieproc')\
                         .format(**ARGS)
	ARGS['rv_command'] = ('{rvio} [ "{movieproc}" 0-{audio_length} "{audio_seq}" '
		                  '-ao {audio_offset} ] -fps {fps} -v -o "{audio_shot}"')\
	                      .format(**ARGS)
	LOG.debug('Rv Command: %s' % ARGS['rv_command'])

	if dry_run:
		ARGS['result'] = True
		return ARGS

	audio_shot = Path(audio_shot)

	if audio_shot.exists(): # Skip if audio already exists and skip_existing is False (whats the point w the overwrite arg?)
		if skip_existing:
			LOG.debug('Audio exists; skip')
			return {'result': False, 'skip_existing': True}
		elif not overwrite:
##			if callback:
##				return callback('Warning', 'Shot audio already exists: ' + Path(audio_shot).name)
			raise OSError('Shot audio already exists: ' + audio_shot)
		else:
			LOG.debug('Audio exists; overwrite')
			ARGS['overwrite'] = True
			ARGS['overwrite_previous_date'] = audio_shot.modified().datetime

	if not os.path.exists(audio_seq):
		#if error_callback:
		#	return error_callback('Sequence audio missing: ' + audio_seq)
		raise OSError('Sequence audio missing: ' + audio_seq)

	if not audio_shot.parent.exists():
		LOG.debug('Create output folder')
		audio_shot.parent.mkdir()

	# Run the Rvio command
	pr = subprocess.Popen(ARGS['rv_command'],
	                      stdout=subprocess.PIPE,
	                      stderr=subprocess.STDOUT,
	                      creationflags=0x08000000)
	#print(ARGS['rv_command'])
	ARGS['stdout'], ARGS['stderr'] = pr.communicate()
	#print(ARGS['stdout'] + '\n' + ARGS['stderr'])

	if ARGS['stderr']:
		LOG.error(ARGS['stderr'])

##	if callback:
##		callback('Info', 'Exported ' + Path(audio_shot).name)

	ARGS['result'] = True
	return ARGS


def _create_audiofile_db_record(shot, audio_data, commit=True):
	import qshot
	from qshot.sql.model import Shot, Audiofile
	if qshot._FEED:
		from qshot.sql.model import Feed as FEEDTABLE
	else:
		from qshot.sql.model import Activity as FEEDTABLE

##	cut = audio_data
##	cut.pop('shot', None)
##	if cut['length_audio'] < MINIMUM_AUDIO_LENGTH:
##		# rv has some bug with extracting very short audio
##		cut['length_audio'] = MINIMUM_AUDIO_LENGTH
##	else:
##		cut['length_audio'] += 1

	audiofile = None
	path_root = shot.project.path_root
	path_base = audio_data['audio_shot'].replace('\\','/').replace(path_root+'/','')
	audio_name = '%s(%s-%s)' % (Path(path_base).name,
	                            audio_data['audio_start'],
	                            audio_data['audio_length'])

##	if audiofile:
	#now = dt.datetime.now().strftime('%Y-%m-%d %H.%M.%S')
	data = audio_data.copy()
	[data.pop(x, None) for x in ('stdout','stderr')]

	data.update({'project_id':    shot.project_id,
	             'projectname':   shot.projectname,
	             'shot_id':       shot.id,
	             'shotname':      shot.code,
	             'shot_edit_in':  shot.edit_in,
	             'shot_edit_out': shot.edit_out,
	             'shot_cut_in':   shot.cut_in,
	             'shot_cut_out':  shot.cut_out,
	             'audiofile_record_name': audio_name})

	for k,v in data.items():
		if isinstance(v, Path):
			data[k] = str(v)
		if isinstance(v, long):
			data[k] = int(v)

	#data['audio_shot'] = audio_shot
	#data['audio_shot_date'] = Path(audio_shot).modified().datestr
	data['audio_seq_date']     = Path(data['audio_seq']).modified().datetime
	data['audio_seq_date_str'] = data['audio_seq_date'].strftime('%b %d, %Y %H:%M')
	data['audiofile_record'] = audio_name

	data['qshot_environment'] = qshot.get_environment(sys_path=False)
	[data['qshot_environment'].pop(x, None) for x in ('qt_version','text')]

	if 'audio_shotfiles' in data: # stop motion VoMuFx
		data['audio_shot_vo']      = data['audio_shotfiles'][0]
		data['audio_shot_vo_name'] = Path(data['audio_shotfiles'][0]).name
		data['audio_seq_vo_name']  = Path(data['audio_seq']).name

	if 'audio_shotfiles' in data: # stop motion VoMuFx
		data['file_created'] = Path(data['audio_shotfiles'][-1]).created().datetime
	else:
		data['file_created'] = Path(data['audio_shot']).created().datetime

	shot.audio = path_base
	shot.audio_offset = data.get('head', 0)
##	shot.audio_created = data['file_created'] deprecated Shot column

	if shot.audio_file \
	   and shot.audio_file.code == audio_name\
	   and shot.audio_file.sourcefile == data['audio_seq']\
	   and shot.audio_file.length == data['audio_length']\
	   and shot.audio_file.path_root == shot.project.path_root\
	   and shot.audio_file.path_base == path_base:
		audiofile = shot.audio_file
	else:
		audiofile = Audiofile(code       = audio_name,
		                      shot       = shot,
		                      sourcefile = data['audio_seq'],
		                      length     = data['audio_length'],
		                      head       = data.get('head'),
		                      tail       = data.get('tail'),
		                      fps        = data['fps'],
				              path_root  = shot.project.path_root,
				              path_base  = path_base,
		                      data       = data,
		                      file_created = data['file_created'],
		                      audio_offset = data['audio_offset'],
		                      offset_microseconds = int((data['audio_offset'] // data['fps']) * 1000000))
		audiofile.add_to_session()


	name = 'Exported audio' ## %s/%s: %s' % (shot.projectname, shot.code, audio_name)
	text = ('<b>From:</b> {audio_seq} '
	        '<b>To:</b> {audio_shot}<br>'
	        '<b>Length: </b>{audio_length} - '
	        '<b>Source date:</b> {audio_seq_date_str}').format(**data)
##	 '<b>Head/tail:</b>{head}/{tail} - '

	if commit:
		Shot.commit()
	data['audiofile_record_id'] = audiofile.id

	[data.pop(k,None) for k in ('movieproc','rvio','result','audio_seq_date_str')]
	activity = 	FEEDTABLE('Exported audio %s/%s: %s' % (shot.projectname, shot.code, audio_name),
	                    name='Exported audio',
	                    project_id = shot.project_id,
	                    projectname = shot.projectname,
	                    entity_code = shot.code,
	                    entity_type = 'Shot',
	                    entity_id = shot.id,
	                    shotname = shot.code,
	                    shot_id = shot.id,
	                    text = text,
	                    data = data)
	activity.add_to_session()
	if commit:
		Shot.commit()
	return audiofile, activity

"""
if __name__=='__main__':
	# Export Knerten 4 shot audio
	FPS = 25
	MOVIE_START = 899875
	AUDIO_OFFSET = 899875
	AUDIO_SEQ  = r"N:\kutoppen\edit"+r"orial\qshot_import\q000.0_movie\KNERTEN_PICTURELOCK_20170113_VO_CAM\KNERTEN_PICTURELOCK_20170113_VO.wav"
	AUDIO_SHOT = r'N:\kutoppen\FooTagE\{seqname}\audio\{code}_v001.wav'
	#AUDIO_SHOT = r'N:\kutoppen\footage\audio_test\{code}_v001-{edit_in}.wav'

	from qshot import api
	shots = api._fnd('Shot', [['status','is_not','omt'],
	                          ['projectname','is','kutoppen']])

	# We need to use sqa records, not qshot entities for now, so that Activity
	# saving works. Will refactor
	for s in shots.records:
		shot_audio_path = AUDIO_SHOT.format(seqname=s.seqname, code=s.code)
		if s.seqname=='q066.0':
			shot_audio_path = shot_audio_path.replace('v001','v002')
		print(shot_audio_path)
		ARGS = dict(audio_seq      = AUDIO_SEQ,
		            audio_shot     = shot_audio_path,
		            shot_start     = s.edit_in,
		            shot_end       = s.edit_out,
		            audio_offset   = AUDIO_OFFSET,
		            fps            = s.project.fps,
		            skip_existing  = False,
		            overwrite      = True,
		            callback       = None)
		result = export_shot_audio(**ARGS)
		if result['result']:
			_create_audiofile_db_record(s, result, commit=True)
"""