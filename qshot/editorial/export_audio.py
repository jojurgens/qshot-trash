"""
This is a refactor/upgrade of qshot.programs.dragon.export_audio. The
dragon script has only been tested with stop motion - whereas this will
hopefully work with everything.

Export the audio from a SINGLE wav file to indivual shot files for ALL the shots in a movie.

"""
# ...
# THIS SCRIPT IS BASED ON C:\qvisten_pipeline\qshot-dev\qshot\programs\dragon\export_audio.py
# ...

# ------------------------------------------------------------------------------
# set sys.path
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

import qconfig.environment as env
ffmpeg = env.getenv('ffmpeg') + '/bin/ffmpeg.exe'
RVIO   = env.get_rv(rvio_hw=True)

MINIMUM_AUDIO_LENGTH = 30
"""Rv has a bug with extracting very short audio, so enforce minimum length"""


#length_audio = 'DEPRECTAED',
#offset_seconds=-1,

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
    shot_start           int       Source audio in point
    length_audio    int       Length of chunk to export
    offset_seconds  float     Start frame in seconds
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
            'offset_seconds': float(shot_start - audio_offset) / -fps,
            'audio_seq':      audio_seq,
            'audio_shot':     audio_shot}

	# Rv has a bug with extracting very short audio, so enforce minimum length
	# TODO: Test if this still is the case
	if ARGS['audio_start'] < MINIMUM_AUDIO_LENGTH:
		ARGS['audio_start'] = MINIMUM_AUDIO_LENGTH

	ARGS['movieproc'] = ('solid,red=1,green=1,blue=1,start=0,'
	                     'end={audio_length},fps={fps}.movieproc')\
                         .format(**ARGS)
	ARGS['rv_command'] = ('{rvio} [ "{movieproc}" 0-{audio_length} "{audio_seq}" '
		                  '-ao {offset_seconds} ] -fps {fps} -v -o "{audio_shot}"')\
	                      .format(**ARGS)

	if dry_run:
		ARGS['result'] = True
		return ARGS

	audio_shot = Path(audio_shot)

	if audio_shot.exists():
		if skip_existing:
			return {'result': False}
		elif not overwrite:
##			if callback:
##				return callback('Warning', 'Shot audio already exists: ' + Path(audio_shot).name)
			raise OSError('Shot audio already exists: ' + audio_shot)
		else:
			ARGS['overwrite'] = True
			ARGS['overwrite_previous_date'] = audio_shot.modified().datetime

	if not os.path.exists(audio_seq):
		#if error_callback:
		#	return error_callback('Sequence audio missing: ' + audio_seq)
		raise OSError('Sequence audio missing: ' + audio_seq)

	audio_shot.parent.mkdir()

	# Run the Rvio command
	pr = subprocess.Popen(ARGS['rv_command'],
	                      stdout=subprocess.PIPE,
	                      stderr=subprocess.STDOUT,
	                      creationflags=0x08000000)
	print ARGS['rv_command']
	ARGS['stdout'],ARGS['stderr'] = pr.communicate()
	print ARGS['stdout'],ARGS['stderr']

##	if callback:
##		callback('Info', 'Exported ' + Path(audio_shot).name)

	ARGS['result'] = True
	return ARGS

if __name__=='__main__':
	# Export Knerten 4 shot audio
	FPS = 25
	MOVIE_START = 899875
	AUDIO_OFFSET = 899875
	AUDIO_SEQ  = r"N:\knerten4\editorial\qshot_import\q000.0_movie\Til Qvisten KNERTEN_PICTURELOCK_20170113_VO_CAM\KNERTEN_PICTURELOCK_20170113_VO.wav"
	AUDIO_SHOT = r'N:\knerten4\footage\{seqname}\audio\{code}_v001.wav'
	AUDIO_SHOT = r'N:\knerten4\footage\audio_test\{code}_v001-{edit_in}.wav'

	from qshot import api
	shots = api.find('Shot', [['status','is_not','omt'],
	                          ['projectname','is','knerten4'],
	                          ['seqname','is_not','q066.0']])
	for s in shots:
		ARGS = dict(audio_seq      = AUDIO_SEQ,
		            audio_shot     = AUDIO_SHOT.format(**s.__dict__),
		            shot_start     = s.edit_in,
		            shot_end       = s.edit_out,
		            audio_offset   = AUDIO_OFFSET,
		            fps            = s.project.fps,
		            skip_existing  = True,
		            overwrite      = True,
		            callback       = None)
		export_shot_audio(**ARGS)