from __future__ import print_function
import qshot
from qshot.programs.rv import _AudioPath, _AudioOffset, _SourcePath, _FrameNumber
from qshot.projectpaths.fix_paths import join_projectdir
import qshot.projectpaths.version_path as vpath
from qshot.sql.helpers import json_decode

if 0:
	# These lines help us anchor the diff correctly in BC
	# final fixes - these may belong in different places
	for cut in playback_shots:
		cut['fps'] = _set_fps(cut, OPTIONS)
		if cut['audio']:
			if ':' not in cut['audio'] and not cut['audio'].replace('\\', '/').startswith('//'):
				# same as above?
				cut['audio'] = _AudioPath((cut['_entity']['project']['path_root']\
				                           + '/' + cut['audio']), 'audio-4')
	return OPTIONS, playback_shots


def get_rid_of_stupid_aanerud_crap(shot, version, OPTIONS):
	qshot.RAISE_HELL('get_rid_of_stupid_aanerud_crap')
	qshot._LAST_UGLY_MOV_PLAYBACK_FIX
	if not OPTIONS.get('fuck_mov_playback'):
		return False
	try:
		metadata = json_decode(version['_metadata']) # Version._metadata
	except:
		return False
	if 'converted_mov' not in metadata:
		return False
	entry = {
		'_entity': shot or version,
		'_version':version,
		'code':    version['code'],
		'cut_in':  _FrameNumber(version['source_in'], 'version:converted_mov:source_in'),
		'cut_out': _FrameNumber(version['source_out'], 'version:converted_mov:source_out'),
		'source':  _SourcePath(metadata['new_path'], 'version:converted_mov:source_out'),
		'audio':   _AudioPath(metadata['new_audio'], 'version:converted_mov-audio'),
		'audio_offset_frames': _AudioOffset(0, 'version:converted_mov-audio_offset'),
		'hello-2sd2': 'je02w-02j'
	}
	return entry

def add_shot_2021(shot, version, options):
	# I'm, relatively certain that add_shot_2021 is used when playling
	# cache_anim and blasts, while the older add_shot is used or renders,
	# comp etc
	# ToDo: Merge this crap. Merge add_shot() and add_version()
	if options.get('skip_omit') and shot['status']=='omt':
		# Skip shots whose status has been set to Omit
		return

	sourcepath = join_projectdir(shot['project']['path_root'],
								 version['path_base'])
	ext = 'png' if 'png' in version['_filetypes'] else 'jpg'
	source = _SourcePath(sourcepath.replace('.%s', '.'+ext), 'add_shot_2021')


	meta = {
		'play_handles': options['play_handles'],
		'projectdir': shot['project']['path_root'],
		'path_base': version['path_base'],
	}

	meta['shot_in'],        meta['shot_out']             = shot['cut_in'],         shot['cut_out']
	meta['version_in'],     meta['version_out']          = version['source_in'],   version['source_out']
	meta['shot_audio'],     meta['shot_audio_offset']    = shot['audio'],          shot['audio_offset']
	meta['version_audio'],  meta['version_audio_offset'] = version['audio'],       version['audio_offset']
	meta['head'],           meta['tail']                 = version['head'],        version['tail']

	if qshot._SHOTS_USE_VERSION_AUDIO and version['audio']:
		audio = join_projectdir(shot['project']['path_root'], version['audio'])
		audio = _AudioPath(audio, 'add_shot_2021-version-audio')
	elif shot['audio']:
		audio = join_projectdir(shot['project']['path_root'], shot['audio'])
		audio = _AudioPath(audio, 'add_shot_2021-shot-audio')
	else:
		audio = _AudioPath('', 'add_shot_2021-no-audio')

	if options['play_handles']:
		comment = 'with handles'
		cut_in       = _FrameNumber(version['source_in']  - version['head'], comment)
		cut_out      = _FrameNumber(version['source_out'] + version['tail'], comment)
		offset = (version['audio_offset'] or shot['audio_offset'] ) - version['head']
		audio_offset = _AudioOffset(offset, comment) # verified
	else:
		comment = 'no handles'
		cut_in       = _FrameNumber(version['source_in'], comment)
		cut_out      = _FrameNumber(version['source_out'], comment)
		offset = version['audio_offset'] or (shot['audio_offset'] or 0)
		offset2 = offset - version['head']
		audio_offset = _AudioOffset(offset2, comment) # verified on HES q027.0_s002.0

	cut_entry = {
		'code':    shot['code'],
		'format':  'imseq',
		'cut_in':  cut_in,
		'cut_out': cut_out,
		'rotate':  version.get('rotate', 0),
		'source':  source,
		'audio': audio,
		'audio_offset_frames': audio_offset,
		'hello-add_shot_2021': '2023823hes'
	}
	cut_entry['_meta'] = meta
	cut_entry['_entity'] = shot
	cut_entry['_version'] = version
	return cut_entry


def _shot_playback_range_2021(shot, version, options, **swallow):
	meta = {'handles': options['play_handles']}

	meta['shot_in'],        meta['shot_out']             = shot['cut_in'],         shot['cut_out']
	meta['version_in'],     meta['version_out']          = version['source_in'],   version['source_out']
	meta['shot_audio'],     meta['shot_audio_offset']    = shot['audio'],          shot['audio_offset']
	meta['version_audio'],  meta['version_audio_offset'] = shot['audio'],          shot['audio_offset']
	meta['head'],           meta['tail']                 = version['head'],        version['tail']

	if meta['handles']: # deprecated playrange 'all'
		comment = 'with handles'
		cut_in       = _FrameNumber(meta['shot_in'] - meta['head'], comment)
		cut_out      = _FrameNumber(meta['shot_out'] + meta['tail'], comment)
		audio        = _AudioPath(meta['shot_audio'], comment)
		audio_offset = _AudioOffset(meta['shot_audio_offset'] - meta['head'] - 1, comment)
	else:
		comment = 'no handles'
		cut_in       = _FrameNumber(meta['shot_in'], comment)
		cut_out      = _FrameNumber(meta['shot_out'], comment)
		audio        = _AudioPath(meta['shot_audio'], comment)
		audio_offset = _AudioOffset(meta['shot_audio_offset'] - meta['head'], comment)

	return cut_in, cut_out, audio, audio_offset, meta


def _replace_stupid_mayamovs(shot, version):
	qshot.RAISE_HELL('_replace_stupid_mayamovs')
	imgseqpath = vpath._ugly_mayamov_hack__output_path(shot, version)
	return imgseqpath, shot['cut_in'], shot['cut_out']


def _animatic_shot_2021(e, version):
	qshot.RAISE_HELL('_animatic_shot_2021')
	matic_imq = vpath._ugly_animatic_hack__output_shot_path(e, version) # shot folder
	if not matic_imq.parent.exists():
		matic_imq = vpath._ugly_animatic_hack__output_path(e, version)
	if matic_imq.parent.exists():
		cut = {
		    '_entity': e,
		    '_version':version,
		    'code':    e['code'],
		    'format':  'imseq',
		    'cut_in':  version['source_in'],
		    'cut_out': version['source_out'],
		    'source':  matic_imq,
		    'hello-get_playlist_from'+'_shotlist': '_animatic_shot_2021',
		    'audio': _AudioPath(join_projectdir(e['project']['path_root'], e['audio']), 'ldjklwejw'),
		    #'audio_offset_frames': _AudioOffset(version['source_in'] * -1, 'ldjklwejw'),
		    'audio_offset_frames': _AudioOffset(0, 'ldjklwejw'),
		}
		return cut