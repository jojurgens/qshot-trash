"""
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
from qshot import Path
from qshot.programs.dragon import HEAD, TAIL, DESKTOP_INI
import qshot.programs.dragon.path_template as tpl
import qshot.programs.dragon.paths as take_paths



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
		shot = resolve_entity('Shot', shotname, arg1, joinedload=['audio_file'])
	return shot


def create_take_db(arg1, seqname='', shotname='',
                   layer='', takenum=1, exposure_num=1,
                   overwrite=False,
                   require_xsheet=False,
                   require_audio=False, **swallow):
	"""
	Calls ``create_take()`` with database values for given shot. Saves a ``Take``
	record to the database.

	:param bool overwrite:      Overwrite any existing *take.xml* file.
	:param bool require_xsheet: Raise exception if ``Shot.has_audio`` is True and no x-sheet file can be found.
	:param bool require_audio:  Raise exception if ``Shot.has_audio`` or the shot has an x-sheet task - and no audio file can be found.
	"""
	loc = locals().copy()
	del(loc['arg1'])
	import qshot.api.take as take_api

	shot = _resolve_first_arg(arg1, seqname, shotname, **swallow)
	audio = shot.audio_file

	take = create_take(shot, **loc)

	takedata = take_paths.resolve_takedata_from_path(paths['exposure'])

	import qshot.api.take as take_api
	take = take_api.create_if(**takedata)
	return take


def create_take(arg1, seqname='', shotname='', paths=None,
                layer='', takenum=1, exposure_num=1,
                fps = 24,
                frames = 24,
                head = 10,
                tail = 10,
                audio = '',
                audio_length = 0,
                overwrite = False,
                folder_icon = DESKTOP_INI,
                require_xsheet = False,
                require_audio = False,
                **swallow):
	"""Eh... create a take?

	:param bool overwrite:      Overwrite any existing *take.xml* file.
	:param bool require_xsheet: Raise exception if ``Shot.has_audio`` is True and no x-sheet file can be found.
	:param bool require_audio:  Raise exception if ``Shot.has_audio`` or the shot has an x-sheet task - and no audio file can be found.

	::

	   create_take('my_movie', 'q001', 'q001_s001', 'anim', 1)

	   my_movie/footage/q001/takes/q001_s001.dgn/q001_s001_Take_anim-t1/Desktop.ini
	   my_movie/footage/q001/takes/q001_s001.dgn/q001_s001_Take_anim-t1/q001_s001_anim-t1_X1
	   my_movie/footage/q001/takes/q001_s001.dgn/q001_s001_Take_anim-t1/q001_s001_anim-t1_X1/Desktop.ini
	   my_movie/footage/q001/takes/q001_s001.dgn/q001_s001_Take_anim-t1/take.xml
	"""
	# resolve here
	if isinstance(arg1, basestring):
		projectname = arg1
	else:
		projectname = arg1['projectname']
	paths = paths or take_paths.get_paths(projectname, seqname, shotname,
		                                  layer, takenum)
	args = locals().copy()

	create_scene_folder(paths['scene'])
	create_take_folder(paths=paths)
	write_take_xml(paths['take'], **args)
	return paths['take']



def create_scene_folder(scenedir, folder_icon=DESKTOP_INI):
	"""Create the main *.dgn* folder, without any takes."""
	scenedir = Path(scenedir).mkdir()
	if folder_icon:
		Path(scenedir, 'Desktop.ini').write(tpl.DESKTOP_INI_SCENE)
		os.system('attrib +s "%s"' % scenedir)
	return scenedir


def create_take_folder(arg1='', seqname='', shotname='', paths=None,
                       layer='', takenum=1, exposure_num=1,
                       folder_icon=DESKTOP_INI, **swallow):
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

	create_scene_folder(paths['scene'], folder_icon)

	if folder_icon:
		Path(paths['take'], 'Desktop.ini').write(tpl.DESKTOP_INI_TAKE)
		Path(paths['exposure'], 'Desktop.ini').write(tpl.DESKTOP_INI_FRAME)
		os.system('attrib +s "%s"' % paths['take'])
		os.system('attrib +s "%s"' % paths['exposure'])
	else:
		paths['take'].mkdir()
		paths['exposure'].mkdir()
	return paths['take']

"""
shot   pre_silence  head   cut_in   cut_out   tail   post_silence
1      10           0      11 (0)   111 (100) 10     0
2      0            10     11 (0)   111 (100) 10     0
3      0            10     11 (0)   111 (100) 0      10

('shot,take_in,pre_silence,head,cut_in,cut_out,tail,post_silence,take_out,'
'length_shot,length_take,length_audio').split(',')

"""

def create_audio(projectname, seqname):
	import qshot.programs.dragon.solan_audio as aud
	reload(aud)
	aud.main(projectname, seqname)

"""
##def create_xsheet(projectname='', seqname='', shotname='',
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


def create_xsheet(projectname='', seqname='', shotname='',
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

def create_xsheet(projectname, seqname, shotname,
                  takedir = '',
                  audio_shot = '',
                  length_audio = 0,
                  pre_silence = 0,
                  head = HEAD,
                  take_in = 1,
                  shot_audio_in = 0,
                  #shot_audio_out = -1,
                  shot_in = -1,
                  shot_out = -1,
                  tail = TAIL,
                  post_silence = 0,
                  take_out = -1,
                  fps = 24,
                  paths = None,
                  overwrite=False, **swallow):

	paths = paths or take_paths.get_paths(projectname, seqname, shotname)
	takedir = takedir or paths['xsheet']
	if not Path(audio_shot).exists():
		raise OSError('audio does not exist')


	#audio = shot.audio_file
	length_audio = int((length_audio / float(fps)) * 1000000)

	#(takedir, length, head=0, tail=0,
	# audio='', audio_length=0, overwrite=False, **swallow):

	# AUDIO HELL
	write_take_xml(takedir = takedir,
	               take_in = take_in,
		           take_out = take_out,
		           head = head,
		           tail = tail,
		           audio_file = audio_shot,
		           audio_length = length_audio,
		           overwrite = True)
	return Path(paths['xsheet'])

def write_take_xml(takedir, take_in, take_out,
                   head=0, tail=0,
                   audio_file='', audio_length=0,
                   overwrite=False, **swallow):
	# check for existing xsheet if this is an anim take. If it exists, make a
	# copy of that rather than creating a new take.xml

	xml = Path(takedir, 'take.xml')
	if not overwrite and xml.exists():
		raise OSError('%s already exists'%xml)
	text = tpl.take_xml(endFrame = take_out,
	                    clipLength = audio_length,
	                    cut_in = (0, head+1)[head>0],
	                    cut_out = frames-tail,
	                    soundFile = audio_file)
	xml.write(text)
	return xml


if __name__=='__main__':
	from qshot.sql.model import Shot
	shots = Shot.find(Shot.projectname=='solan2',
	                  Shot.seqname=='q349.8')
	cutlist = []
	for i, s in enumerate(shots):
		cut = get_frameshit(s.cut_duration,
		                    is_first = (i==0),
		                    is_last = (i==len(shots)-1))
		cut['shot'] = s.code
		cut['shot_in'] = s.cut_in
		cut['shot_out'] = s.cut_out
		cutlist.append(cut)

	import qshot.lib.prettytable
	headers = ('shot,shot_in,shot_out,take_in,pre_silence,head,cut_in,cut_out,tail,post_silence,take_out,'
	           'length_shot,length_take,length_audio').split(',')
	table = qshot.lib.prettytable.PrettyTable(headers)
	for h in headers:
		table.align[h] = 'r'
	for cut in cutlist:
		row = [cut[k] for k in headers]
		table.add_row(row)
	print table