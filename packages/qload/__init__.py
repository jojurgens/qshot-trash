__version__ = '4.2.3'

def launch():
	from .launch import launch
	return launch()

def showWindow():
	from .launch import launch
	return launch()


def snapshot_history(path):
	try:
		import _init_qt # from root qshot folder
		qapp, splash = _init_qt.show_qshot_splashscreen('snapshot_history.png')
	except:
		qapp = splash = None
	from .gui.publishevents_panel import standalone
	standalone(path, splashscreen=splash)