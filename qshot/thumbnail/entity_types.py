from __future__ import print_function, absolute_import
from __future__ import division
__all__ = ['create_note_thumbnail']

import traceback
import qshot
import qshot.config as CONFIG
from qshot import Path
import qshot.lib.helpers as h
from qshot.thumbnail import create_thumbnail as crthumb

LOG = lambda x: x


def _traceback():
	trace = [x for x in traceback.extract_stack()\
	         if 'tserver' not in x[0] and 'wingdb_compile' not in x[0]]
	print('\n'.join(['%s, line %s: %s'%(x[0],x[1],x[2]) for x in trace]))

def _error_message(widget, title, message):
	from qshot.qt import QtGui
	QtGui.QMessageBox.critical(widget, title, message,
	                           QtGui.QMessageBox.Ok)

def create_note_thumbnail(note, path):
	LOG('')
	if qshot.DEV:
		# make sure we know every function that call this one
		stack = ' '.join([x[2] for x in traceback.extract_stack()])
		if not any([x in stack for x in('DATA_save_dropped_attachment',
		                                'save_annotated_image',
		                                'create_note_thumbnail')]):
			_traceback()
			raise Exception('Received call from unknown function')

	thumb = crthumb.create(entity = note,
	                       entity_id = note.id,
	                       source = path,
	                       fit = 'none',
	                       error_callback = lambda *x: _error_message(widget, *x),
	                       save_to_database = False)

	# copy sourcefile
	# todo: handle cases where sourcefiles have same stem
	source_copy = crthumb.copy_source_image('Note', note['projectname'],
	                                        note['id'], thumb['thumbnail_origin'])
	thumb['thumbnail_source'] = str(source_copy).replace('//','/')

	# Hacky rename thumbnail - appends modified date to the thumbnail
	# I have absolutely no idea why Im doing this
	thumbfile = Path(thumb['thumbnail_path'])
	sourcename = Path(thumb['thumbnail_source']).stem

	thumbfile_modified = thumbfile.modified()
	new_name = ('%s_%s.%s' % (sourcename, thumbfile_modified, thumbfile.ext[1:]))
	new_name = h.str_safe(new_name)
	thumbfile_new_name = thumbfile.parent / new_name

	if thumbfile_new_name.exists():
		try:
			thumbfile_new_name.delete()
		except Exception as err:
			print(err)
	try:
		thumbfile.rename(thumbfile_new_name)
		thumb['thumbnail_path'] = thumbfile_new_name
	except Exception as err:
		print(err)
	return thumb