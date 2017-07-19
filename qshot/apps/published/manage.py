import os, sys
import warnings

if __name__=='__main__':
	import imp; x = os.path.dirname(__file__)
	while os.path.basename(x) != 'qshot': x = os.path.dirname(x)
	imp.load_module('startup', *imp.find_module('startup', [x])).startup()
	del(x,imp)

	from _qshot_bootstrap import _show_splashscreen
	_qapp, _splashscreen = _show_splashscreen('qshot_loader.jpg')

import qshot.core.application
import qshot.lib.refresh
import qshot.qt
import qshot.gui.misc
import published_window
import application
import actions
import overrides



def launch(parent=None):
	if not qshot.gui.misc.test_database_connection('noparent'):
		return None, None

	if parent is None:
		parent = qshot.qt.getWindowParent()

	# First initialize the application
	appi = application.PublishApp(overrides=overrides.OVERRIDES)
	application.PublishApp._reload_app = reload_app

	# Initialize the gui
	gui = published_window.PublishedWindow(parent)

	# Connect app and gui
	gui.bootstrap(appi)

	# actions.CommandManager needs window (crap)
	appi._install_commands()

	# Build the gui
	gui._build()
	appi.gui.apply_dark_scheme()

	# Show it
	gui.show()

	# set project again, so that gui updates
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
	appi.config_global = cnf.GuiConfig(appi.window, appi) # bootstrap

	for name, things in appi.registry.connected_widgets.items():
		#print 'REPLACE APP: ',name
		for thing in things:
			#print '\t%s' % thing
			if hasattr(thing, 'appx'):
				if name=='ExplorerWidget':
					tits = thing.toolTip()
					import qshot.lib.helpers as h
					thing.setToolTip(tits+' - '+h.address(appi))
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
	for weak in appi.registry.things['screenGrabDialog']:
		appi._deleted.append(weak)
		weak.deleteLater()
	appi.registry.things['screenGrabDialog'] = []

	return appi

if __name__=='__main__':
	appi, gui = launch()
	_splashscreen.hide()
	_splashscreen.deleteLater()
	sys.exit(_qapp.exec_())
