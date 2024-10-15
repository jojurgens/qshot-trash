"""
Simple script to submit an Rv session as an Rvio job
"""

from __future__ import division
import os, sys
from datetime import datetime
import qshot.config.environment as qenv

if sys.version_info.major==2:
	# This script can not be run in Python 3 yet, but we may want to launch
	# argparseqt, which is py3 only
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

	from qshot import loggers
	LOG = loggers.getLogger('qshot.apps...submit_rv_session')

	FPS_DEFAULT = qshot.constants.FPS_DEFAULT
else:
	FPS_DEFAULT = 24

"""
def _argparse(debug=True):
	if debug:
		import _qshot_bootstrap
		parser = _qshot_bootstrap.global_argparse()
	else:
		import argparse
		parser = argparse.ArgumentParser()

	pr = parser
	pr.add_argument('sessionfile',
					help = 'Path to an Rv session file')
	pr.add_argument('output',
					help = 'Movie output path')
	pr.add_argument('-jobname', default='',
					help = 'Name of Deadline job')
	pr.add_argument('-codec', type=str.lower,
					choices=['dnxhd', 'h264'],
					help = 'What codec to use. Use H264 for normal quality, DnxHD for very high quality')
	pr.add_argument('-fps', type=int, default=FPS_DEFAULT,
					help = 'Framerate. This is usually taken from Qshot project setting')

	pr.add_argument('-dry_run',
					action='store_true',
					help='Run whole script without actually submitting anything to Deadline')
	pr.add_argument('-sleep',
					type=int,
					help=('Pause for n seconds after submitting, in order to give'
						  ' the user time to read what it says in the command prompt.'
						  ' If submit fails, window will remain open.'))
	return parser

def argparse_gui():
	# Quick experiment with argparseqt - py3 only
	import argparseqt
	from qtpy import QtCore, QtWidgets
	import argparseqt.gui
	import argparseqt.groupingTools
	import argparseqt.typeHelpers

	app = QtWidgets.QApplication([])

	if len(sys.argv)==1:
		# Hack to avoid errors on empty args
		sys.argv.extend(['input', 'output'])
	parser = _argparse(debug=False)
	dialog = argparseqt.gui.ArgDialog(parser)

	# Parse command line arguments and organize into groups
	cliSettings = argparseqt.groupingTools.parseIntoGroups(parser)

	# Set dialog values based on command line arguments
	dialog.setValues(cliSettings)

	# Show the dialog
	dialog.exec_()

	if dialog.result() == QtWidgets.QDialog.Accepted:
		values = dialog.getValues()
		print('Values:', values)
	else:
		print('User cancelled')
"""

def submit_deadline(sessionfile, output, jobname='',
					codec='h264', width=None, height=None,
					fps=FPS_DEFAULT, dry_run=False, **swallow):
	datestr =  datetime.now().strftime('%b %d, %H:%M')
	jobname = jobname or Path(output).stem

	job = jobtypes.submit_rvio_job(
		jobname   = jobname,
		source     = sessionfile,
		dest       = output,
		start      = 1,
		end        = 1,
		batchname  = 'QShot Rvio '+datestr,
		codec      = codec,
		width      = width,
		height     = height,
		fps        = fps,
		audio      = '',
		dry_run    = dry_run
	)
	import qshot
	qshot.report_message(
		'Submitted Rv session file',
		payload_data={'payload_data1': sessionfile, 'payload_data2': output}
	)
	return job

def rvio_command(sessionfile, output, codec='h264',
				 width=None, height=None, fps=FPS_DEFAULT):
	# type: (str, str, str, int, int, int) -> str
	flags = [
		sessionfile,
        '-fps %s -v ' % fps,
    ]

	if codec=='h264':
		flags.append('-codec "libx264"')
		if width and height:
			# Make sure dimensions are divisible by 2, or conversion will fail
			width = width // 2 * 2
			height = height // 2 * 2
			flags.append('-outres %i %i ' % (width, height))

		flags.append(' '.join([
			'-outparams',
			'pix_fmt=yuv420p', # Sets pixel format to YUV420p - dividing color info into one luminance and two chrominance components
			'vcc:b=2000000', # Video bitrate at 2 Mbps
			'acc:b=160000', # Audio bitrate at 160 kbps

			# GOP size of 30 frames, defining the interval between I-frames in the\
			# video stream. Smaller GOP sizes typically improve error recovery and\
			# make seeking easier but can increase file size.
			'vcc:g=30',

			# Uses High profile for better compression
			'vcc:profile=high',

			# Number of B-frames to 0. B-frames can improve video quality but require
			# more processing power for encoding and decoding.
			'vcc:bf=0'
		]))
	else:
		flags.extend([
			'-codec "dnxhd"',
			'-outparams pix_fmt=yuv422p vcc:b=36000000',
			'-outres 1920 1080'
		])

	flags.append('-o "%s"' % output)
	cmdstring = '%s %s' % (qenv.get_rv('rvio'), '  '.join(flags))
	return cmdstring

def batch_run_local(local_jobs, outputdir, codec='h264', dry_run=False):
	commands = []
	for entry in local_jobs:
		cmd = rvio_command(entry['sessionfile'], Path(outputdir, entry['filename']), codec,
						   entry['width'], entry['height'], entry['fps'])
		commands.append(cmd)
	print('\n'.join(commands))

	if not dry_run:
		# Write a bat file with all commands and execute it
		outputdir = Path(outputdir)
		outputdir.mkdir()

		bat = Path().tempfile(prefix='qshot_rvio_batch_', suffix='.bat')
		bat.write('\n'.join(commands))
		bat.startfile()
		outputdir.startfile()
	return commands


def run_local(sessionfile, output, codec='h264',
			  width=None, height=None, fps=FPS_DEFAULT,
			  dry_run=False, **swallow):

	cmdstring = rvio_command(sessionfile, output, codec, width, height, fps)
	print(cmdstring)

	if not dry_run:
		dirname = os.path.dirname(output)
		if not os.path.exists(dirname):
			os.makedirs(dirname)
		os.system('start '+cmdstring)
		os.startfile(dirname)
	return cmdstring

"""
if __name__=='__main__':
	if sys.version_info.major==3:
		argparse_gui()
	else:
		miserable_failure = False
		try:
			parser = _argparse()
			args = parser.parse_args()

			run(**args.__dict__)
		except Exception as err:
			import traceback
			ex_type, ex, tb = sys.exc_info()
			print(traceback.format_exc(tb))
			miserable_failure = True

		if args.sleep:
			import time
			time.sleep(args.sleep)

		##if miserable_failure:
		##	raise type(e), e, sys.exc_info()[2]
"""

