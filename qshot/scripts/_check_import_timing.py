"""FROM ENTITY PAGE

import sys, os, time
ttm = time.time
tm = ttm()

import qshot.loggers as _loggers
_LOGNAME = _loggers.get_logname(__file__)
_time_load = _loggers._time_load
tm = _time_load('loggers', tm)

from qshot.qt import QtCore, QtGui#, QtWebKit
Qt, pyqtSignal = QtCore.Qt, QtCore.pyqtSignal
tm = _time_load('Qt', tm)


import qshot
tm = _time_load('qshot', tm)

import qshot.config_tasks
tm = _time_load('config_tasks', tm)

import qshot.lib.helpers as h
tm = _time_load('qshot.lib.helpers', tm)

import qshot.qt.qthelpers as qth
tm = _time_load('qthelpers', tm)

from qshot.qt.color import Color2
tm = _time_load('color', tm)

import qshot.configg.gui as config2
tm = _time_load('qshot.configg.gui', tm)

#SPLASH.showMess_onDataLoadedage('Loaded _loggers', True)

import qshot.qgrid.controller
tm = _time_load('qgrid.controller', tm)

import qshot.gui.menus
tm = _time_load('gui.menus', tm)

import qshot.gui.toolbar3 as toolbar
tm = _time_load('toolbar', tm)

import qshot.qt.widgets.stateful
tm = _time_load('widgets.stateful', tm)

LABELS = False
tm = _time_load('gui.widgets', tm)

"""



if __name__=='__main__':
	import os, sys, time
	ttm = time.time
	TOTAL_TIME = ttm()
	print __file__ + '\n'
	
	NOTE_COUNT_THREAD = True#'qshot-dev' not in __file__
	# remember EntityList selection hack 38k39x
	
	# ------------------------------------------------------------------------------
	# set sys.path
	_tm_import_qshot = ttm()
	import imp
	x = os.path.dirname(__file__)
	while os.path.basename(x) != 'qshot':
		x = os.path.dirname(x)
	imp.load_module('startup', *imp.find_module('startup', [x])).startup()
	import qshot
	import qshot.startup
	_tm_import_qshot = round(ttm()-_tm_import_qshot, 3)
	
	
	# ------------------------------------------------------------------------------
	_tm_import_qt = ttm()
	import qshot.qt
	from qshot.qt import QtCore, QtGui, Qt, __version__
	_tm_import_qt = round(ttm()-_tm_import_qt, 3)
	
	QtGui.SHOW_SPLASHSCREEN = True
	from qshot.gui.splashscreen import SPLASH
	
	# ------------------------------------------------------------------------------
	tm = ttm()
	import qshot.loggers as _loggers
	_LOGNAME = _loggers.get_logname(__file__)
	_time_load = _loggers._time_load
	tm = _time_load('loggers', tm)
	_loggers.TIMING['startup'].append(('qshot', _tm_import_qshot))
	_loggers.TIMING['startup'].append(('Qt', _tm_import_qt))
	
	# ------------------------------------------------------------------------------
	tm = ttm()
	import qshot.sql.session as sess
	tm = _time_load('Loaded sql.session', tm)
	# ------------------------------	------------------------------------------------
	
	
	_CHECK_TIMING = True
	
	import qshot._config as CONFIG
	tm = _time_load('config', tm)
	if _CHECK_TIMING:
		import qshot.configg.step_status_config
		tm = _time_load('step_status_config', tm)	
	
	import qshot.config_tasks as config_tasks
	tm = _time_load('config_tasks', tm)
	
	import qshot.configg.gui as config_gui
	tm = _time_load('config_gui', tm)
	
	import qshot.ui.qshot_header_ui as qshot_ui
	tm = _time_load('qshot_ui', tm)
	
	from qshot.lib.qpath import Path
	tm = _time_load('config_gui', tm)
	
	import qshot.qt.window as qtwindow
	tm = _time_load('qtwindow', tm)
	
	import qshot.icons2 as qicons
	tm = _time_load('qicons', tm)
	
	if 1:
		import qshot.qgrid
		qshot.qgrid.import_all()
		tm = _time_load('QGRID TOTAL', tm)
	
	import qshot.gui.misc as misc
	tm = _time_load('misc', tm)
	
	if 1:
		import qshot.api.db as db
		tm = _time_load('api.db', tm)
	
		import qshot.api.cache as api_cache
		tm = _time_load('api_cache', tm)
	
		projects = api_cache.ProjectCache()
		tm = _time_load('ProjectCache', tm)
	
	import qshot.gui.main_config as main_config
	tm = _time_load('main_config', tm)
	
	import qshot.gui.header as header
	tm = _time_load('gui.header', tm)
	
	# SHOT PAGE
	if 1:
		import qshot.gui.menus
		tm = _time_load('gui.menus', tm)
		import qshot.gui.pages.playback
		tm = _time_load('playback', tm)
		import qshot.gui.scratch
		tm = _time_load('gui.scratch', tm)
		import qshot.entities.shot.page.shot_actions
		tm = _time_load('shot_actions', tm)
		import qshot.entities.shot.page.shot_menu
		tm = _time_load('shot_menu', tm)
		import qshot.entities.shot.page.shot_cell
		tm = _time_load('shot_cell', tm)
		import qshot.qt.widgets.accordion 
		tm = _time_load('accordion', tm)
		import qshot.gui.taskfilters 
		tm = _time_load('taskfilters', tm)
		import qshot.entities.task.page.task_sidebar_scratch
		tm = _time_load('task_sidebar_scratch', tm)
		import qshot.gui.pages.sidebar
		tm = _time_load('sidebar', tm)
		import qshot.gui.pages.sidebar_box2
		tm = _time_load('sidebar_box2', tm)
		import qshot.gui.pages.sidebar_seqlist
		tm = _time_load('sidebar_seqlist', tm)
		import qshot.entities.shot.page.shot_sidebar
		tm = _time_load('shot_sidebar', tm)
		import qshot.entities.shot.page.shot_toolbar
		tm = _time_load('shot_toolbar', tm)
		import qshot.entities.shot.page.shot_page
		tm = _time_load('shot_page', tm)
	
	import qshot.gui.main_pages
	tm = _time_load('MAIN PAGES', tm)
	
	tm = _time_load('MAIN IMPORTS', TOTAL_TIME)
	SPLASH.showMessage('Loaded Scripts', True)
	TTTTT = _loggers.TIMING['startup']
	
	for text, tm in _loggers.TIMING['startup']:
		print text.ljust(33), tm	