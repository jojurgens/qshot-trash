from __future__ import print_function, division, absolute_import
import os
import sys
import socket
from datetime import datetime

if __name__=='__main__':
	_here = os.path.dirname(__file__)
	if _here == '': _here = os.getcwd()
	import imp as _imp; _x = os.path.dirname(_here)
	while os.path.basename(_x) != 'qshot': _x = os.path.dirname(_x)
	_imp.load_module('startup', *_imp.find_module('startup', [_x])).startup()
	del _here, _x, _imp

import qshot
from qshot import Path
try:
	import deadline_jobtypes as jobtypes
except ImportError:
	from . import deadline_jobtypes as jobtypes

import qshot.loggers2 as loggers
LOG = loggers.getLogger('qshot.apps...submit_rv_session')


def _argparse():
	import _qshot_bootstrap
	parser = _qshot_bootstrap.global_argparse()
	pr = parser
	pr.add_argument('sessionfile',
					help = 'Path to an Rv session file')
	pr.add_argument('output',
					help = 'Movie output path')
	pr.add_argument('-jobname', default='',
					help = 'Name of Deadline job')
	pr.add_argument('-codec',
					choices=['dnxhd', 'h264'],
					help = 'What codec to use')
	pr.add_argument('-fps', type=int, default=qshot.constants.FPS_DEFAULT,
					help = 'Framerate. This is usually taken from Qshot project setting')

	pr.add_argument('-dry_run',
					action='store_true',
					help='Run whole script without actially submitting anything to Deadline')
	pr.add_argument('-sleep',
					type=int,
					help=('Pause for n seconds after submitting, in order to give'
						  ' the user time to read what it says in the command prompt.'
						  ' If submit fails, window will remain open.'))
	return parser


def run(sessionfile, output, jobname='', dry_run=False,
		codec='h264', fps=qshot.constants.FPS_DEFAULT, **swallow):
	datestr =  datetime.now().strftime('%b %d, %H:%M')
	if not output:
		import qshot.projectpaths.movie
	#output = Path(output.replace('.mov', '__outfps__%s__%s.mov' % (codec, datestr)))
	#output = Path(output.replace('.mov', '__outfps__%s__%s.mov' % (codec, datestr)))
##	if not jobname:
	jobname = jobname or output.stem
##		jobname += ' rvio ' + datestr
##	else:
##		jobname += ' ' + datestr

	job = jobtypes.submit_rvio_job2(jobname, sessionfile, output, 1, 1,
									batchname='QShot Rvio '+datestr,
									codec=codec,
									fps=fps, audio='', )
	import qshot
	qshot.report_message('Submitted Rv session file',
						 payload_data={'payload_data1': sessionfile,
									   'payload_data2': output})
	return job


if __name__=='__main__':
	miserable_failure = False
	try:
		parser = _argparse()
		args = parser.parse_args()
		#argstr = (r'S:\pipeline\qshot_storage2\rv\rv_jo.jurgens\2021-04-08\20\ffc8baae-989b-11eb-8184-1860247dfd52.rv'
		#		  r' \\QFILE02\kardemommeby\feature\movies\nissetryne2.mov'
		#		  ' -jobname rvio_test_seq -codec dnxhd')
		#args = parser.parse_args(argstr.split(' '))

		run(**args.__dict__)
	except Exception as err:
		import traceback
		ex_type, ex, tb = sys.exc_info()
		print(traceback.format_exc(tb))
		miserable_failure = True

	if args.sleep:
		import time
		time.sleep(args.sleep)

	if miserable_failure:
		raise type(err), err, sys.exc_info()[2]
