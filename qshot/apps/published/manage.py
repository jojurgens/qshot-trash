import os, sys
import warnings

if __name__=='__main__':
	import imp; x = os.path.dirname(__file__)
	while os.path.basename(x) != 'qshot': x = os.path.dirname(x)
	imp.load_module('startup', *imp.find_module('startup', [x])).startup()
	del(x,imp)

	import _init_qt
	_qapp, _splashscreen = _init_qt._show_splashscreen('qshot_loader.jpg')

	import qshot.loggers2 as loggers
	#loggers.setLevel(loggers.WARN)
	#qload_logger = loggers.getLogger(__name__)
	rootlogger = loggers.getLogger('')
	rootlogger.setLevel(loggers.DEBUG)
	loggers.addSocketHandler(rootlogger)

#import _qshot_bootstrap
#_qshot_bootstrap.LOGGING = True
import qshot
import qshot.loggers2 as loggers
import qshot.core.application
import qshot.lib.refresh
import qshot.qt
import qshot.gui.misc
import published_window
import application as application
import actions
import overrides

LOG = loggers.getLogger('qload.gui')

_PROJECTNAME = os.getenv('PROJECTNAME', 'knutsen2')

def launch(parent=None, show=True, project=_PROJECTNAME):
	if not qshot.gui.misc.test_database_connection('noparent'):
		return None, None

	if parent is None:
		parent = qshot.qt.getWindowParent()

	# First initialize the application
	appi = application.PublishApp(overrides=overrides.OVERRIDES,
	                             project=_PROJECTNAME)
	application.PublishApp._reload_app = reload_app

	# Initialize the gui
	gui = published_window.PublishedWindow(parent)

	# Connect app and gui
	gui.bootstrap(appi)

	# actions.CommandManager needs window (crap)
	appi._install_commands()

	# Build the gui
	gui._build()

	# Show it
	if show:
		gui.show()

	# Due to a generally depressing level of laziness among the QLoad
	# programmers (me), we need to set the project *first* when initing the
	# application, and again after building the gui, in order to make the gui
	# update correctly
	appi.set_project(appi.project, force=True)

	return appi, gui


def reload_app(current):
	from qshot.qt import QtCore
	qshot.lib.refresh.refresh()
	restarts = application.PublishApp.__restarts__

	appi = application.PublishApp(parent_app = current._parent_app,
		                          parent_widget = current._parent_widget,
		                          projectname = current._default_project,
	                              registry=current.registry,
	                              overrides=overrides.OVERRIDES)
	application.PublishApp.__restarts__ = restarts + 1

	for k in ('registry', 'window', 'project', 'context'):
		setattr(appi, k, getattr(current, k))

	application
	appi._install_commands()

	import qshot.gui.main_config as cnf
	#cnf.__shared_state = {}
	appi.config_global = cnf.GuiConfig(appi.window, appi)

	for name, things in appi.registry.connected_dict.items():
		##print 'REPLACE APP: ',name
		for thing in things:
			##print '\t%s' % thing
			if hasattr(thing, 'appx'):
				thing.appx = appi
			elif hasattr(thing, 'APP_HACK'):
				thing.APP_HACK = appi
			else:
				print('Widget %s has no appx attribute' % thing)

	for  k in ['engine',
		       '_commands',
		       '_dbconfig',
		       'cache',
		       '_default_project',
		       'api',
		       'gui']: # clearing global_config fails
		thing = getattr(current, k, None)
		if thing is not None and hasattr(thing, '__dict__'):
			if qshot.QT_VERSION=='PySide' and isinstance(thing, QtCore.QObject):
				continue
			try:
				thing.__dict__ = {}
			except Exception as err:
				warnings.warn(repr(err))
	current.__dict__ = {}

	title = appi.window.windowTitle().split(' [App restart: ')[0]
	appi.window.setWindowTitle('%s [App restart: %i]' % (title, restarts))

	print 'Reloaded', appi
	appi.__dict__.setdefault('_deleted', [])
	for dlg in appi.registry.things['screenGrabDialog']:
		appi._deleted.append(dlg)
		dlg.deleteLater()
	appi.registry.things['screenGrabDialog'] = []

	return appi

def _main():
	appi, gui = launch(project='knerten4')
	_splashscreen.hide()
	_splashscreen.deleteLater()
	if 'coverage' in sys.argv:
		_qapp.exec_()
	else:
		sys.exit(_qapp.exec_())

if __name__=='__main__':
	args  = sys.argv[1:]
	import qshot.loggers2
	qshot.loggers2.addStdoutHandler(format_template='%(name)s - %(lineno)s : '
	                                '%(funcName)s - %(message)s (%(levelname)s) -  %(pathname)s')
	qshot.loggers2.setLevel(qshot.loggers2.NAG2)

	if 'profile' in args or 'snake' in sys.argv:
		if 'profile' in args or 'snake' in args:
			import cProfile
			cProfile.run("main()", filename=r"C:\qvisten_pipeline\qshot-dev\profile.prof")
			os.system(r"C:\Python27\Scripts\snakeviz.exe C:\qvisten_pipeline\qshot-dev\profile.prof")
	elif 'coverage' in sys.argv:
		from qpath import Path
		import coverage
		cov_dir = Path(__file__).parent / 'coverage/test_data'
		cov_dir.mkdir()
		cov_dir = str(cov_dir)
		cov = coverage.coverage()
		print 'Run with coverage'
		cov.start()

	_main()

	if 'coverage' in sys.argv:
		print 'Writing coverage report'
		cov.stop()
		cov.html_report(directory=cov_dir)
		print cov_dir
		Path(cov_dir).startfile()