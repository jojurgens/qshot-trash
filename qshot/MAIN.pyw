import time, sys, os
from socket import gethostname

# modify sys.path for this Python session, so that this version of qshot will load
here = os.path.dirname(os.path.dirname(__file__))
for i, p in enumerate(sys.path):
	if 'qshot' in p and p!=here:
		sys.path[i] = here
		break

import qshot
import qshot.gui.main
#qshot.gui.main.ROLLBAR = True

##class ErrorHandler(object):
##	def __init__(self):
##		pth = r'S:/pipeline/qscripts/qscripts_jj/qscripts/packages/qshot/qcut_1_3/qshot'
##		self.fname = '%s/_errorlog_%s_%s_%s.txt' %\
##		             (pth, gethostname(), os.environ.get('USER', os.environ.get('USERNAME')),
##		              time.strftime("%Y-%m-%d %I-%M%p"))
##
##
##	def write(self, string):
##		string = string or ''
##		handler = open(self.fname, "w")
##		handler.write(string)
##		handler.close()


class SwallowStdOut:
	def write(self, string):
		# Receive all print statements and swallows them. Put breakpoints here to
		# figure out where prints we want to get rid of are coming from
##		if 'Attempting to add QLayout' in string: # sys.stderr
##			string
##		if 'Could not parse stylesheet' in string:# sys.stderr
##			string
		if string not in ('','\n',' '):
			string
		string
	def close(self):
		pass
	def flush(self):
		pass

##def main(no_chrome=True, dark=True):
##	import qshot
##	#logdir = os.path.join(qshot.__file__.lower().split('qscripts_')[0],  'logs')
##	logdir = r'S:\pipeline\qscripts\logs'
##	if not os.path.exists(logdir):
##		try:
##			os.mkdir(logdir)
##		except:
##			pass
##
##	error_log = ''
##	if os.path.exists(logdir):
##		try:
##			error_log =  '%s/qshot_%s_%s_%s_%s.txt' %\
##				(logdir, qshot.__version__, gethostname(),
##				 os.environ.get('USER', os.environ.get('USERNAME')),
##				 time.strftime("%Y-%m-%d %I-%M%p"))
##
##			sys.stdout = SwallowStdOut()
##			sys.stderr = open(error_log, 'a')
##			qshot._SESSION['error_log'] = error_log
##		except:
##			pass
##
##	return qshot.gui.main.main(error_log=error_log)


if __name__=='__main__':
	if os.path.exists('C:/qvisten_pipeline/qshot/ENABLE_QSHOT_ERROR_REPORTING.txt'):
		try:
			sys.stdout = SwallowStdOut()
			sys.stderr = SwallowStdOut()
			gui = qshot.gui.main._run_with_rollbar()
		except Exception as err:
			print err
			gui = qshot.gui.main.main(exec_=True)
	else:
		gui = qshot.gui.main.main(exec_=True)

##	gui.show()
##	from qshot.qt import QtGui
##	sys.exit(QtGui.QApplication.instance().exec_())
