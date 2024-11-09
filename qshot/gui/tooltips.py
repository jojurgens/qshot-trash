from qshot.qsix import basestring

import re as _re
_DEV = 'qshot-dev' in __file__ # ok

#--------------------------------------------------
take_beyond_compare = """
Compare the contents of the local shoot folder with
what's on the server. You need to install BeyondCompare
for this to work."""[1:]

if _DEV:
	take_beyond_compare = '<b>TakeMenu.beyond_compare > qshot.apps.sm.footage.move_takes.beyond_compare</b> - ' + take_beyond_compare

show_row_history = 'Show database log for selected row'
show_column_history = 'Show database log for selected row/column'
#--------------------------------------------------

take_refresh_take_data = """
Count files on disk and get the number of frames
currently in the Xsheet. Also generates thumbnail
the first time it is run on a take.

If the number of files on disk hasn't changed, Qshot
will assume that the take hasn't changed, and cancel
the update for that take. Use <i>Force Refresh Take Data</i>
to update the take info and the thumbnail no matter what."""[1:]
if _DEV:
	take_refresh_take_data = '<b>TakeMenu.scan_scene > qshot.apps.sm.footage.scan_scene</b> - ' + take_refresh_take_data

#--------------------------------------------------

take_submit_denoise = """
Submit a denoise job to Qube, using Nuke 9 with J-Ops.
The frames are resized to 2k."""[1:]

take_submit_denoise_5k = """
Submit a denoise job to Qube, using Nuke 9 with J-Ops.
The frames are not resized."""[1:]
if _DEV:
	take_submit_denoise    = '<b>TakeMenu.submit_denoise > take_actions.submit_denoise > qshot.apps.sm.denoise</b> - ' + take_submit_denoise
	take_submit_denoise_5k = '<b>TakeMenu.submit_denoise > take_actions.submit_denoise > qshot.apps.sm.denoise</b> - ' + take_submit_denoise_5k

take_submit_denoise_clip = take_submit_denoise
take_submit_denoise_clip_5k = take_submit_denoise
#--------------------------------------------------

take_check_conform = """
Compares the number of frames in the xsheet to the
number of files on disk. If the number is the same -
and the frames are in the correct order in the xsheet -
Qshot considers it as conformed - whether or not
conform has actually been run inside Dragonframe."""[1:]
if _DEV:
	take_check_conform = '<b>TakeMenu.check_conform > take_actions.check_conform</b> - ' + take_check_conform

#--------------------------------------------------

take_open_dragon_folder = """
Open the DragonFrame dgn folder. This will open the
shooting folder on the SMunit, or the version on the
server if the take has been copied/moved there."""[1:]
if _DEV:
	take_open_dragon_folder = ('<b>signal open_dir_signalBanana > EntityPage.cmd_open_dir'
	                           '> QshotApp.open_dir</b> - ') + take_open_dragon_folder

#--------------------------------------------------

take_copy_take = """
Copy the take from the local shooting folder to its
permanent location on the server. The local version
of takes are deleted manually at a later date.

Please note that if you do any further shooting on
takes that have been copied to the server, this may
cause a lot of problems. Talk to Jo first if you
absolutely have to. (Creating new local takes is okay)"""[1:]
if _DEV:
	take_copy_take = '<b>TakeMenu.move_to_server > qshot.apps.sm.footage.move_takes.submit_move_job</b> - ' + take_copy_take

#--------------------------------------------------

take_wipe_selected = """
Load two selected takes in Rv with Stack view active.
Use the wipe tool to switch between the two"""[1:]
if _DEV:
	take_wipe_selected = '<b>take_actions.rv_compare</b> - ' + take_wipe_selected

#--------------------------------------------------

take_denoise_cleanup = """
Load the denoise and cleanup versions of selected take
in Rv with Stack view active. Use the wipe tool to
switch between the two"""[1:]
if _DEV:
	take_denoise_cleanup = '<b>take_actions.rv_compare</b> - ' + take_denoise_cleanup

#--------------------------------------------------
take_import = "Import footage from another take folder into selected take"

#--------------------------------------------------

version_wipe_selected = """
Load two selected versions in Rv with Stack view active.
Use the wipe tool to switch between the two"""[1:]

#--------------------------------------------------
version_move_files = """
Move all version files to the archive server. The files will
no longer be backed up, so only do this with material you're
relatively certain that you can live without if they're lost.
However - unlike purged versions - the material *will* be
archived on tape when the project is done"""[1:]

#--------------------------------------------------
version_purge_files = """
Move all files belonging to this version to the archive server.
The files will no longer be backed up, and will be permanently
deleted at some point during production. They will *not* be
archived on tape"""[1:]

#--------------------------------------------------
version_duplicate = """
Create a copy of the selected version and assign it to a shot.
You may need to edit the Source In/Out values on the new version
to make it match the parent shot"""[1:]

#--------------------------------------------------
delete_entity = """
Remove the selected entities from the database. Files on
disk are not affected. This can NOT be undone.

Any child entities will also be removed. For example, when
deleting shots - tasks, notes, gallery items and versions
linked to that shot will be deleted. When deleting sequences,
all shots will be deleted as well."""[1:]

#--------------------------------------------------
delete_shot = """
Remove the selected entities from the database. Files
on disk are not affected. Tasks, notes, gallery items
and versions linked to the shots will also be deleted.

This can NOT be undone!"""[1:]

#--------------------------------------------------
purge_shot = """
Move the selected shots to the 'Solan3 Purgatory'
project. This can only be undone with great difficulty
and a lot of swearing, so be careful."""[1:]

#--------------------------------------------------
version_load_all_shotversions = """
Load all versions belonging to the same shot
as the selected one. This activates 'Custom Filters', which
can be disabled by pressing Escape, or unchecking
the checkbox in the left sidebar"""[1:]


#--------------------------------------------------
version_jump_to_shotlist = """
Go to the Shot page and load the shots
that are parents of currently selected
versions. """[1:]

shot_load_all_shots_in_seq = """
Set the sequence filter box to show the sequences
that the currently selected shots belong to"""[1:]

play_neighbors = """
Play the selected shot together with the shots before and after"""[1:]
# -----------------------------

export_editorial_movs = """
Submit version movs to feature/movies older. These are normally run
automatically, so this is just in case and mainly for Lars Petter"""
# -----------------------------


create_custom_task = """
Create custom tasks that are NOT linked to a
specific shot or asset.  To create the default
tasks for each entity/step, use the task columns
on the Asset and Shot pages."""[1:]


qube_interrupt = """
Forces running jobs back to pending state without waiting for frames to finish."""[1:]

qube_block = """
Set job state to blocked."""[1:]

qube_unblock = """
Set job state to pending."""[1:]

##shot_sidebar_shotdata_textsearch = """
##Search for text in given field.
##<ul>
##<li>Use * for wildcards - for example <i>L*dvig<i>.</li>
##<li>Enter * to search for all shots with any text in selected field.</li>
##<li>Enter / to search for all shots with no text in selected field.</li>
##</ul>
##"""[1:]

shot_sidebar_shotdata_textsearch = """
Search for text in given field.
<br>
<br> - Use * for wildcards - for example <i>N:/*asset<i>.
<br> - Enter * to search for all shots with any text in selected field.
<br> - Enter / to search for all shots with no text in selected field.
"""[1:]

slate_merge = """
Merge the selected slates into one. If one slate has takes already, that one will be used as the new merged slate.
Shots assigned to the other slates will be assigned to the merged slate, and the original slates will be deleted."""



class COLUMNS:
	class Shot:
		cut_duration = ('The length of the shot in frames, excluding handles.',
		                'This is set automatically whenever Cut In/Out is changed')

		seconds = ('The length of the shot in seconds (at 24 fps), excluding handles.',
		           ' This is set automatically whenever Cut In/Out is changed')

		cut_in =  ('The start frame of the shot - relative to the frame numbers in the source footage.',
		           ' This number is used on all image sequences.',
		           (' On 3d productions that use the Camera Sequencer in Maya, this is'
		            ' the same as the frame numbers in the Maya timeline. The first shot in each'
		            ' sequence will have usually have <i>Cut In</i> 1001 and <i>Edit In</i> 0'))

		cut_out =  ('The end frame of the shot - relative to the frame numbers in the source footage.',
		            (' On 3d productions that use the Camera Sequencer in Maya, this is the same as'
		             ' the frame numbers in the Maya timeline. The first shot in each'
		             ' sequence will have usually have <i>Cut In</i> 1001 and <i>Edit In</i> 0'))

		edit_in = ('The start frame of the shot, relative to the whole sequence or movie. ',
		           ('On 3d productions that use the Camera Sequencer in Maya, '
		            'this is the same as the frame numbers in the Sequencer timeline. The first shot in each '
		            'sequence will have usually have <i>Cut In</i> 1001 and <i>Edit In</i> 0'))

		edit_out = ('The end frame of the shot, relative to the whole sequence or movie. ',
		           ('On 3d productions that use the Camera Sequencer in Maya, '
		            'this is the same as the frame numbers in the Sequencer timeline. The first shot in each '
		            'sequence will have usually have <i>Cut In</i> 1001 and <i>Edit In</i> 0'))
		version_latest = ('The most recent playblast/render of the shot, depending on what '
		                  'is set in the Playback Step menu. This decides which version is loaded in Rv.'
		                  'If a specific step is selected, this column will display the newest version '
		                  'for that step.  If playback is set to Date, Qshot will simply load the '
		                  'most recent version, no matter which step. If it is set to Step, Qshot will '
		                  'use the highest step for which a version exists, even if newer version exist for lower steps')

	class Task:
		bid_days    = 'The estimated time each task should take'
		days_adjust = 'Adds or subtracts time from the Bid Days value'
		worked      = 'The number of days that has been spent on a task'
		remaining   = 'The number of scheduled days that remain on a task step'

		all_sched_columns = """<hr><b>Bid Days:</b><br>
The estimated time each task should take. For shot tasks, this indicates the
total amount of work for the entire sequence - not each individual shot. This
estimate is usually made by the production manager.
<br>
<br>
<b>Days Adjust:</b><br>
Adds or subtracts time from the Bid Days value. The total amount of time given
to a task is <i>Bid Days + Days Adjust.</i><br>
<br>
<br>
<b>Worked Days:</b>
The number of days that has been spent on a task  - or on the corresonding
step for <i>all</i> shots in a sequence. These numbers are extracted from Tripletex.

<b>Remaining Days:</b>
The number of days that remain on a task step - or on that step for <i>all</i> shots in a
sequence. This is calculated by subtracting the number of <i>Worked</i>
days from the value of <i>Bid Days + Days Adjust.</i>.
"""
class ProjectColumns:
	path_root = """
The project root folder. Equivalent to the PROJECTDIR environment variable.
This should be the folder where the asset, footage, output, etc folders are located.
This is set as the project's PROJEDTDIR variable.""".strip()
	projectunc = "UNC equivalent to path_root. This is set as the projects's PROJECTUNC environment variable"
	path_unc = "UNC equivalent to path_root. This is set as the projects's PROJECTUNC environment variable"
	maya_version = 'Value for MAYA_VERSION environment variable'


def strip_html(text):
	text = text.replace('<br>', ' -- ')
	text = text.replace('<li>', ' -- ')
	import re
	return re.sub('<[^<]+?>', ' ', text)

from qshot.lib.helpers import wordwrap
for k, v in globals().copy().items():
	if isinstance(v, basestring):
		globals()[k] = wordwrap(v, 50, True)

class ColumnTips:
	class _tip(object):
		@classmethod
		def get(cls, name):
			text = getattr(cls, name, '')
			if text:
				text1 = '\n'.join([line.strip() for line in text.split('\n')])
				text2 = text.replace('\n\n', '@#@').replace('\n', ' ')
				#text2 = _re.sub(r"(?<!\n)\n(?!\n)", " ", text1b)
				text3 = _re.sub(r"\s+", " ", text2).replace('@#@', '<br><br>')
				return text3
			return ''

	class Shot(_tip):
		sec_per_day = """Estimate the number of seconds per day for animating
		this shot. This number is used to alculate the number of bid days for
		the shot/sequence."""

		sec_per_day_layout = sec_per_day.replace('animating', 'doing layout on')

		anim_days = """Automatically calculated number that shows how long one
		would expect it to take to animate this shot - based on estimated
		seconds per day divided by shot length"""

		_editorial = """
			The in/out points of the shot.
			<br><br>
			On 3d productions that use the Camera Sequencer in Maya, Cut In/Out is
			equivalent to the frame numbers in the Maya timeline - while Edit in/Out
			match the frame numbers in the Premiere editorial project. The frame
			numbers used when rendering and comping usually match the Cut In/Out values.
			<br><br>
			The first shot in each sequence will have usually have <i>Cut In</i> 1001 and <i>Edit In</i> 0"""
			##source_in | <-------------------------------------------------------------------------------> | source_out
			##  head_in |----> <-------cut_in  --------------------------------------  cut_out-----> | <----| tail_out
			##		  |      <-------edit_in --------------------------------------  edit_out----->|
			##					   |--------------|------------------------------------------------|-------------|
			##					   |--------------|------------------------------------------------|-------------|"""
		cut_in = cut_out = edit_in = edit_out = _editorial

		cut_duration = """
		The length of the shot in frames, excluding handles.
		This is set automatically whenever Cut In/Out is changed"""

		seconds = """
		The length of the shot in seconds, excluding handles.
		This is set automatically whenever Cut In/Out is changed"""

		dialogue_english ="""
		The shot's dialogue. This is extracted from the Dragon xsheet"""

		sched_unit =  """
		The unit that the shot is supposed to be shot in."""

		sched_date = """
		The date that the shot is supposed to start shooting.
		This may be different from the <i>Shoot Started</i>,
		which is set automatically when the first frame is taken"""

		shoot_week = """
		The date that the shot is supposed to start shooting.
		This is set by Hugo in the Schedule editor.
		This may be different from the <i>Shoot Started</i>,
		which is set automatically when the first frame is taken"""

		comp_week = """
		The week that the comp was finished. This must be set manually"""

		shoot_started = """
		The time the <b>first</b> frame was taken on the shot.
		This is set automatically by Qshot, and should not be confused
		with <i>Scheduled Start</i>, which is set by Hugo"""

		shoot_finished = """
		The time the <b>last</b> frame was taken the shot."""

		version_latest = """
		The most recent playblast/render of the shot, depending on what
		is set in the Playback Step menu. This decides which version is loaded in Rv.
		If a specific step is selected, this column will display the newest version
		for that step. If playback is set to Date, Qshot will simply load the
		most recent version, no matter which step. If it is set to Step, Qshot will
		use the highest step for which a version exists, even if a newer version exist
		for lower steps"""

		scenename = 'The Maya scene file that contains this shot'

	class Task(_tip):
		_bid_days = """
		The estimated time each task should take. For shot tasks, this indicates the
		total amount of work for the entire sequence - not each individual shot. This
		estimate is usually made by the production manager."""

		_days_adjust  = """
		Adds or subtracts time from the Bid Days value. The total amount of time given
		to a task is <i>Bid Days + Days Adjust.</i>"""

		_worked = """
		The number of days that has been spent on a task  - or on the corresonding
		step for <i>all</i> shots in a sequence."""

		_remaining = """
		The number of days that remain on a task step - or on that step for <i>all</i> shots in a
		sequence. This is calculated by subtracting the number of <i>Worked</i>
		days from the value of <i>Bid Days + Days Adjust.</i>.
		"""

		bid_days = ('<hr>'
			'<b><font color=red>Bid Days:</font></b><br>{_bid_days}<br><br>'
			'<b>Days Adjust:</b><br>{_days_adjust}<br><br>'
			'<b>Worked Days:</b><br>{_worked}<br><br>'
			'<b>Remaining Days:</b><br>{_remaining}').format(**locals())

		days_adjust = ('<hr>'
			'<b>Bid Days:</b><br>{_bid_days}<br><br>'
			'<b><font color=red>Days Adjust:</font></b><br>{_days_adjust}<br><br>'
			'<b>Worked Days:</b><br>{_worked}<br><br>'
			'<b>Remaining Days:</b><br>{_remaining}').format(**locals())

		worked = ('<hr>'
			'<b>Bid Days:</b><br>{_bid_days}<br><br>'
			'<b>Days Adjust:</b><br>{_days_adjust}<br><br>'
			'<b><font color=red>Worked Days:</font></b><br>{_worked}<br><br>'
			'<b>Remaining Days:</b><br>{_remaining}').format(**locals())

		remaining = ('<hr>'
			'<b>Bid Days:</b><br>{_bid_days}<br><br>'
			'<b>Days Adjust:</b><br>{_days_adjust}<br><br>'
			'<b>Worked Days:</b><br>{_worked}<br><br>'
			'<b><font color=red>Remaining Days:</font></b><br>{_remaining}').format(**locals())

		_scheduling  = """<hr><b>Bid Days:</b><br>
		The estimated time each task should take. For shot tasks, this indicates the
		total amount of work for the entire sequence - not each individual shot. This
		estimate is usually made by the production manager.
		<br>
		<br>
		<b>Days Adjust:</b><br>
		Adds or subtracts time from the Bid Days value. The total amount of time given
		to a task is <i>Bid Days + Days Adjust.</i><br>
		<br>
		<br>
		<b>Worked Days:</b>
		The number of days that has been spent on a task  - or on the corresonding
		step for <i>all</i> shots in a sequence. These numbers are extracted from Tripletex.
		<br>
		<br>
		<b>Remaining Days:</b>
		The number of days that remain on a task step - or on that step for <i>all</i> shots in a
		sequence. This is calculated by subtracting the number of <i>Worked</i>
		days from the value of <i>Bid Days + Days Adjust.</i>.
		"""
		#bid_days = days_adjust = worked = remaining = _scheduling

for k in dir(ColumnTips.Shot):
	v = getattr(ColumnTips.Shot, k)
	if isinstance(v, basestring):
		setattr(ColumnTips.Shot, k, wordwrap(v, 50, True))


class PlaybackTips(object):
	play_audio = 'Rv will load much faster when audio playback is off.'
	audio_offset = 'Set audio offset in frames'
	skip_omit = "Don't play shots with status Omit."
	show_selected_step_only = ("If no version exists for selected step, show",
							   "latest version with any other step.")
	"""
	playback_range_cuts = ("Plays the shot's exact frame range - as set in",
						   "the shots's Cut In/Out fields")

	playback_range_all = ("Play all frames that exist on disk for the",
						  "currently loaded version (specified by",
						  "the version's Source In/Source Out values).")

	playback_range_handles = ("Play the shot's frame range plus a custom number of frames",
							  "before and after (if they exist). The handle length is set",
							  "by the 'Set Handle Length' command below.")
	"""
	rvpush_new = 'Launch a new Rv player every time'
	rvpush_replace = 'Replace the footage in the last opened Rv player'

	rvpush_merge = ('Add the footage to the playback in the last opened Rv player.',
					'This does not work with audio.')


class DebugMenuTips:
	logWindow = 'Open LogWindow and enable log broadcasting'
	wingIDE = ('Debug this Qshot session in Wing IDE.',
			   'Wing must be running and configured correctly')
	reloadScripts = ('Reload any imported modules that have been saved after QShot was started,',
					 'in a way that its new class and function definitions are used by all',
					 'pre-existing objects in the system.')
	pageTest = 'Burn throgh all Qshot pages real quick to see if everything works.'
	clickTest = "Make Qshot crash again"
	destroySession = ("Purposely do something that will invalidate'",
					  "the current SqlALchemy session. This is to",
					  "test Qshot's automatic reconnect functionality.")

for cls in (PlaybackTips, DebugMenuTips):
	for k in dir(cls):
		v = getattr(cls, k)
		if isinstance(v, (list, tuple)):
			setattr(cls, k, '\n'.join(v))
##if __name__=='__main__':
##	from qshot.lib.helpers import wordwrap
##	print wordwrap(delete_entity, 50, True)
##	print '-'*80
##	print wordwrap(delete_entity, 60, True)

class TextSearch:
	TaskGroup = """
Filter by Activity database id, NFI number, name or category.
You can search for multiple numbers, separated by spaces or commas.
Text searches may include wildcards (*) or "quotes" for exact matches
""".strip()

	TaskWork = """
Filter by TimeLog name, database id, Activity database id or NFI number.
You can search for multiple numbers, separated by spaces or commas.
Text searches may include wildcards (*) or "quotes" for exact matches
""".strip()

	Computer = 'Filter by name, user name, last logged in user or processor type.'