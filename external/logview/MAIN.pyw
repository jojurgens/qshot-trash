import os, sys, time
import logging
try:
	import qshot
except:
	opd = os.path.dirname
	sys.path.append(opd(opd(opd(__file__))))
	import qshot

from qshot.qt import QtGui, QtGui
QtGui.DARKSCHEME = True
from logview3 import * # linux fail (pyw)

FORMATTER = logging.Formatter('%(asctime)s - %(name)s - %(lineno)s : %(funcName)s - %(message)s (%(levelname)s)')

STDOUT_HANDLER = logging.StreamHandler(sys.stdout)
STDOUT_HANDLER.setFormatter(FORMATTER)

SOCKET_HANDLER = logging.handlers.SocketHandler('localhost', 9020)
SOCKET_HANDLER.setFormatter(FORMATTER)

ROOT_LOGGER = logging.getLogger('')
ROOT_LOGGER.addHandler(STDOUT_HANDLER)
ROOT_LOGGER.addHandler(SOCKET_HANDLER)
ROOT_LOGGER.setLevel(logging.DEBUG)

logging.getLogger('pyqode').setLevel(logging.INFO)
log = logging.getLogger('pyview').setLevel(logging.DEBUG)
logging.getLogger('pyqode').setLevel(666)
logging.getLogger('qshot.qgrid2').setLevel(666)


os.environ['LOGVIEW_LOG'] = '0'
if os.getenv('LOGVIEW_LOG') == '1':
	LOGVIEW_LOG = logging.getLogger('logview')
	LOGVIEW_LOG.addHandler(SOCKET_HANDLER)
	LOGVIEW_LOG.setLevel(logging.DEBUG)


def _applyShotgunScheme(window, qapp):
	# https://github.com/shotgunsoftware/tk-core/blob/master/python/tank/platform/qt/toolkit_std_dark.css
	import qshot.qt.darkscheme as scheme
	scheme.applyScheme(window)
	import qshot.configg.colors.dark as darkcss
	css = darkcss.default_stylesheet(plastique=True)
	css += """
		QComboBox,QPushButton,QAbstractSpinBox,QLineEdit,QTextEdit,QPlainTextEdit,QAbstractView,QTreeView
		{
		    color: rgb(22, 22, 22);
		}

		QComboBox:hover,QPushButton:hover,QAbstractSpinBox:hover,QLineEdit:hover,QTextEdit:hover,QPlainTextEdit:hover,QAbstractView:hover,QTreeView:hover
		{
		    border: 1px solid #3daee9;
		}
		"""
	from qshot import Path
	toolkit_std_dark = Path(qshot.ROOT+r"\qt\tank\toolkit_std_dark.css").read()
	qapp.setStyleSheet(toolkit_std_dark)


class LoggingThread(QtCore.QThread):
	count = 0
	def __init__(self, parent):
		super(LoggingThread, self).__init__(parent)
		self.logger1 = loggers.getLogger('qshot.LoggingThread1')
		self.logger2 = loggers.getLogger('qshot.LoggingThread2')

	def run(self):
		while 1:
			msg = 'Hello %i' % self.count
			self.logger1.info('%i: LOG 1, info message (level %i)'        %  (self.count, loggers.INFO))

			self.logger2.debug(   '%i: LOG 2, debug message (level %i)'   %  (self.count, loggers.DEBUG))
			self.logger2.info(    '%i: LOG 2, info message (level %i)'    %  (self.count, loggers.INFO))
			self.logger2.warn(    '%i: LOG 2, warning message (level %i)' %  (self.count, loggers.WARN))
			self.logger2.error(   '%i: LOG 2, error message (level %i)'   %  (self.count, loggers.ERROR))
			self.logger2.critical('%i: LOG 2, critical message (level %i)'%  (self.count, loggers.CRITICAL))
			self.count += 1
			time.sleep(1)

def demo():
	# Allow the system some time to start listening
	#time.sleep(1)

	#from qshot.loggers2 import createLogger
	#from qshot.loggers import register_logger
	#import createQshotLogger, ROOT_LOGGER, QSHOT_LOGGER

	loggers = [
	    logging.getLogger(''),
	    logging.getLogger('qshot'),
	    logging.getLogger('qshot.LogView')]

	for logger in loggers:
		for func in ('nag2','nag','debug','info','important','warn','error','critical'):
			getattr(logger, func)(func)

	ROOT_LOGGER.handlers = []
	for logger in loggers:
		for func in ('nag2','nag','debug','info','important','warn','error','critical'):
			getattr(logger, func)(func)

	##try:
	##	foo(bar)
	##except Exception as err:
	##	lg = logging.getLogger('qshot')
	##	lg.exception(err)
	#thread = LoggingThread(window)
	#thread.start()

SHOTGUN_STYLE = False

if __name__=='__main__':
	import qshot.loggers2
	qshot.loggers2.QSHOT_LOGGER.level = 0

	qapp = QtGui.QApplication([])
	window = MainWindow()
	window.resize(900, 600)
	if QtGui.DARKSCHEME:
		if SHOTGUN_STYLE:
			from qshot import Path
			toolkit_std_dark = Path(qshot.ROOT+r"\qt\tank\toolkit_std_dark.css").read()
			qapp.setStyleSheet(toolkit_std_dark)
		else:
			import qshot.qt.style as style
			extraStyle = """
			    QWidget{
			        background-color: rgb(60, 60, 60);}
			    QPlainTextEdit{
			        background-color: rgb(60, 60, 60);
			        color:rgb(100, 100, 100);}"""
			style.applyStyle(window, 'dark', appendCss=extraStyle)

	window.show()

	import qshot.qt.qthelpers as qth
	qth.addWidgetToolTips(window)

	qapp.exec_()