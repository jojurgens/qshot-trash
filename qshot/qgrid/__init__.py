def import_all():
	import time
	import qshot.loggers as _loggers
	_time_load = _loggers._time_load
	
	tm = time.time()
	import config as qgrid_config
	tm = _time_load('qgrid.config', tm)
	
	import qshot.scratch
	tm = _time_load('qshot.scratch', tm)
	
	import editors
	tm = _time_load('qgrid.editors', tm)

	import delegates_base
	tm = _time_load('qgrid.delegates_base', tm)

	import delegates_filmstrip as delegates_filmstrip
	tm = _time_load('qgrid.delegates_filmstrip', tm)
	
	import delegates
	tm = _time_load('qgrid.delegates', tm)
	
	import columns as _columns
	tm = _time_load('qgrid.columns', tm)
	
	import model as _model
	tm = _time_load('qgrid.model', tm)
	
	import data as _data
	tm = _time_load('qgrid.data', tm)
	
	import view as _view
	tm = _time_load('qgrid.view', tm)
	
	import view_manager
	tm = _time_load('qgrid.view_manager', tm)
	
	import menus
	tm = _time_load('qgrid.menus', tm)


##def darkScheme():
##	import sys
##	executable = sys.executable.lower()
##	if 'maya' in executable or 'nuke' in executable:
##		dark = True
##	else:
##		try:
##			dark = QtGui.QApplication.instance().dark # this doesn't work, damnit!
##		except:
##			dark = False
##	return dark
##
##def _setDarkScheme(view):
##	if darkScheme():
##		import qshot.qt.darkscheme
##		colorScheme = qshot.qt.darkscheme.DarkScheme(lazy=True)
##		colorScheme.applyViewScheme(view)		