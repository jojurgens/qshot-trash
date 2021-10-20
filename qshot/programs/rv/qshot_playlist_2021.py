from __future__ import print_function
import qshot
from qshot.programs.rv import _AudioPath, _AudioOffset, _SourcePath, _FrameNumber
from qshot35.projectpaths.fix_paths import join_projectdir

def add_shot_2021(shot, version, options):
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

	if version['audio'] or shot['audio']:
		audio = join_projectdir(shot['project']['path_root'],
								version['audio'] or shot['audio'])
		audio = _AudioPath(audio, 'add_shot_2021')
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




	# FRAME RANGE HALLELUJA FUCK ME GENTLY MR BOJANGLES

	# Get the audio path and the default offset from shot data.
	audio = _AudioPath(e['audio'] or '', 'shot-audio')
	audio_offset = _AudioOffset(e['audio_offset'] or 0, 'shot-audio')
	if audio and ':' not in audio and not audio.startswith('//'):
		# Cheap fix for project-relative paths
		audio = _AudioPath('%s/%s' % (e['project']['path_root'], audio), 'audio-2')
	no_handles = False

	if not version or version=='deferred_load':
		playback_shots.append(_add_placeholder(e))
		return

	# -------------------------------------------------------------------------
	# GET IN/OUT
	FRAMERANGE_2021 = version.get('blast_version')==1

	if (version['step'] == 'animatic' \
	   and ((version['projectname'] in ('elias','knerten4','kutoppen',
	                                    'nsb_app_2017','solan','heltsuper')\
			or version['_filetypes'].lower() in ('mp4','mov','m4v','avi')))):
		# With some versions we want to use the version frame numbers,
		# not the shot frame numbers. Need a better system for deciding this
		no_handles = True
		audio = _AudioPath('', 'animatic-hack')
		audio_offset = _AudioOffset(0, 'animatic-hack')
		cut_in, cut_out = (_FrameNumber(version['source_in'], 'version.source_in (animatic or mov)'),
						   _FrameNumber(version['source_out'], 'version.source_out (animatic or mov)'))
		FRAMERANGE_2021 = False

	elif (version['projectname']==qshot.KARDEMOMMEBY and version['step'] == 'shoot'
		  or version['projectname']=='solan' # hack for Todor, december 2016
	      or (version['projectname']=='knerten5'
	          and version['step'] in ('shoot', 'track', 'layout'))
	      ):
		cut_in, cut_out = (_FrameNumber(version['source_in'], 'version.source_in'),
						   _FrameNumber(version['source_out'], 'version.source_out'))
		no_handles = True
		FRAMERANGE_2021 = False

	else:
		if version['_filetypes']:
			# Ugly temp hack to minimze changes in tis release!
			## A normal version will have the image sequence path in path_base, and
			## then the alternative mov path in path_movie. Unfortunately, due to
			## being generally incompetent in the spring of 2021, we puth the mov
			## path on path_base for playblast versions that have no image sequence.
			if (version['_filetypes'] == 'mov'
			    and not options['prioritize_mov']
			    and (version['path_base']==''
			         or version['path_base'].lower().endswith('mov'))):
				cut_in, cut_out = (_FrameNumber(0, 'silly mov hack shit - start'),
				                   _FrameNumber(version['length'], 'silly mov hack shit - end'))
				FRAMERANGE_2021 = False
			else:
				cut_in, cut_out = (_FrameNumber(e['cut_in'], 'Shot.cut_in'),
				                   _FrameNumber(e['cut_out'], 'Shot.cut_out'))

	# -------------------------------------------------------------------------

	# GET SOURCE
	if version['step'] == 'shoot' \
		 and version['project']['code'] not in ('knerten4', 'knerten5',
												qshot.KARDEMOMMEBY, 'momme'): # dbconfig
		# another filthy solan hack
		import qshot.sm.takepaths as tpaths
		takepath = Path(version['path_proxy']).parent.parent
		takedata = tpaths.resolve_takedata_from_path(takepath)
		paths = tpaths.get_paths(**takedata)
		source = paths['frame_hq'].replace('.%s', '.jpg')
		source = _SourcePath(source, '_add_shot > shoot')
		FRAMERANGE_2021 = False

	elif options['format']=='fullres':
		source = _SourcePath(version['path_fullres'], '_add_shot > fullres')

	else:
		if (version['path_movie']
		    and (options['prioritize_mov']
		         or not version['path_proxy'])):

			force_imgseq = False
			if version['path_proxy']:
				# If both imseq and movie on version, check date on both and use newest.
				# This is just a temp fix while we're switching from img seq to mov based playback
				if not version_path._mov_is_newer(version):
					force_imgseq = True

			if force_imgseq:
				source = _SourcePath(version['path_proxy'], '_add_shot > movie, but imgseq is newer')
			else:
				source = _SourcePath(version['path_movie_resolved'], '_add_shot > movie')
				play_movie = True
				cut_in, cut_out = (_FrameNumber(0, 'zero with head'),
				                   _FrameNumber(version['length'], 'version length with tail, o my'))
				FRAMERANGE_2021 = False

		else:
			source = _SourcePath(version['path_proxy'], '_add_shot > path_proxy')

	if source.endswith('mov'):
		FRAMERANGE_2021 = False
		audio = _AudioOffset(0, 'Deleted fucking audio fuck fuck fuck')
		audio_offset = _AudioOffset(0, 'Deleted fucking audio offset fuck fuck fuck')
	elif options['audio_offset'] and not play_movie:
		# Audio offset set in preferences - used at Q when playing on TV where audio goes out of sync
		audio_offset += _AudioOffset(audio_offset + options['audio_offset'],
									 audio_offset._hello + 'apply offset')

	# -------------------------------------------------------------------------
	# APPLY HANDLES AND AUDIO REFACTOR 2021. This will replace everything else pretty soon

	# APPLY HANDLES
	if FRAMERANGE_2021:
		cut_in, cut_out, audio, audio_offset, meta = _shot_playback_range_2021(e, version, options)
	else:
		if (not no_handles
			and not (version['projectname']=='knerten5'
			         and version['step'] in ('shoot', 'track', 'layout'))):

			w_handles = \
				_old_set_handles(e, version, options,
				             cut_in, cut_out, version['head'], version['tail'],
				             #e['play_in'], e['play_out'],
				             audio_offset,
				             single_cut = len(entities)==1)
			if w_handles[0] != cut_in:
				cut_in = w_handles[0]
			if w_handles[1] != cut_out:
				cut_out = w_handles[1]
			if w_handles[2] != audio_offset:
				audio_offset = w_handles[2]
	# -------------------------------------------------------------------------

	playback_shots.append({
		'_entity': e,
		'_version':version,
		'code':    e['code'],
		'format':  'imseq',
		'cut_in':  cut_in,
		'cut_out': cut_out,
		'rotate':  version.get('rotate', 0),
		'source':  source,
		'hello-get_playlist_from_shotlist': 'ddje9ejk'
	})
	if not play_movie:
		playback_shots[-1].update({
			'audio':   audio,
			'audio_offset_frames': audio_offset
		})
	else:
		playback_shots[-1].update({
			'audio':   _AudioPath('', 'playing-movie'),
			'audio_offset_frames': _AudioOffset(0, 'playing-movie')
		})

	playback_shots[-1]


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