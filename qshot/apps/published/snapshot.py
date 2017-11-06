import os, sys, time
import datetime as dt
from qshot.qt import QtGui, QtCore, Qt
from qshot import Path
import qshot.apps.published.snapshot_widget as snapshot_widget

import qshot.loggers as _loggers
LOG = _loggers.register_logger(_loggers.get_logname(__file__))
MAYA = False
PLACEHOLDER_SCREENGRAB_IMAGE=r"S:\pipeline\qshot_storage2\placeholders\IndianHeadTestPattern16x9.png"
SNAPSHOT_SAVE_FIRST = MAYA
ZIP_SUBPROCESS = False


def show_thumbnail_dialog(parent, filepath, callback):
	LOG.info("show_thumbnail_dialog(%s, '%s', %s)" % (parent, filepath, callback))
	dlg = snapshot_widget.SaveSnapShotDialog(parent,
	                                         restrict_16_9=True,
	                                         hideParent=True,
	                                         windowTitle='ScreenGrab',
	                                         message='')
	dlg.ok.connect(lambda *x: callback(filepath, *x))

	if MAYA:
		LOG.debug("Maya: grabImage")
		dlg.grabImage()#self.context.step)
		dlg.show()
		dlg._gui.commit_message.setFocus()
	else:
		screenGrab = QtGui.QPixmap.grabWindow(QtGui.QApplication.desktop().winId())
		tempfile = Path().tempdir() / 'qshot_screengrab.png'
		screenGrab.save(tempfile)
		LOG.debug("Standalone: Saved screenshot to '%s'" % tempfile)
		#pixmap = QtGui.QPixmap(PLACEHOLDER_SCREENGRAB_IMAGE)
		dlg._gui.screenGrabButton.setImage(screenGrab)
		dlg.pixmap = screenGrab
		dlg.show()

def create_snapshot(filepath, message, thumbnail_path, save_file=SNAPSHOT_SAVE_FIRST):
	"""
	Save the file, copy it to the snapshot folder, zip it and delete the copy.
	Finally, call register() to add a db entry"""
	LOG.info("create_snapshot('%s', '%s', '%s', %s)" % (filepath, message, thumbnail_path, save_file))
	if save_file and MAYA:
		LOG.debug("Save Maya file %s" % p.sceneName())
		p.mel.eval('file -save')

	filepath = Path(filepath)

	date = dt.datetime.now().strftime('%Y-%m-%d_%H.%M.%S')
	snapshot_dir = Path(filepath.parent, '_snapshots',
	                    filepath.name, date)

	snapshot_file = snapshot_dir / filepath.name
	snapshot_compressed =  snapshot_file + '.7z'

	LOG.debug("Copy '%s' to '%s'" % (filepath, snapshot_file))
	filepath.copy(snapshot_file)

	LOG.debug("Move '%s' to '%s'" % (thumbnail_path, snapshot_dir/'screengrab.png'))
	thumbnail_path = Path(thumbnail_path).rename(snapshot_dir/'screengrab.png')

	# todo: Save json and thumbnail; only compress file
	compress(snapshot_dir, snapshot_file, snapshot_compressed)

	return {'filepath': filepath,
	        'message': message,
	        'thumbnail_path': thumbnail_path,
	        'date': date,
	        'snapshot_dir': snapshot_dir,
	        'snapshot_file': snapshot_file,
	        'snapshot_compressed': snapshot_compressed
	        }


def compress(snapshot_dir, snapshot_file, snapshot_compressed, callback=None):
	##self.__log.debug('')
	tm = time.time()
	zip_command = (r'"C:\Program Files\7-Zip\7z.exe" a -t7z {0}.7z {1}'
	               .format(snapshot_file, snapshot_compressed))
	LOG.debug(zip_command)
	print zip_command
	os.system(zip_command)

	_compress_callback(snapshot_dir, snapshot_compressed, snapshot_file, tm)
##	#print zip_command
##	##self._time = time.time()
##
####	def handleOutput(*x):
####		print 'handleOutput', x
####	def handleError(*x):
####		print 'handleError', x
##
##	#if qt_thread:
##	#	# QProcess object for external qapp
##	#	process = QtCore.QProcess(self)
##	#	process.readyRead.connect(handleOutput)
##	#	process.readyReadStandardError.connect(handleError)
##	#	process.finished.connect(self._onFinishSave)
##    #
##	#	self.process.start(r"C:\Program Files\7-Zip\7z.exe",
##	#                      ['a',
##	#                       '-t7z',
##	#                       self.snapshot_dir+'.7z',
##	#                       self.snapshot_dir])
##	#else:




def _compress_callback(snapshot_dir, snapshot_compressed, snapshot_file, tm=None):
	tm = tm or time.time()
	#self._manager.something_happened.emit('zip done', {})

	#if snapshot_compressed.exists():
	snapshot_file_size =  round(snapshot_file.size_kb()/1024, 2)
	snapshot_file.remove()

	#try:
	#	self.snapshot_dir.rmdir()
	#except:
	#	pass
	msg = ('Zipped file in %s seconds. Before: %s mb, after %s mb' \
           % (round(time.time()-tm, 3),
	          snapshot_file_size,
              round(snapshot_compressed.size_kb()/1024, 2)))
	print msg
	LOG.info(msg)
	#self.__log.debug('compressed file: %s' % self.snapshot_file)
	#self.logEntry(msg, filepath=self.snapshot_file)

	#self.register(self._message, self._thumbnail_path)
	#self.appx.setArrowCursor()

	##self._manager.something_happened.emit('integrator_save_snapshot',
    ##                                      {'context': self.context,
    ##                                       'filepath': self.snapshot_compressed})


def snapshot(filepath, parent=None):
	def dialog_callback(filepath, message, thumbnail_path, save_file=SNAPSHOT_SAVE_FIRST):
		result = create_snapshot(filepath, message, thumbnail_path, save_file)
	#def compress_callback(snapshot_dir, snapshot_compressed, snapshot_file, tm):
	#	compress
	dlg = show_thumbnail_dialog(None, filepath, dialog_callback)

if __name__=='__main__':
	app = QtGui.QApplication([])
	snapshot(sys.argv[1])
	app.exec_()
