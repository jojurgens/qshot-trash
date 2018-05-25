import os, sys, time

tm = time.time()
import _qshot_bootstrap as bootstrap
print 'import _qshot_bootstrap',round(time.time()-tm, 3)

if __name__=='__main__':
	tm = time.time()
	qapp, splashscreen = bootstrap.show_qshot_splashscreen()
	print 'init qt', round(time.time()-tm, 3)

	import qshot.gui.manage
	app, gui = qshot.gui.manage.launch(parent=None, splashscreen=splashscreen)

	sys.exit(qapp.exec_())