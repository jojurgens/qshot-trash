_DEV = 'qshot_dev' in __file__

take_beyond_compare = """
Compare the contents of the local shoot folder with what's
on the server. You need to install BeyondCompare for this to work."""[1:]

if _DEV:
	take_beyond_compare += '\n\nself.beyond_compare > qshot.sm.footage.move_takes.beyond_compare()'

take_refresh_take_data = """
Count files on disk and extract the number of frames
currently in the Xsheet. Also generates thumbnail
the first time it is run on a take.

The update process is usually run automatically
every 5 minutes, so you only need to do this if Qshot
isn't updating the take data"""[1:]

take_check_conform = """
Compares the number of frames in the Xsheet to the number
of files on disk. If the number is the same, the take is
considered to be conformed - whether or not conform has
actually been run inside Dragonframe."""[1:]

take_open_dragon_folder = """
Open the DragonFrame dgn folder - from the
shooting folder on the SMunit, or from the
server if the take has been copied/moved there."""[1:]

version_move_files = """
Move all files belonging to this version to the archive server.
The files will no longer be backed up, so only do this with material
you're relatively certain that you can live without if they're lost.
However, unlike purged versions, the material *will* be archived on
tape when the project is done"""[1:]

version_purge_files = """
Move all files belonging to this version to the archive server.
The files will no longer be backed up, and will be permanently
deleted at some point during production. They will *not* be
archived on tape"""[1:]

delete_entity = """
Remove the selected entities from the database. Files on disk
are not affected. This can NOT be undone.

Any child entities will also be removed. For example, when
deleting shots - tasks, notes, gallery items and versions linked
to that shot will be deleted. When deleting sequences, all shots
will be deleted as well."""[1:]

delete_shot = """
Remove the selected entities from the database. Files on disk
are not affected. Tasks, notes, gallery items and versions
linked to the shots will also be deleted.

This can NOT be undone!"""[1:]
