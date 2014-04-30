import subprocess, datetime, os, time, signal
try:
	import ctypes
except:
	# not available on 64 bit windows
	ctypes = None


##class Popen(object):
##	def __init__(self, *args, **kwargs):
##		self.process = process(communicate=False, *args, **kwargs):
##	def (self):
##		self.communicate = self.process.communicate()[0]

def process(command, communicate=True, shell=False, stdout=None, stderr=None,
            timeout=None, poll=0.1, prnt=False):
	'''
	Wrapper for subprocess.Popen.

	* Supports killing process on Windows 32 bit if it runs too long.
	* Returns result, *not* ``subprocess.Popen`` object, as long as `communicate``
	is True. TODO: make this clearer.

	Based on http://code.pui.ch/2007/02/19/set-timeout-for-a-shell-command-in-python

	:param str/tuple command:
	  The command to perform.
	:param bool communicate:
	  Return the command result (``process.communicate()[0]``).
	  If False, returns the ``subprocess.Popen`` object itself. Default True.
	:param bool shell:
	  Show shell.
	:param stdout:
	  Override ``subprocess.PIPE``
	:param stderr:
	  Override ``subprocess.PIPE``
	:param float/int timeout:
	  Time to wait (in seconds) before killing process. Returns False if process is killed.
	  Default ``None`` (just keeps running until process returns something.)
	:param float poll:
	  Amount of time (in seconds) to wait between each attempt at getting result
	  from subprocess. Default 0.1


	See http://docs.python.org/library/subprocess.html#subprocess.Popen for more.
	'''
	start = datetime.datetime.now()
	process = subprocess.Popen(command, shell=shell,
	                           stdout = stdout and stdout or subprocess.PIPE,
	                           stderr = subprocess.PIPE)

	#subprocess.check_call([IMAGEMAGICK, source, f])
	if timeout and ctypes is not None:
		#return communicate and process.communicate()[0] or process
		while process.poll() is None:
			time.sleep(poll)
			now = datetime.datetime.now()
			if prnt:
				print 'time evaporated', (now - start).seconds
			if (now - start).seconds> timeout:
				# kill process http://code.activestate.com/recipes/347462/
				# should probably use os.kill on linux
				print 'Process has timed out. Attempting to kill it.'
				ctypes.windll.kernel32.TerminateProcess(int(process._handle), -1)
				print 'Killed process: ', command
				return -1

	if communicate:
		return process.communicate()[0]
	else:
		return process

def process2(command, communicate=True, shell=False, stdout=None, stderr=None,
            timeout=None, poll=0.1, prnt=False):
	'''
	Same as ``process`` except it returns stdout AND stderr. ``process`` is kept
	for backwards compatibility for the time being.
	'''
	start = datetime.datetime.now()
	process = subprocess.Popen(command, shell=shell,
	                           stdout = stdout and stdout or subprocess.PIPE,
	                           stderr = subprocess.PIPE)

	#subprocess.check_call([IMAGEMAGICK, source, f])
	if timeout and ctypes is not None:
		#return communicate and process.communicate()[0] or process
		while process.poll() is None:
			time.sleep(poll)
			now = datetime.datetime.now()
			if prnt:
				print 'time evaporated', (now - start).seconds
			if (now - start).seconds> timeout:
				# kill process http://code.activestate.com/recipes/347462/
				# should probably use os.kill on linux
				print 'Process has timed out. Attempting to kill it.'
				ctypes.windll.kernel32.TerminateProcess(int(process._handle), -1)
				print 'Killed process: ', command
				return -1

	if communicate:
		return process.communicate()
	else:
		return process

def test_timeout():
	snabel = process(__file__+' -t', timeout=2)
	print snabel

if __name__=='__main__':

	import optparse
	parser = optparse.OptionParser()
	parser.add_option('-t', '--timeout', help='test subprocess timeout', dest='bool', \
	                  default=False, action='store_true')
	opts, args = parser.parse_args()
	print opts, args
	i = 0
	if opts.bool == True: # i really don't get this shit
		while 1:
			print i
			i+=1
			time.sleep(0.5)
	"""
	from subprocess import *
	'''
	process = subprocess.Popen(command, shell=False, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
	result = process.communicate()
	print 'Result:',result#command, result[1] and '\n'+result[1] or ''
	return result[1]#,#handleMessages(self.result[1])
	cmd = 'ls /etc/fstab /etc/non-existent-file'
	'''
	p = Popen('suppefisk', shell=True, stdin=PIPE, stdout=PIPE, stderr=STDOUT)#, close_fds=True)
	output = p.stdout.read()
	print output
	try:
		p = Popen('ls', stdout=PIPE, stderr=PIPE)
		stdout, stderr = p.communicate()
	except WindowsError, err:
		outputx = p.stdout.read()
		stdout, stderr = p.communicate()

	print stdout, stderr
	pass
	"""