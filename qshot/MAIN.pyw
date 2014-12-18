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
		pass
	def close(self):
		pass
	def flush(self):
		pass

def main(no_chrome=True, dark=True):
	import qshot
	#logdir = os.path.join(qshot.__file__.lower().split('qscripts_')[0],  'logs')
	logdir = r'S:\pipeline\qscripts\logs'
	if not os.path.exists(logdir):
		try:
			os.mkdir(logdir)
		except:
			pass

	error_log = ''
	if os.path.exists(logdir):
		try:
			error_log =  '%s/qshot_%s_%s_%s_%s.txt' %\
				(logdir, qshot.__version__, gethostname(),
				 os.environ.get('USER', os.environ.get('USERNAME')),
				 time.strftime("%Y-%m-%d %I-%M%p"))

			sys.stdout = SwallowStdOut()
			sys.stderr = open(error_log, 'a')
		except:
			pass

	qshot.gui.main.QshotWindow.launch(step = 'block',
	                                  dark = dark,
	                                  no_chrome = no_chrome,
	                                  error_log = error_log)


if __name__=='__main__':
	##	try:
	##		qshot.gui.main._run_with_rollbar()
	##	except:
	##		# satan
	main()