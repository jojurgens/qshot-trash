from __future__ import print_function

# Embedded file name: C:\qvisten_pipeline\qshot-dev\qshot_debug.py
import os, sys, time, datetime
_here = os.path.dirname(__file__)

LOGDIR = os.path.join(os.path.dirname(__file__), 'logs')
if not os.path.exists(LOGDIR):
	os.mkdir(LOGDIR)
NOW = datetime.datetime.now().strftime('%Y-%m-%d_%H.%M.%S')
LOGDIR += '/' + NOW
os.mkdir(LOGDIR)

QSHOT_OUTPUT = LOGDIR + '/%s_QSHOT_OUTPUT.txt' % NOW
QSHOT_ERRORS = LOGDIR + '/%s_QSHOT_ERRORS.txt' % NOW
QSHOT_LOG    = LOGDIR + '/%s_QSHOT_LOG.txt' % NOW

def main():
	from qshot import loggers2, VENDOR_DIR, _PYTHONW
	loggers2.setLevel(loggers2.NAG)
	loggers2.addSocketHandler()
	loggers2.addStdoutHandler()
	loggers2.addFileHandler(None, QSHOT_LOG)
	loggers2.QSHOT_LOGGER.info('dingdongdang')
	print('FuckParty')
	qapp, splashscreen = _init_qt.show_qshot_splashscreen(qshot_version=bootstrap.__version__)
	import qshot.gui.manage
	app, gui = qshot.gui.manage.launch(parent=None, splashscreen=splashscreen, errorlogger='')
	qapp.exec_()

if __name__ == '__main__':
	sys.stderr = open(QSHOT_ERRORS, 'w')

	with open(QSHOT_OUTPUT, 'w') as f:
		f.write('SHITBOING: %s\n' % datetime.datetime.now().strftime('%Y-%m-%d %H.%M.%S'))
	STDOUT_FILE = open(QSHOT_OUTPUT, 'w')

	class Unbuffered:
		def __init__(self, stream):
			self.stream = stream

		def write(self, data):
			self.stream.write(data)
			self.stream.flush()
			STDOUT_FILE.write(data)

	sys.stdout = Unbuffered(sys.stdout)

	tm = time.time()
	import _init_qt
	print('Imported Qt in {0:.2f} sec'.format(time.time() - tm))

	tm = time.time()
	QtCore, QtGui, Qt, qapp = _init_qt.startup(applyStyle=False, getQtModules=True)
	print('Started Qt in {0:.2f} sec'.format(time.time() - tm))

	tm = time.time()
	qapp, splashscreen = _init_qt.show_qshot_splashscreen()
	print('Showed splashscreen in  {0:.2f} sec'.format(time.time() - tm))

	tm = time.time()
	import _qshot_bootstrap as bootstrap
	print('Imported _qshot_bootstrap in {0:.2f}'.format(time.time() - tm))

	tm = time.time()
	import qshot.core
	print('Imported qshot.core in {0:.2f} sec'.format(time.time() - tm))

	tm = time.time()
	import qshot.qt
	print('Imported qshot.qt in {0:.2f} sec'.format(time.time() - tm))

	if os.name=='nt':
		os.startfile(LOGDIR)

	main()