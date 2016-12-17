def gui(show_splashscreen=True):
	# ------------------------------------------------------------------------------
	if __name__=='__main__':
		import os, sys, imp; x = os.path.dirname(__file__)
		while os.path.basename(x) != 'qshot': x = os.path.dirname(x)
		imp.load_module('startup', *imp.find_module('startup', [x])).startup()
		del(x,imp)
	# ------------------------------------------------------------------------------

	import _qshot_core
	import qshot
	qshot.NO_SPLASHSCREEN = True

	import _qshot_core
	x,y,z, qapp = _qshot_core._init_qt()

	if show_splashscreen:
		_splashscreen  = _qshot_core._show_splashscreen('schedule.jpg')
	else:
		_splashscreen = None

	import python.ms_project_sync.app as app
	gui = app.show_gui(_splashscreen)
	return gui

if __name__=='__main__':
	gui()