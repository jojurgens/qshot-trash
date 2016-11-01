_DEV = 'qshot_dev' in __file__

#--------------------------------------------------
take_beyond_compare = """
Compare the contents of the local shoot folder with
what's on the server. You need to install BeyondCompare
for this to work."""[1:]

if _DEV:
	take_beyond_compare += '\n\nself.beyond_compare > qshot.sm.footage.move_takes.beyond_compare()'


show_row_history = 'Show database log for selected row'
show_column_history = 'Show database log for selected row/column'
#--------------------------------------------------
take_refresh_take_data = """
Count files on disk and get the number of frames
currently in the Xsheet. Also generates thumbnail
the first time it is run on a take - and then each
time at least 24 frames have been shot since the
last time the thumbnail was updated.

If the number of files on disk hasn't changed, Qshot
will assume that the take hasn't changed, and cancel
the update for that take. Use <i>Force Refresh Take Data</i>
to update the take info and the thumbnail no matter what

The update process is run automatically every
5 minutes, so you only need to do this if Qshot
isn't updating the info."""[1:]

#--------------------------------------------------
take_submit_denoise = """
Submit a denoise job to Qube, using Nuke 9 with J-Ops.
The frames are resized to 2k."""[1:]

take_submit_denoise_5k = """
Submit a denoise job to Qube, using Nuke 9 with J-Ops.
The frames are not resized."""[1:]
if 'qshot-dev' in __file__:
	_x = ('\n\ntake_actions.submit_denoise > '
	      'qshot.apps.sm_raw_to_exr.denoise')
	take_submit_denoise += _x
	take_submit_denoise_5k += _x

#--------------------------------------------------
take_check_conform = """
<b>This tool has been fixed an should work properly now!</b> (2016-05-31)<br>

Compares the number of frames in the xsheet to the
number of files on disk. If the number is the same -
and the frames are in the correct order in the xsheet -
Qshot considers it as conformed - whether or not
conform has actually been run inside Dragonframe."""[1:]

#--------------------------------------------------
take_open_dragon_folder = """
Open the DragonFrame dgn folder. This will open the
shooting folder on the SMunit, or the version on the
server if the take has been copied/moved there."""[1:]

#--------------------------------------------------
take_copy_take = """
Copy the take from the local shooting folder to its
permanent location on the server. The local version
of takes are deleted manually at a later date.

Please note that if you do any further shooting on
takes that have been copied to the server, this may
cause a lot of problems. Talk to Jo first if you
absolutely have to. (Creating new local takes is okay)"""[1:]

take_wipe_selected = """
Load two selected takes in Rv with Stack view active.
Use the wipe tool to switch between the two"""[1:]

take_denoise_cleanup = """
Load the denoise and cleanup versions of selected take
in Rv with Stack view active. Use the wipe tool to
switch between the two"""[1:]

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
Move the selected shots to the 'Hakke Deleted Shots'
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

shot_export_mov_selected = """
Export all selected shots to Quicktime. Conversion will be run though Qube,
and the Quicktimes will be saved to the Editorial folder."""[1:]
if 'qshot-dev' in __file__:
	shot_export_mov_selected += """

shot_actions.batchExportMoviesWindow >
qshot.apps.export_shots_to_mov.export_shots_to_mov_gui.Window()"""

shot_export_mov = shot_export_mov_selected.replace('all selected shots',
                                                   'all currently displayed shots')



create_custom_task = """
Create custom tasks that are NOT linked to a
specific shot or asset.  To create the default
tasks for each entity/step, use the task columns
on the Asset and Shot pages."""[1:]


from qshot.lib.helpers import wordwrap
for k,v in globals().items():
	if isinstance(v, basestring):
		globals()[k] = wordwrap(v, 50, True)
##		print '-'*80
##		print k
##		print globals()[k]

##if __name__=='__main__':
##	from qshot.lib.helpers import wordwrap
##	print wordwrap(delete_entity, 50, True)
##	print '-'*80
##	print wordwrap(delete_entity, 60, True)