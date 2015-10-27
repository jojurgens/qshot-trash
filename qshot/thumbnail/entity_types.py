__all__ = ['save_note_thumbnail_th25']

import traceback
import qshot.config as CONFIG
import qshot.thumbnail.thumbnail_25 as thm
from qshot import Path
import qshot.lib.helpers as h

LOG = lambda x: x
CHECK_TRACE = 'qshot-dev' in __file__


def _traceback():
	trace = [x for x in traceback.extract_stack()\
	         if 'tserver' not in x[0] and 'wingdb_compile' not in x[0]]
	print '\n'.join(['%s, line %s: %s'%(x[0],x[1],x[2]) for x in trace])

def _error_message(widget, title, message):
	from qshot.qt import QtGui
	QtGui.QMessageBox.critical(widget, title, message,
	                           QtGui.QMessageBox.Ok)

def save_note_thumbnail_th25(note, self, path):
	LOG('')
	if CHECK_TRACE:
		# make sure we know every fuction that call this one
		stack = ' '.join([x[2] for x in traceback.extract_stack()])
		if not any([x in stack for x in('DATA_save_dropped_attachment',
		                                'save_annotated_image')]):
			_traceback()
			print 'Received call from unknown function'


	thumb = thm.create_thumbnail_th25(note,
	                                 source = path,
	                                 fit = 'none',
	                                 error_callback = lambda *x: _error_message(widget, *x),
	                                 save_to_database = False)

	# copy sourcefile
	# todo: handle cases where sourcefiles have same stem
	source_copy = thm.copy_source_image_th25('Note', note['id'],
	                                         thumb['thumbnail_origin'])
	thumb['thumbnail_source'] = str(source_copy).replace('//','/')

	# hacky rename thumbnail - fix in thumbnail function
##	if 'thumbnail_path' in thumb:
	thumbfile = Path(thumb['thumbnail_path'])
	sourcename = Path(thumb['thumbnail_source']).stem
##	else:
##		thumbfile, sourcename = Path(thumb['thumbnail']), Path(thumb['source']).stem

	thumbfile_modified = thumbfile.modified()
	new_name = ('%s_%s.%s' % (sourcename, thumbfile_modified, thumbfile.ext[1:]))
	new_name = h.str_safe(new_name)
	thumbfile_new_name = thumbfile.parent / new_name

	if thumbfile_new_name.exists():
		try:
			thumbfile_new_name.delete()
		except Exception as err:
			print err
	try:
		thumbfile.rename(thumbfile_new_name)
		thumb['thumbnail_path'] = thumbfile_new_name
	except Exception as err:
		print err
	return thumb