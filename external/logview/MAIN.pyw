import os, sys, time
import logging
##try:
##	import qshot
##except:
##	opd = os.path.dirname
##	sys.path.append(opd(opd(opd(__file__))))
##	import qshot

from logview3 import * # linux fail (pyw)

# PySide2 suppot not implemented yet
os.environ['FORCE_PYQT4'] = 'PyQt4'
from qshot.qt import QtGui, QtGui

#logging.getLogger('pyview').setLevel(logging.DEBUG)
logging.getLogger('pyqode').setLevel(666)

# Broken:
##os.environ['LOGVIEW_LOG'] = '1'
##if os.getenv('LOGVIEW_LOG') == '1':
##	from qshot import loggers2
##	LOGVIEW_LOG = logging.getLogger('logview')
##	LOGVIEW_LOG.setLevel(logging.DEBUG)
##	loggers2.addSocketHandler(LOGVIEW_LOG)


class LoggingThread(QtCore.QThread):
	count = 0
	def __init__(self, parent):
		logging.getLogger().setLevel(1)
		from qshot import loggers2
		super(LoggingThread, self).__init__(parent)
		self.logger1 = logging.getLogger('LoggingThread1')
		loggers2.addStdoutHandler(self.logger1)
		self.logger2 = logging.getLogger('LoggingThread2')
		loggers2.addStdoutHandler(self.logger2)
		loggers2.addSocketHandler(self.logger2)

	def run(self):
		from qshot import loggers2
		while 1:
			msg = 'Hello %i' % self.count
			self.logger1.info('%i: LOG 1, info message (level %i)'        %  (self.count, logging.INFO))

			self.logger2.nag2(    '%i: LOG 2, debug message (level %i)'   %  (self.count, loggers2.NAG2))
			self.logger2.nag(     '%i: LOG 2, debug message (level %i)'   %  (self.count, loggers2.NAG))
			self.logger2.debug(   '%i: LOG 2, debug message (level %i)'   %  (self.count, logging.DEBUG))
			self.logger2.info(    '%i: LOG 2, info message (level %i)'    %  (self.count, logging.INFO))
			self.logger2.warn(    '%i: LOG 2, warning message (level %i)' %  (self.count, logging.WARN))
			self.logger2.error(   '%i: LOG 2, error message (level %i)'   %  (self.count, logging.ERROR))
			self.logger2.critical('%i: LOG 2, critical message (level %i)'%  (self.count, logging.CRITICAL))
			self.count += 1
			time.sleep(1)

if __name__=='__main__':
	import qshot.loggers2
	qshot.loggers2.QSHOT_LOGGER.level = 0

	qapp = QtGui.QApplication([])
	window = MainWindow()
	window.resize(900, 600)
	if QtGui.DARKSCHEME:
		##if SHOTGUN_STYLE:
		##	from qshot import Path
		##	toolkit_std_dark = Path(qshot.ROOT+r"\qt\tank\toolkit_std_dark.css").read()
		##	qapp.setStyleSheet(toolkit_std_dark)
		import qshot.qt.style as style
		extraStyle = """
	        QWidget{
	            background-color: rgb(60, 60, 60);}
	        QPlainTextEdit{
	            background-color: rgb(60, 60, 60);
	            color:rgb(100, 100, 100);}"""
		style.applyStyle('qshot', appendCss=extraStyle)

	window.show()

	# Uncomment this to start some demo logging
	## thread = LoggingThread(window)
	## thread.start()

	import qshot.qt.qthelpers as qth
	qth.addWidgetToolTips(window)

	qapp.exec_()