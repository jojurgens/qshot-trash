##
##import time as _time
##
##def start():
##	TM = tm = _time.time()
##	import qshot.apps.published.application as pub_app
##	print 'QLOAD imports',round(_time.time()-tm, 3)
##	tm = _time.time()
##	appi = pub_app.PublishApp()
##	print 'QLOAD app init',round(_time.time()-tm, 3)
##	print 'QLOAD app total',round(_time.time()-TM, 3)
##	return app
##
##def gui(parent=None, appx=None):
##	import sys, warnings
##	import qshot.core
##	import _qshot_bootstrap as _qt
##	import qshot
##
##	if parent or qshot.core.MAYA:
##		if r'C:\qvisten_pipeline\python\py27-x64' not in sys.path:
##			warnings.warn(r"WARNING: Adding r'C:\qvisten_pipeline\python\py27-x64' to sys.path")
##			sys.path.append(r'C:\qvisten_pipeline\python\py27-x64')
##			sys.path.append(r'C:\qvisten_pipeline\python\py27-x64\PyQt-maya2016')
##
##	if not parent and qshot.core.MAYA:
##		import qshot.qt
##		parent = qshot.qt.mayaWindow
##
##	if parent and getattr(parent, '_QLOAD'):
##		return parent._QLOAD
##
##	qapp, splashscreen  = _qt._show_splashscreen('qshot_loader.jpg')
##	if not app:
##		appx = start()
##	splashscreen.hide()
##	splashscreen.deleteLater()
##
##	if parent:
##		import weakref
##		parent._QLOAD = weakref.proxy(appx)
##	return appx
##
##def launch():
##	TM = _time.time()
##	GUI = gui()
##	import qshot.core
##	if qshot.core.MAYA:
##		GUI.show()
##		return GUI
##	else:
##		from qshot.qt import QtGui
##		qapp = QtGui.QApplication([])
##		tm = _time.time()
##		GUI.show()
##		print 'QLOAD gui', round(_time.time()-tm, 3)
##		print 'QLOAD launch total', round(_time.time()-TM, 3)
##		qapp.exec_()
##
##
##if __name__=='__main__':
##	launch()
##
##
### Eh?
#### Do actual imports last, so that the timing prints in start() and gui() are more precise
##import actions
##import application
##PublishApp = application.PublishApp
##import integrator
##
##from qshot.context import entity_from_path, context_from_path
