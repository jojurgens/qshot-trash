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


def create_take_db(arg1, seqname='', shotname='',
                   layer='', takenum=1, exposure_num=1,
                   animator='', lighting_camera='', camera_assistant='',
                   lens='', camera='', comment='', aperture='', shutter='', iso='',
                   paths = None,
                   overwrite=False,
                   include_audio = None,
                   copy_xsheet = None,
                   require_audio = False,
                   local_shoot = False,
                   hostname = None,
                   **swallow):
	"""
	Calls ``create_take()`` with database values for given shot. Saves a ``Take``
	record to the database.

	:param bool overwrite:      Overwrite any existing *take.xml* file.
	:param bool require_xsheet: Raise exception if ``Shot.has_audio`` is True and no x-sheet file can be found.
	:param bool require_audio:  Raise exception if ``Shot.has_audio`` or the shot has an x-sheet task - and no audio file can be found.
	"""
	loc = locals().copy()
	import qshot.programs.dragon.cuts as take_cuts

	shot = _resolve_first_arg(arg1, seqname, shotname,
	                          joinedload=['audio_file', 'tasks', 'takes'],
	                          **swallow)

	paths = paths or \
	    take_paths.get_paths(shot.projectname, shot.seqname, shot.code, layer, takenum,
	                         local_shoot=local_shoot,  hostname=hostname)

	# Fetch shotlist from Qshot, and extract all data that may be required to
	# create a take, including heads and tail, audio, etc.
	cutlist = take_cuts.get_cutlist(shot.projectname, shot.seqname)
	cut = [c for c in cutlist if c['shotname'] == shot.code][0]

	#---------------------------------------------------------------------------
	# AUDIO/XSHEET (not needed on kardemommeby)
	if shot.projectname != qshot.KARDEMOMMEBY:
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
	#---------------------------------------------------------------------------

	args = locals().copy()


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
		if isinstance(result, Exception):
			return

	# Run scan_scene right away after creating folders, in order to create the
	# actual take. This is just a dirty old hack.
	import qshot.programs.dragon.scan_scene as scan
##	if CONFIG.reload_dragon:
##		reload(scan)

	# TODO: Dont use resolve_takedata_from_path - just pass the exact values
	takedata = take_paths.resolve_takedata_from_path(paths['take_dir']) # fixme: resolves takenum wrong

	# Scan the take in order to create actual Take database record. This is kinda ugly
	# No, seriously, it's VERY ugly! Gotta fix this - NO WAIT, IT'S BRILLIANT - not having the take in db will help us when connection to db fails (stupid 5g)
	take = scan.scan_takedir(takedata, local_shoot=local_shoot, refresh_thumbnail=False, commit=True)

	# Collect some data that will be stored in the qshot.json file, in the same location as the take.xml file
	data = {
		'project': qshot._entity_hash(shot.project),
		'shot': qshot._entity_hash(shot),
		'take': qshot._entity_hash(take),
		'layer': layer,
		'takenum':  takenum
		}

	# Add more data to the take. Doing it here makes no sense whatsoever
	for key, value in (('animator',animator),
	                   ('lighting_camera',lighting_camera),
	                   ('camera_assistant',camera_assistant),
	                   ('lens',lens),
	                   ('iso',iso),
	                   ('aperture', aperture),
	                   ('shutter', shutter),
	                   ('camera',camera),
	                   ('comment',comment)):
		if value:
			setattr(take, key, value)
		data[key] = value

	# Write the qshot.json metadata file
	import json
	metafile = paths['xml'].parent / 'qshot.json'
	with open(metafile, 'w') as f:
		json.dump(data, f)

	return take

"""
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
"""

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
##	paths['take_dir'].mkdir()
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
	import qshot.programs.dragon.sm_export_audio as sm_export_audio
	sm_export_audio.main(projectname, seqname)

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
                   dry_run = False,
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
		else:
			if callback:
				callback('warn', 'Already exists: %s' % xsheet_path.parent.name)
			return xsheet_path

	args = {'projectname': shot.projectname,
			'endFrame'    : take_out,
	        'clipLength'  : length_audio_ms,
	        'shot_in'     : shot_in,
	        'shot_out'    : shot_out,
	        'soundFile'   : audio_shot,
	        'microsecondOffset': pre_silence_ms}

	text = xml_template.take_xml(**args)

	if not dry_run:
		# Create or overwrite the take.xml file
		xsheet_path.write(text)

	args.update({
	    'backupfile': backupfile,
	    'xml': text
	    })
	if callback:
		callback('info', 'Created %s' % xsheet_path.parent.name)
	if not dry_run:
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
