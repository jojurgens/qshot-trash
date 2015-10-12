"""
WARNING: Some of thee documentation is probably oit of date.

Functions for creating DragonFrame take folders and take.xml files; and for
creating new Qshot ``Takes`` in the database.

Most of these functions take a standard set of arguments:

=================  =======  ========== ============================================================================
Name               Type     Default    Help
=================  =======  ========== ============================================================================
**arg1**           *mixed*  None       Project name (string), ``Shot`` instance or dict.
**seqname**        *str*    None       Sequence name (required if not passing QShot entity/dict)
**shotname**       *str*    None       Sequence name (required if not passing QShot entity/dict)
**layer**          *str*    None       The layer name - anim, fg, bg, clean, etc.
**takenum**        *int*    1          The DragonFrame take number.
**exposure_num**   *int*    1          The DragonFrame exposure number (X1, X2, etc). *NOT IMPLEMENTED.*
**fps**            *int*    24         The project's frame rate.
**frames**         *int*    24         Length of shot, excluding handles (head/tail).
**head**           *int*    6          Frames before beginning of take.
**tail**           *int*    10         Frames after end of take.
**audio_file**     *bool*   None       Path to wav or aiff(?) file.
**audio_length**   *bool*   26568989   Length of audio file (in frames? microseconds?).
**overwrite**      *bool*   False      Overwrite any existing *take.xml* file.
**paths**          *dict*   None       Bunch of paths, man.
**folder_icon**    *bool*   True       Show Dragon icons on folders. Windows only.
=================  =======  ========== ============================================================================
"""

import os
import qshot
from qshot import Path
import qshot.programs.dragon.config as dconfig
import qshot.programs.dragon.xml_template as xml_template
import qshot.programs.dragon.paths as take_paths
import qshot.programs.dragon.cuts as take_cuts
import qshot.config as CONFIG
BREAK = 39389832

def _handle_error(message, error_callback, exception_type=Exception):
	if error_callback:
		return error_callback(message)
	raise exception_type(message)


def _resolve_first_arg(arg1, seqname, shotname, code='',
                       joinedload=None, shot=None, **swallow):
	from qshot.sql.model import Shot
	from qshot.api._base import resolve_entity

	if shot and isinstance(shot, Shot):
		return shot

	shotname = shotname or code
	if isinstance(arg1, Shot):
		shot = arg1
	elif isinstance(arg1, (dict, int, long)):
		shot = resolve_entity('Shot', arg1)
	else:
		if not shotname:
			if 'code' in swallow and swallow.get('entity_type')!='Take':
				shotname = swallow['code']
			else:
				raise ValueError('shotname missing')
		joinedload = joinedload or ['audio_file']
		shot = resolve_entity('Shot', shotname, arg1, joinedload=joinedload)
	return shot


def quick_create(shot, text):
	from qshot.api._base import resolve_entity
	from qshot.sql.model import Take
	shot = resolve_entity('Shot', shot, joinedload=['takes', 'sequence', 'project'])

##	            _thumbnail = str({'thumbnail_sizes': [(320, 320)],
##	                              'thumbnail_path': 'S:/pipeline/qshot_storage/thumbnails/Assetfile/4970/thumbnail_320.png'}),

	args = dict(code     = '%s - x%i' % (shot.code, len(shot.takes)+1),
	            name     = 'x%i' % (len(shot.takes)+1),
	            description = text,
	            shots    = [shot],
	            project  = shot.project,
	            shotname = shot.code,
	            status   = 'Planned',
	            # _thumbnail = str(thumb),
	            sequence = shot.sequence)
	take = Take(**args)
	take.add_to_session()
	take.commit()
	return take


#228b save animator etc
#  TODO: Pass length
def create_take_db(arg1, seqname='', shotname='',
                   layer='', takenum=1, exposure_num=1,
                   animator='', lighting_camera='', camera_assistant='',
                   lens='', camera='', comment='', aperture='', shutter='', iso='',
                   paths = None,
                   overwrite=False,
                   include_audio = None,
                   copy_xsheet = None,
                   #require_xsheet = None,
                   require_audio = False,
                   local_shoot = False,
                   hostname = None,
                   #error_callback = None,
                   #IGNORE_AUDIO_DEBUG_HACKALOOBA = False,
                   **swallow):
	"""
	Calls ``create_take()`` with database values for given shot. Saves a ``Take``
	record to the database.

	:param bool overwrite:      Overwrite any existing *take.xml* file.
	:param bool require_xsheet: Raise exception if ``Shot.has_audio`` is True and no x-sheet file can be found.
	:param bool require_audio:  Raise exception if ``Shot.has_audio`` or the shot has an x-sheet task - and no audio file can be found.
	"""
	loc = locals().copy()
	#del(loc['arg1'])
	import qshot.api.take as take_api
	import qshot.programs.dragon.cuts as take_cuts

	shot = _resolve_first_arg(arg1, seqname, shotname,
	                          joinedload=['audio_file', 'tasks', 'takes'],
	                          **swallow)

	paths = paths or \
	    take_paths.get_paths(shot.projectname, shot.seqname, shot.code, layer, takenum,
	                         local_shoot=local_shoot,  hostname=hostname)

	cutlist = take_cuts.get_cutlist(shot.projectname, shot.seqname)
	cut = [c for c in cutlist if c['shotname'] == shot.code][0]

	#---------------------------------------------------------------------------
	# AUDIO/XSHEET
	#if not IGNORE_AUDIO_DEBUG_HACKALOOBA:
	audio_shot = shot.audio_file
	if audio_shot:
		audio_shot = shot.audio_file.path
	if not audio_shot:
		# paths['audio_shot'] is just them template path; we need to use `cuts` as
		# long as it includes the heasd/tail numbers. Do we actually need that, or
		# should we just use basic filename?
		audio_shot = cut['audio_shot']

	if include_audio is not False \
       and (audio_shot or shot.has_dialogue) and layer.startswith('anim'):
		include_audio = True

##		# Kinda temp'ish
##		if include_audio or copy_xsheet:
##			validate = _verify_things(paths)

##		if include_audio and copy_xsheet is not False:
##			# or xsheet exists, alalala
##			ok = _verify_xsheet(paths['xsheet'], error_callback)
##			if not ok:
##				return False
##			copy_xsheet = True
##		if include_audio:
##			ok = _verify_audio(audio_shot, error_callback)
##			if not ok:
##				return False
	#---------------------------------------------------------------------------

	args = locals().copy()

	create_scene_folder(paths['scene_dir'])
	create_take_folder(paths=paths)

	if copy_xsheet:
		source = paths['xsheet']
		dest = paths['xml']
		source.copy(dest, overwrite=dconfig.OVERWRITE)
		if paths['audio_shot'].exists():
			# save a backup of the audio to the scene dir. This is mainly useful when
			# doing local shooting and the network goes down
			try:
				paths['audio_shot'].copy_to(paths['scene_dir'])
			except:
				pass
		assert(source.isfile())
	else:
		result = write_take_xml(paths['xml'], **args)
		if isinstance(result, BaseException):
			return

	# Run scan_scene right away after creating folders, in order to create the
	# actual take. This is just a dirty old hack.
	import qshot.programs.dragon.scan_scene as scan
	if CONFIG.reload_dragon:
		reload(scan)

	# TODO: Dont use resolve_takedata_from_path - just pass the exact values
	takedata = take_paths.resolve_takedata_from_path(paths['take_dir']) # fixme: resolves takenum wrong

	import qshot.api.take as api_take
	take = api_take.create(project = takedata['projectname'],
	                       shot = takedata['shotname'],
	                       code = takedata['code'],
	                       layer = takedata['layer'],
	                       takenum = takedata['takenum'],
	                       local_shoot = takedata['local_shoot'],

	                       animator = animator,
	                       lighting_camera = lighting_camera,
	                       camera_assistant = camera_assistant,
	                       lens = lens,
	                       iso = iso,
	                       aperture = aperture,
	                       shutter = shutter,
	                       camera = camera,
	                       comment = comment)
	                
	# scan the take in order to create actual Take database record. This is kinda ugly
	take = scan.scan_takedir(takedata, local_shoot=local_shoot, refresh_thumbnail=False, commit=True)

	# set shot's shoot status to Ready if its not set

##	if take.status not in ('',None,'rdy'):
##		take.status = status
##		if not dragon_config.DRAGON_SET_APERTURE and aperture:
##			take.aperture = aperture
	#228b save animator etc
##	shoot_task = [t for t in take.shots[0].tasks if t.step=='shoot']
##	if shoot_task and shoot_task[0].status in (None,'','wtg'):
##		shoot_task[0].status = 'rdy'
	return take


#def _create_shoot_task(shot,

#def _verify_audio_xsheet(

def _verify_xsheet(path, error_callback):
	if not Path(path).exists():
		if error_callback:
			error_callback(("Could not find any X-Sheet take in the expected location:\n%s"
			    "\n\nYou can still create the take by turning off the 'Copy X-Sheet' checkbox,\n"
			    "but you will then have to create any required X-Sheet data in the\n"
			    "actual animation take."
			    "\n\nX-Sheet takes can be created from the 'Cuts' tab in Qshot's Sequence page")% path)
			return False
		else:
			raise OSError('X-Sheet not found')
	return True

def _verify_audio(path, error_callback):
	if not path:
		if error_callback:
			error_callback("No audio file specified")
		else:
			raise ArithmeticError("No audio file specified")

	if not Path(path).exists():
		if error_callback:
			error_callback(("Could not find any audio file in the expected location:\n%s")% path)
##			    "\n\nYou can still create the take by turning off the 'Include Audio' checkbox,\n"
##			    "but you will then have to import any required audio in the\n"
##			    "actual animation take"
##			    "\n\nShot audio files can be created from the 'Cuts' tab in Qshot's Sequence page")% path)
			return False
		else:
			raise OSError('Audio file not found')
	return True


##def __create_take(arg1=None, seqname='', shotname='', paths=None,
##                layer='', takenum=1, exposure_num=1,
##                fps = 24,
##                frames = 24,
##                head = 10,
##                tail = 10,
##                audio = '',
##                audio_length = 0,
##                overwrite = False,
##                folder_icon = dconfig.DESKTOP_INI,
##                **swallow):
##	"""Eh... create a take?
##
##	:param bool overwrite:      Overwrite any existing *take.xml* file.
##	:param bool require_xsheet: Raise exception if ``Shot.has_audio`` is True and no x-sheet file can be found.
##	:param bool require_audio:  Raise exception if ``Shot.has_audio`` or the shot has an x-sheet task - and no audio file can be found.
##
##	::
##
##	   create_take('my_movie', 'q001', 'q001_s001', 'anim', 1)
##
##	   my_movie/footage/q001/takes/q001_s001.dgn/q001_s001_Take_anim-t1/Desktop.ini
##	   my_movie/footage/q001/takes/q001_s001.dgn/q001_s001_Take_anim-t1/q001_s001_anim-t1_X1
##	   my_movie/footage/q001/takes/q001_s001.dgn/q001_s001_Take_anim-t1/q001_s001_anim-t1_X1/Desktop.ini
##	   my_movie/footage/q001/takes/q001_s001.dgn/q001_s001_Take_anim-t1/take.xml
##	"""
##	# resolve here
##	if isinstance(arg1, basestring):
##		projectname = arg1
##	else:
##		projectname = arg1['projectname']
##	paths = paths or take_paths.get_paths(projectname, seqname, shotname,
##		                                  layer, takenum)
##	args = locals().copy()
##
##	create_scene_folder(paths['scene'])
##	create_take_folder(paths=paths)
##	write_take_xml(paths['take'], **args)
##	return paths['take']


def create_scene_folder(scenedir, folder_icon=dconfig.DESKTOP_INI):
	"""Create the main *.dgn* folder, without any takes."""
	scenedir = Path(scenedir).mkdir()
	return scenedir

# todo: Should this be called w specific paths, or just path dict?
def create_take_folder(arg1='', seqname='', shotname='',
                       layer='', takenum=1, exposure_num=1,
                       paths=None,
                       folder_icon=dconfig.DESKTOP_INI, **swallow):

	"""Create a take folder. This includes the default Dragon folder structure and
	*desktop.ini* files. The *take.xml* file is not created - use ``write_take_xml()``
	or ``create_take()`` for that.
	::

	   create_take_folder('my_movie', 'q001', 'q001_s001', 'anim', 1)

	   # resulting files (example):
	   my_movie/footage/q001/takes/q001_s001.dgn/q001_s001_Take_anim-t1/Desktop.ini
	   my_movie/footage/q001/takes/q001_s001.dgn/q001_s001_Take_anim-t1/q001_s001_anim-t1_X1
	   my_movie/footage/q001/takes/q001_s001.dgn/q001_s001_Take_anim-t1/q001_s001_anim-t1_X1/Desktop.ini
	"""
	paths = paths or take_paths.get_paths(projectname, seqname, shotname,
		                                  layer, takenum, exposure_num)

	create_scene_folder(paths['scene_dir'], folder_icon)

	"""
	STUPID DRAGON SHIT
	if folder_icon:
		Path(paths['take_dir'], 'Desktop.ini').write(xml_template.DESKTOP_INI_TAKE)
		Path(paths['exposure_dir'], 'Desktop.ini').write(xml_template.DESKTOP_INI_FRAME)
		os.system('attrib +s "%s"' % paths['take_dir'])
		os.system('attrib +s "%s"' % paths['exposure_dir'])
	else:
	"""
	paths['take_dir'].mkdir()
	paths['exposure_dir'].mkdir()
	return paths['take_dir']

"""
shot   pre_silence  head   cut_in   cut_out   tail   post_silence
1      10           0      11 (0)   111 (100) 10     0
2      0            10     11 (0)   111 (100) 10     0
3      0            10     11 (0)   111 (100) 0      10

('shot,take_in,pre_silence,head,cut_in,cut_out,tail,post_silence,take_out,'
'length_shot,length_take,length_audio').split(',')

"""

def create_audio(projectname, seqname):
	import qshot.programs.dragon.export_audio as aud
	aud.main(projectname, seqname)

"""
##def create_xsheets(projectname='', seqname='', shotname='',
##                  paths=None,
##                  overwrite=False, db=True, **swallow):
##	from qshot.api._base import resolve_entity
##	reload(take_paths)
##
##	shot = _resolve_first_arg(arg1, seqname, shotname, **swallow)
##	cut
##
##	if not shot.audio_file or overwrite:
##		create_audio(shot.projectname, shot.seqname)
##		#raise OSError('audio does not exist') # hack
##
##	paths = paths or take_paths.get_paths(shot.projectname, shot.seqname,
##	                                      shot.code, **swallow)
##	audio = shot.audio_file
##	audio_length = int((audio.length / 24.0) * 1000000)
##
##	#(takedir, length, head=0, tail=0,
##	# audio='', audio_length=0, overwrite=False, **swallow):
##
##	# AUDIO HELL
##	write_take_xml(takedir = paths['xsheet'],
##	               take_in = 1,
##		           take_out = audio.length + post_silence,
##		           head = audio.head,
##		           tail = audio.tail,
##		           audio_file = audio.path,
##		           audio_length = audio_length,
##		           overwrite = True)
##	return Path(paths['xsheet'])


def create_xsheets(projectname='', seqname='', shotname='',
                  audio_file = '',
                  audio_length = 0,
                  fps=24,
                  overwrite=False, db=True, **swallow):
	from qshot.api._base import resolve_entity
	reload(take_paths)

	shot = _resolve_first_arg(arg1, seqname, shotname, **swallow)
	cut

	if not Path(audio_file).exists():
		raise OSError('audio does not exist')

	paths = paths or take_paths.get_paths(shot.projectname, shot.seqname,
	                                      shot.code, **swallow)
	#audio = shot.audio_file
	audio_length = int((audio.length / float(fps))) * 1000000)

	#(takedir, length, head=0, tail=0,
	# audio='', audio_length=0, overwrite=False, **swallow):

	# AUDIO HELL
	write_take_xml(takedir = paths['xsheet'],
	               take_in = 1,
		           take_out = audio_length,
		           head = audio.head,
		           tail = audio.tail,
		           audio_file = audio.path,
		           audio_length = audio_length,
		           overwrite = True)
	return Path(paths['xsheet'])
"""

##def create_xsheets(xsheet_path=None,
##                   is_xsheet = False,
##                   #layer = '',
##                   #takenum = 1,
##                   #exposure_num = 1,
##
##                   #include_audio = None,
##                   #copy_xsheet = None,
##                   audio_shot = '',
##                   length_audio = 0,
##                   pre_silence = 0,
##                   #shot_audio_in = 0,
##                   #shot_audio_out = -1,
##
##                   #take_in = 1,
##                   shot_in = -1,
##                   shot_out = -1,
##                   #tail = dconfig.TAIL,
##                   #post_silence = 0,
##                   take_out = -1,
##                   fps = 24,
##                   #paths = None,
##                   overwrite=False,
##                   backup= False,
##                   callback=None,
##                   **swallow):
##
##	if not Path(audio_shot).exists():
##		#if callback:
##		#	return error_callback('Audio file missing: %s' % Path(audio_shot).name)
##		raise OSError('Audio file missing: %s' % Path(audio_shot).name)
##
##	return write_take_xml(**locals())
####	length_audio_ms = int((length_audio / float(fps)) * 1000000)
####	pre_silence_ms = int((pre_silence / float(fps)) * 1000000)
####
####	xml = Path(xsheet_takedir, 'take.xml')
####	if not overwrite and xml.exists():
####		if error_callback:
####			return error_callback('Error: %s already exists' % xml.parent.name)
####		raise OSError('%s already exists' % xml.parent.name)
####
####	text = xml_template.take_xml(endFrame    = take_out,
####	                    clipLength  = length_audio_ms,
####	                    shot_in     = shot_in,
####	                    shot_out    = shot_out,
####	                    soundFile   = audio_shot,
####	                    microsecondOffset = pre_silence_ms)
####	xml.write(text)
####	return xml

##
##def create_xsheet_tasks(shots):
##	shots


def create_xsheets(xsheet_path,
                   is_xsheet = False,
                   #layer = '',
                   #takenum = 1,
                   #exposure_num = 1,

                   #include_audio = None,
                   #copy_xsheet = None,
                   audio_shot = '',
                   length_audio = 0,
                   pre_silence = 0,
                   #shot_audio_in = 0,
                   #shot_audio_out = -1,

                   #take_in = 1,
                   shot_in = -1,
                   shot_out = -1,
                   #tail = dconfig.TAIL,
                   #post_silence = 0,
                   take_out = -1,
                   fps = 24,
                   #paths = None,
                   #overwrite=False,
                   backup = False, # DEPRECATE THIS?
                   callback=None,
                   shot = None,
                   overwrite = False,
                   **swallow):
	if length_audio:
		length_audio_ms = int((length_audio / float(fps)) * 1000000)
		pre_silence_ms = int((pre_silence / float(fps)) * 1000000)
	else:
		length_audio_ms = 0
		pre_silence_ms = 0

	# cheap butt hack for audio
	if '%s' in audio_shot:
		audio_shot = audio_shot % 'Vo'

	# Backup any existing xsheet
	xsheet_path = Path(xsheet_path)
	backupfile = ''
	if xsheet_path.exists():
		if overwrite:
			if backup:
				backupfile = Path(xsheet_path.parent, '_xsheet_backup',
					              'take.xml_'+xsheet_path.modified().filename)
				if not backupfile.exists():
					xsheet_path.rename(backupfile)
		elif callback:
			callback('warn', 'Already exists: %s' % xsheet_path.parent.name)
			return xsheet_path

	args = {'endFrame'    : take_out,
	        'clipLength'  : length_audio_ms,
	        'shot_in'     : shot_in,
	        'shot_out'    : shot_out,
	        'soundFile'   : audio_shot,
	        'microsecondOffset': pre_silence_ms}

	text = xml_template.take_xml(**args)
	xsheet_path.write(text)
	args.update({
	    'backupfile': backupfile,
	    'xml': text
	    })
	if callback:
		callback('info', 'Created %s' % xsheet_path.parent.name)
		_create_xsheet_record(shot, xsheet_path, args)
	return xsheet_path


write_take_xml = create_xsheets

def _create_xsheet_record(shot, xsheet_path, data, commit=True):
	from qshot.sql.model import Activity
	shot.xsheet_created = xsheet_path.created().datetime

	lines = []
	for x in data['xml'].split('\n'):
		if '<scen:channels' not in x:
			lines.append(x)
	data['xml'] = 'u\n'.join(lines)

	name = 'Created Xsheet for %s/%s' % (shot.projectname, shot.code)
	data['xsheet_path'] = xsheet_path
	text = ('<b>shot in/out:</b> {shot_in}/{shot_out}</b> - <b>take end:</b> {endFrame} - <b>length:</b> {clipLength}<br>'
	        '{xsheet_path}').format(**data)

	data['qshot_environment'] = qshot.get_environment(sys_path=False)
	activity = 	Activity('Created Xsheet for %s/%s/%i' % (shot.projectname, shot.code, shot.id),
	                    name = 'Created Xsheet',
	                    project_id = shot.project_id,
	                    projectname = shot.projectname,
	                    shotname = shot.code,
	                    shot_id = shot.id,
	                    entity_code = shot.code,
	                    entity_type = 'Shot',
	                    entity_id = shot.id,
	                    text = xsheet_path,
	                    data = data)
	activity.add_to_session()
	if commit:
		shot.commit()
	return activity


if __name__=='__main__':
	project, seqname, shotname, layer, takenum, exposure_num = (
	    'solan2','q164.0','q164.0_s001.0','suppe',1,1)
	create_take_db(project, seqname, shotname, layer, takenum, exposure_num)
