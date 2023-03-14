def show_logwindow(level=10, socket=True):
	from qshot import loggers
	if socket:
		loggers.addSocketHandler()
	loggers.getLogger('qshot').setLevel(level)

	from qshot.lib.qdebug import widgets
	widgets.show_logwindow()