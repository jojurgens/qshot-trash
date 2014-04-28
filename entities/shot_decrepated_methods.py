def get_current_version(shot, step='', setvalue=True, __middle_frame=False):
	if shot.versions:
		shot.data[f.version_path] = shot.versions[-1].path
		shot.data[f.current_version] = shot.versions[-1]
	else:
		shot.data[f.version_path] = ''
		shot.data[f.current_version] = None


def get_movie(shot, step='', setvalue=True):
	prp = shot.projectpaths
	args = dict(
        seqname = shot.seqname,
        shotname = shot.name,
        step = step,
        local = shot.playback_source=='server',
        get_info=True)

	get_movie = prp.get_movie('Shot', **args)

	movie = get_movie
	movie_info = get_movie.__dict__

	if setvalue:
		shot.data['movie'] = movie
		shot.data['movie_info'] = movie_info

	return movie, movie_info


def get_thumbnail(shot, step, size=64, check_exists=False, DO_BANANA=False,
                      setvalue=False):
	shot.__debug('')
	if not CONFIG._SKIP_THUMBNAILS:
		thumb = shot._paths().get('thumbnail', seqname=shot.seqname,
	                             shotname=shot.name, step=step)
	else:
		thumb = ''
	if setvalue:
		shot.data['thumbnail'] = thumb

	return thumb


def get_audio(shot, check_file=False, setvalue=True):
	shot.__debug('get_audio')
	audio_file = shot.projectpaths.get('audio_sequence',
                                       **shot._projectpath_args())

	if check_file:
		if not audio_file.exists():
			name = audio_file.stem.splitstr('.')
			audio_file = Path(audio_file.parent, ('_'.join(name) + audio_file.ext))
			if not audio_file.exists():
				audio_file = 'AUDIO NOT FOUND'

	if shot.playback_source=='local':
		audio_file = shot.projectpaths.get_local_path(audio_file, check_exists=True)

	if setvalue:
		shot.audio = audio_file
		shot.audio_offset_frames = shot.edit_in

	shot.__debug('get_audio; result: %s' % audio_file)

	return {
        'audio': audio_file,
        'audio_offset_frames': shot.edit_in
    }


def _projectpath_args(shot):
	return dict(
        projectname = shot.projectname,
        seqname = shot.seqname,
        shotname = shot.name,
        step = getattr(shot, 'step'), # ahhrggj STEP FUCK
        cut_in = shot.cut_in,
        cut_out = shot.cut_out,
        edit_in = shot.edit_in,
        edit_out = shot.edit_out,
        #DO_BANANA = DO_BANANA,
        #size=size,
        #check_exists=check_exists)
    )


def play(shot, **playback_options):
	'''Plays single shot in Rv'''
	shot.__debug('')

	import qshot.programs.rv.play
	if CONFIG.reload_rv:
		reload(qshot.programs.rv.play)

	return qshot.programs.rv.play.play(shot, s.data.extract(), **playback_options)