__version__ = '4.2.3b'

def snapshot_history(path):
	# ound in old sstash. Maybe lives elsewhere now
	try:
		import _init_qt # from root qshot folder
		qapp, splash = _init_qt.show_qshot_splashscreen('snapshot_history.png')
	except:
		qapp = splash = None
	from .gui.publishevents_panel import standalone
	standalone(path, splashscreen=splash)