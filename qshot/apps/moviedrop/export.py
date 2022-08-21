from __future__ import print_function

import os
from qshot import loggers
from qshot import Path
from qshot.lib import qpath
from qshot.qt import QtGui
import qshot.programs.rv.rv as rv
import qshot.config as CONFIG
from . import rvio_qthread
from . import outputlog_window
from qshot.qsix import unicode
from qshot.qsix import reload
from qshot.qsix import map2

# blahrggh - move to global
RV_DEFAULTS = {
    'outfps': 24,
    'outgamma': 0.8,
    'rthreads': 6,
    'quality': 0.9,
    'codec': 'avc1'
}

EXPORT_THREAD = False

class ExportMovies(object):

	__logname = 'apps.export_movie.gui.Export'
	__debug = loggers.getLogger(__logname).debug
	__info = loggers.getLogger(__logname).critical

	def __init__(self,
	             thread_parent_widget=None, # move to qt
	             shots=None,
	             individual_files = True,
	             sequence_path = '',
	             sequence_filename = '',
	             export_movie  = True,
	             export_imseq  = False,
	             image_format  = 'jpg',
	             rv_outfps     = RV_DEFAULTS['outfps'],
	             rv_quality    = RV_DEFAULTS['quality'],
	             rv_outgamma   = RV_DEFAULTS['outgamma'],
	             #rv_width     = RV_DEFAULTS['width'],
	             rv_rthreads   = RV_DEFAULTS['rthreads'],
	             rv_max_width  = None,
	             rv_max_height = None,

	             OVERLAY = False,
	             #submit_qube = False,
	             parent_gui = None,

	             batch_start_callback = None,
	             batch_done_callback = None,
	             movie_start_callback = None,
	             movie_done_callback = None,
	             **swallow
	             ):
		self.__debug('')
		if swallow:
			try:
				print( 'unexpected argument to ExportMovies', swallow)
			except:
				print( 'unexpected argument to ExportMovies')

		self.thread_parent_widget = thread_parent_widget
		args = locals().copy()
		del(args['self'], args['thread_parent_widget'])

		self.shots = args.pop('shots')
		self.KILL = False
		self.rv = None

		self.args_rv = {}
		self.callbacks = {} # qt
		for k,v in args.items():
			if k.startswith('rv_'):
				self.args_rv[k.replace('rv_','')] = args.pop(k)
			if k.endswith('_callback'):
				self.callbacks[k] = args.pop(k)
		self.args = args

		self.commands = self.get_commands()


	def cancel(self):
		self.KILL = True


	def emit_callback(self, what, *args, **kwargs):
		self.__debug(what)
		if self.callbacks[what]:
			self.callbacks[what](*args, **kwargs)


##	def run_thing(self, commands=None):
##		self.__debug('submit to Qube or run locally')
##
##		commands = commands or self.commands
##		commands = self._create_parentdirs(commands)
##		if not commands:
##			return
##
##		if self.args['submit_qube']:
##			self.submit(self.commands)
##		else:
##			self.run_process(self.commands)


	def _create_parentdirs(self, commands):
		commands_ok = []
		for cmd in commands:
			parentdir = Path(cmd['output']).parent
			parentdir.mkdir()
		return True

	def get_commands(self):
		self.__debug('')
		reload(rv)

		commands = []
		rv_options = dict((k,v) for k, v in self.args_rv.items() if v!=-1)
		rv_options['session_beta'] = True

		#self.window.setCursor(Qt.BusyCursor)
		#if self.callbacks['
		if self.args['individual_files']:
			for s in self.shots:
				#shotdata = s.copy()
				#input = shotdata.pop('image_sequence')
				#output = self.getOutputPath(shotdata.pop('output_dir'),
				#                            shotdata.pop('output_name'))
				# refactor: don't get Rv over and over again for each shot. Specify which shot convert should do shit on.
				# todo: Shot calss?
				args = s.copy()
				args.update(rv_options)

				output = os.path.join(s['output_dir'], s['output_name'])

				try:
					source = Path(s['image_sequence'])
					# hacjk bugfix 2016
					if source.exists() and source.ext[1:].lower() not in qpath.FILETYPES_MOVIE:
						s['image_sequence'] = source.splitnum('%', join=True).str
				except:
					pass
				#Path(s['output_dir']).mkdir() # just to be on the safe side
				RV = rv.Rv(INPUT=[s],
				           rvio_overlay=self.args['OVERLAY'],
				           **rv_options)
				rvio_command = RV.get_command(output,
				                              max_width=args['max_width'],
				                              max_height=args['max_height'])
				print( rvio_command)

##				rvio_command = rv_play.export_shot__get_command(
##			        s, output, rvio_overlay=self.args['OVERLAY'], **rv_options)

				commands.append(rvio_command)
			return commands

		else:
			# build sequence rvio command
			output = os.path.join(self.args['sequence_path'], self.args['sequence_filename'])
			if not output.endswith('.mov'):
				print( 'Output doesnt end with .mov')
				output += '.mov'
			self.rv = rv.Rv(INPUT=self.shots,
			                rvio_overlay=self.args['OVERLAY'],
			                **rv_options)
			rvio_command = self.rv.get_command(output)
			if rvio_command.startswith('['):
				print( 'WARNING: Single file Rv command')
				rvio_command = rvio_command[1:-1]
			return [rvio_command]

			#rvc = self.rvController(shotdata)
			#output = self.getOutputPath(shotdata[0]['output_dir'], shotdata[0]['output_name'])
			#Path(output).parent.mkdir()
			#rvio_command = rvc.convert(output, execute=False)
			#commands.append(rvio_command)


	def run(self, commands=None):
		self.__debug('')

		commands = commands or self.commands
		self._create_parentdirs(commands)

		import subprocess
		for i, cmd in enumerate(commands):
			print( '%s\nRunning %i of %i:\n%s' % (('-'*80), i+1, len(commands),cmd))
			process = subprocess.Popen(cmd)
##			while 1:
##				stdout = process.stdout.readline().strip()
##				if stdout:
##					prinxt stdout
##					if '(100% done)' in stdout:
##						continue


	def play(self):
		if not self.rv:
			self.get_commands()
		self.rv.play()


	def submit(self, commands=None):
		self.__debug('')
		try:
			import apps.qube
		except:
			import sys
			sys.path.append(r'S:\pipeline\qscripts\qscripts_current\qscripts')
			import apps.qube
		import qrender.submit.renderargs as ra
		from qrender import config as rconfig
		jobs = []

		commands = commands or self.commands
		self._create_parentdirs(commands)

		self.emit_callback('batch_start_callback')

		for cmd in commands:
			if self.KILL:
				message = 'Submitted %s of %s jobs: %s' \
				    % (len(jobs), len(commands), ', '.join(map2(str, [j['id'] for j in jobs])))
				self.emit_callback('batch_done_callback', message)
				return

			projectname = ''
			if 'kongsberg_ics' in cmd:
				projectname = 'kongsberg_ics: '
			name = cmd.split('/')[-1].split('\\')[-1].split('.mov')[0]
			name = projectname+'%s (qshot rvio, %s)' % (name, os.environ.get('USERNAME', os.environ.get('USER', '')))
			ARGS = {
			    'name': name,
			    'cpus': 1,
			    'groups': 'rvio', # yeah yeah watev
			    'prototype': 'cmdline',
			    'priority': 40,
			    'reservations': 'host.processors=1+,global.rvio=1',
			    #'agenda':   None, # qb.genchunks(1, '1'), # don't split job
			    'package': {'-o':         cmd.output,

			                '-codec':     cmd.codec,
			                '-quality':   cmd.quality,
			                '-outfps':    cmd.outfps,
			                #'-overlay':   self._get_overlay(frameburn),# temp hack

			                '-rthreads':  cmd.rthreads,
			                '-outgamma':  cmd.outgamma,
			                '-outres':    cmd.outres,
			                #'-v': 1,  # verbose
			                #'-vv': 1, # very verbose
			                'cmdline': str(cmd),
			                'executable':        cmd.executable,
			                'input':             'xxx',
			                'rangeExecution':    'individual',
			                'simpleCmdType':     'RV (rvio)',
			                'regex_errors':      rconfig.get_regex_errors('rvio'),
			                'regex_highlights':  rconfig.regex_highlights['rvio'],
			                'regex_outputPaths': rconfig.regex_outputPaths['rvio']
			            }}
			for k, v in ARGS.items():
				if isinstance(v, unicode):
					ARGS[k] = str(v)
			for k, v in ARGS['package'].items():
				if isinstance(v, unicode):
					ARGS['package'][k] = str(v)

##			# SUBMIT
##			py = Path(r'N:\rulletrappen\editorial\rv\%s.py'%name.split(' ')[1])
##			import pprint
##			py.write('SHOTS = ' + pprint.pformat(ARGS))

			job = apps.qube.submit(ARGS)[0]
			jobs.append(job)

			self.emit_callback('movie_done_callback', job)

		if len(jobs)==1:
			message = 'Submitted 1 job: %i' % jobs[0]['id']
		else:
			message = 'Submitted %s jobs: %s' \
				% (len(jobs), ', '.join(map2(str, [j['id'] for j in jobs])))

		self.emit_callback('batch_done_callback', message)

class ExportMovies_Qt(ExportMovies):
	__logname = 'apps.export_movie.gui.ExportMovies_Qt'
	__debug = loggers.getLogger(__logname).debug
	__info = loggers.getLogger(__logname).info

	def _create_parentdirs(self, commands):
		commands_ok = []
		fail = []
		for cmd in commands:
			parentdir = Path(cmd['output']).parent # not work right w sequence
			if parentdir in fail:
				continue
			try:
				parentdir.mkdir()
				commands_ok.append(cmd)
			except Exception as err:
				fail.append(parentdir)
				message = (u'Failed to create folder:\n%s.\nMovie will not be exported.\n\n'
				           u'Original error message:\n' + unicode(err))%parentdir
				QtGui.QMessageBox.critical(self.thread_parent_widget,
				                           err.__class__.__name__,
			                               message,
			                               QtGui.QMessageBox.Ok)
				continue
		return commands_ok


	def run(self, commands=None):
		self.__debug('')
		commands = commands or self.commands
		self._create_parentdirs(commands)

		if EXPORT_THREAD:
			thread = rvio_qthread.RvioThread(self.thread_parent_widget, commands)

			self.logWindow = outputlog_window.LogWindow(
				parent=None, num_shots=len(commands))

			self.logWindow = outputlog_window.LogWindow.launch(
				parent=None, num_shots=len(commands), dark=True, sysexit=False)

			self.logWindow.setupUi(self.logWindow)
			self.logWindow.show()

			thread.stdoutUpdate.connect(self.logWindow.addText)
			thread.progressUpdate.connect(self.logWindow.setProgress)
			thread.progressMessage.connect(self.logWindow.setMessage)
	##		thread.jobStart.connect(self.onJobStart)
	##		thread.jobDone.connect(self.onJobDone)
	##		thread.jobFailed.connect(self.onJobFailed)
	##		thread.jobCancelled.connect(self.onJobCancelled)
	##		thread.licenseError.connect(self.onLicenseError)
	##		thread.errorMessage.connect(self.showError)

			thread.done.connect(self.logWindow.whenDone)
			#thread.jobFailed.connect(self.logWindow.onError)
			thread.licenseError.connect(self.logWindow.onError)
			thread.errorMessage.connect(self.logWindow.onError)

			self.logWindow.cancel.connect(thread.cancel)
			#self.logWindow.signals.cancel.connect(self.whenDone)


			self.__info('thread.start()')
			thread.start()
		else:
			bat = Path().tempfile(suffix='.bat')
			bat.write('\n'.join(commands))
			bat.startfile()
##		self.rthreads.append(thread)





def split_framerange(start, end, increment=100):
	range_start, range_end = start, end
	offset = 0
	frameranges = []

	while start <= range_end:
		end = start + increment - 1
		if end > range_end:
			end = range_end
		print( start, end)
		frameranges.append((start, end))
		start  = start  + increment
		offset = offset + increment
	return frameranges

def submit_multi_job(name, source, output, start, end, increment=300, outfps=RV_DEFAULTS['outfps']):
	from qrender import config as rconfig
	import apps.qube
	executable = r'S:\pipeline\programfiles\rv\rv-win64-x86-3.12.17\bin\rvio.exe'
	command = '"%(executable)s" "%(sourcestring)s" -inlog -outsrgb  -v -o "%(output)s"'
	Path(output).parent.mkdir()

	frameranges = split_framerange(start, end, increment)

	for i, (start, end) in enumerate(frameranges):
		sourcestring = source % (start, end)
		commandstr = command % locals()
		commandstr = commandstr.replace('*','%06d')
		print( commandstr)

		ARGS = {
			    'name': 'rvio: %s %i-%i (%i/%i)' % (name, start, end, i, len(frameranges)),
			    'cpus': 1,
			    'groups': 'rvio', # yeah yeah watev
			    'prototype': 'cmdline',
			    'priority': 30,
			    'reservations': 'host.processors=1+,global.rvio=1',
			    #'agenda':   None, # qb.genchunks(1, '1'), # don't split job
			    'package': {'-o':         output,
			                'cmdline': str(commandstr),
			                'executable':        executable,
			                'input':             sourcestring,
			                'rangeExecution':    'individual',
			                'simpleCmdType':     'RV (rvio)',
			                'regex_errors':      rconfig.get_regex_errors('rvio'),
			                'regex_highlights':  rconfig.regex_highlights['rvio'],
			                'regex_outputPaths': rconfig.regex_outputPaths['rvio']
			            }}
		apps.qube.submit(ARGS)
"""
multi submit pelle reeel things


##	offset = 0
##	increment = 100
##	length = (end-start)+1
##
##	range_start, range_end = start, end
##
##	while start <= range_end:
##		end = start + increment - 1
##		if end > range_end:
##			end = range_end
##		prinxt start, end
##		start  = start  + increment
##		offset = offset + increment
if __name__=='__main__':
	from qpath import Path
	FILES=Path(r'N:\pelle2\online\2013-04-04_conform\reel_01_v01').files('*dpx', guess=True)

	#frames = [(f.splitnum(as_int=True), f) for f in files]
	frames = [f.splitnum(to_int=True) for f in FILES]
	from operator import itemgetter
	from itertools import groupby
	PIKK = []
	for k, g in groupby(enumerate(frames), lambda (i,x):i-x):
		PIKK.append(map(itemgetter(1), g))

	for pukk in PIKK:
		print( pukk[0],pukk[-1])


##	ranges = [[]]
##	for f in files:
##		if not ranges:
##			ranges[0].append((f.splitnum(as_int)[1], f))
##		previous_frame
####	submit_multi_job('pelle2_reel_04_jpg', r"N:\pelle2\online\2013-04-04_conform\reel_04_v01\reel_04.%06d-%06d#.dpx",
##		             r"N:\pelle2\online\2013-04-04_conform\reel_04_v01_jpg\reel_04.*.jpeg",
##		             146706, 164119)
	reels = ((1,  86351, 109526),
	         (2, 109478, 128754),
	         (3, 128706, 146754),
	         (4, 146706, 164119),
	         (5, 164071, 186791))

##	reels = [(1,  90465, 90467),
##	         (1,  93068, 90467),
##	         (1,  93068, 93070),
##	         (1,  109120, 109122)]
##
##	reels = [(4,  148690, 148806)]

	for i, start, end in reels:
		source = (r"N:\pelle2\online\2013-04-04_conform"+
		          (r"\reel_0%i_v01\reel_0%i" % (i,i)) + ".%06d-%06d#.dpx")
		if i==2:
			source = source.replace('_v01','_v02')

		dest = (r"N:\pelle2\online\2013-04-10_conform_jpg"+\
		        (r"\reel_0%i\reel_0%i."  % (i,i)) + "*.jpeg")
		submit_multi_job('pelle2_reel_0%i'%i, source, dest, start, end)



##		sourcestring =
##		command = '"%(executable)s" "%(sourcestring)" -inlog -outsrgb  -v "%(output)"'
##	ARGS = {
##			    'name': name,
##			    'cpus': 1,
##			    'groups': 'rvio', # yeah yeah watev
##			    'prototype': 'cmdline',
##			    'priority': 40,
##			    'reservations': 'host.processors=1+,global.rvio=1',
##			    #'agenda':   None, # qb.genchunks(1, '1'), # don't split job
##			    'package': {'-o':         output,
##
##			                '-codec':     cmd.codec,
##			                '-quality':   cmd.quality,
##			                '-outfps':    cmd.outfps,
##			                #'-overlay':   self._get_overlay(frameburn),# temp hack
##
##			                '-rthreads':  cmd.rthreads,
##			                '-outgamma':  cmd.outgamma,
##			                '-outres':    cmd.outres,
##			                #'-v': 1,  # verbose
##			                #'-vv': 1, # very verbose
##			                'cmdline': str(cmd),
##			                'executable':        cmd.executable,
##			                'input':             'xxx',
##			                'rangeExecution':    'individual',
##			                'simpleCmdType':     'RV (rvio)',
##			                'regex_errors':      config.get_regex_errors('rvio'),
##			                'regex_highlights':  config.regex_highlights['rvio'],
##			                'regex_outputPaths': config.regex_outputPaths['rvio']
##			            }}
"""

if __name__=='__main__':
	export =  ExportMovies(**{'OVERLAY': False,
	                          'individual_files': False,
	                          'rv_max_height': 720,
	                          'rv_max_width': 1280,
	                          'rv_outfps': 24,
	                          'rv_outgamma': 0.8,
	                          'rv_quality': 1.0,
	                          'rv_rthreads': 6,
	                          'sequence_filename': u'q001.0_anim',
	                          'sequence_path': u'N:/rulletrappen/editorial/sequences/q001.0/shots',
	                          'shots': [{'audio': u'N:/rulletrappen/editorial/sequences/q001.0/audio/q001.0_v01.wav',
	                                     'audio_offset_frames': 0L,
	                                     'cut_in': 1001L,
	                                     'cut_out': 1095L,
	                                     'edit_in': 0L,
	                                     'edit_out': 94L,
	                                     'image_sequence': Path(u'N:/rulletrappen/footage/q001.0/shots/q001.0_s001.0/output_anim/v001/q001.0_s001.0_anim_v001.%04d.jpg')},
	                                    {'audio': u'N:/rulletrappen/editorial/sequences/q001.0/audio/q001.0_v01.wav',
	                                     'audio_offset_frames': 95L,
	                                     'cut_in': 1201L,
	                                     'cut_out': 1699L,
	                                     'edit_in': 95L,
	                                     'edit_out': 593L,
	                                     'image_sequence': Path(u'N:/rulletrappen/footage/q001.0/shots/q001.0_s002.0/output_anim/v001/q001.0_s002.0_anim_v001.%04d.jpg')}],
	                          'submit_qube': False})
	export.run()