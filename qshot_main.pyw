import os, sys, time
TIMING = False

if TIMING:
	tm = time.time()
	import _init_qt
	_init_qt._init_qt()
	print('Imported Qt in {0:.2f} sec'.format(time.time()-tm))

	##if __name__=='__main__':
	##	tm = time.time()
	##	qapp, splashscreen = _init_qt.show_qshot_splashscreen()
	##	print 'Show splashscreen', round(time.time()-tm, 3)

	tm = time.time()
	import _qshot_bootstrap
	print( 'Imported _qshot_bootstrap in {0:.2f}'.format(time.time()-tm))

	tm = time.time()
	import qshot.core
	print('Imported qshot.core in {0:.2f} sec'.format(time.time()-tm))

	tm = time.time()
	import qshot.qt
	print('Imported qshot.qt in {0:.2f} sec'.format(time.time()-tm))
else:
	import _init_qt
	import _qshot_bootstrap


if __name__=='__main__':
	qapp, splashscreen = _init_qt.show_qshot_splashscreen(qshot_version=_qshot_bootstrap.__version__)

	import qshot.gui.manage
	app, gui = qshot.gui.manage.launch(parent=None,
	                                   splashscreen=splashscreen,
	                                   errorlogger=_qshot_bootstrap.ERRORLOGGER)

	# Wing tends to fail on sys.exit(qapp.exec_()), so only using qapp.exec_()
	sys.exit(qapp.exec_()) # let's try it again!