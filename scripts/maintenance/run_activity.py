from __future__ import print_function
import sys, time
import datetime as dt
import subprocess

if __name__=='__main__':
	import _init
	_init.init(print_=True, called_from=__file__)

from qshot.apps.activity import batch_update
SLEEP = 600

if __name__=='__main__':
	cmd = (r'{python} {script} "{arg}"'\
	       .format(python = sys.executable,
	               script = batch_update.__file__.replace('.pyc', '.py'),
	               arg = ['all'] if len(sys.argv)==1 else sys.argv[1:]))

	while 1:
		print('Execute command: ' + cmd)
		process = subprocess.Popen(cmd, stdout=subprocess.PIPE)
		i = 1
		while i==1:
			stdout = process.stdout.readline().strip()
			if stdout:
				print(stdout)
			else:
				i = 0

		out = process.stdout.readlines()
		for ln in process.stdout:
			print(ln)
		print(process.communicate())

		print('%s - Sleeping %i seconds'
		      % (dt.datetime.now().strftime('%Y-%m-%d %H.%M.%S'), SLEEP))
		time.sleep(SLEEP)