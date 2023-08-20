import os, sys
import unittest
import coverage

from test_misc import *
from test_resolve import *
from test_template import *


if __name__=='__main__':
	cov_dir = os.path.dirname(__file__) + '/coverage'
	if not os.path.exists(cov_dir):
		os.mkdir(cov_dir)

	cov = coverage.coverage()
	print('Start Coverage')
	cov.start()

	unittest.main(exit=False)

	print('Stopped application')
	cov.stop()
	print('Generate Coverage report to ' + cov_dir)
	cov.html_report(directory=cov_dir)
	print(cov_dir)
	os.startfile(cov_dir)