import os, sys, time
from qshot.qt import QtCore, QtGui

from qshot.lib.qpath import Path
import qshot.shotlist
import qshot.projectpaths as pp
import qshot.qt.icons as qicons

_do_copy = True


class ShotShitThread(QtCore.QThread):
	progressUpdate = QtCore.pyqtSignal(int)
	progressMessage = QtCore.pyqtSignal(str)
	progressMax = QtCore.pyqtSignal(int)
	progressbar_title = 'Doing stuff'

	def __init__(self, parent=None, projectname='', seqname='', data=None,
	             exit_on_close=False):
		#super(CopyFilesThread, self).__init__(parent)

		super(ShotShitThread, self).__init__(None)

		self.progressBar = ProgressBarWin(parent, width=350,
                                          title=self.progressbar_title,
		                                  exit_on_close=exit_on_close)

		self.progressUpdate.connect(self.progressBar.setValue)
		self.progressMessage.connect(self.progressBar.setText)
		self.progressMax.connect(self.progressBar.setMaximum)

		self.paths = pp.GetImageSequence(projectname)
		self.boogers = data
		self.seqname = seqname
		self.projectname = projectname

		self.progressUpdate.emit(0)
		self.progressBar.show()

##	def get_sequences(self):
##		xmldir = Path('N:/pelle2/edit/publish/xml')
##		files = [f for f in xmldir.files('*.xml') if 'animatic' not in f]
##		seqs = [f.stem.str for f in files]
##		return seqs

	def get_seq_data(self):
		if self.seqname:
			sequences = [self.seqname]
		else:
			sequences = qshot.shotlist.get_sequences('pelle2')

		boogers = []

		if not self.seqname:
			self.progressMax.emit(len(sequences))

		for i, seq in enumerate(sequences):
			if self.progressBar.cancelled:
				return False

			if not self.seqname:
				self.progressUpdate.emit(i+1)
				self.progressMessage.emit('Reading shotlist: '+seq)

			cutlist = qshot.shotlist.ShotList(projectname=self.projectname,
			                                  step='block',
			                                  seqname=seq,
			                                  datasource='maya',
			                                  get_image_sequence = False,
			                                  get_thumbnails = False)

			if cutlist.shots:
				boogers.append((seq, cutlist.shots))
		return boogers


	def run(self):
		if not self.boogers:
			self.boogers = self.get_seq_data()

		self.time = time.time()

		for seqnum, (seqname, shots) in enumerate(self.boogers):
			#self.progressBar.setWindowTitle('Mirroring '+seqname)
			if self.progressBar.cancelled:
				self.when_done(True)
				return
			self.progressMax.emit(len(shots))

			self._do_sequence(seqname = seqname,
			                  seqnum = seqnum + 1,
			                  shots = shots)

		#self.progressBar.hide()
		self.when_done()

	def when_done(self):
		self.progressBar.hide()


class CopyFilesThread(ShotShitThread):
	message_text = (
	    'Syncing %(seqnum)s of %(seqcount)s sequences:  %(seqname)s\n'
	    'Shot %(shotname)s (%(step)s) - '
	    '%(shotnum)s of %(shotcount)s shots'
	    '/ %(filecount)s files.')

	progressbar_title = 'Mirroring files'

	placeholder = Path(r"N:\pelle2\_config\placeholders\black_1280x720")

	def __init__(self, *args, **kwargs):
		self.zero_size = []
		super(CopyFilesThread, self).__init__(*args, **kwargs)

	def _do_sequence(self, seqname='', seqnum=0, shots=None):
		seqcount = len(self.boogers)

		for step in ('block', 'light'):
			self.progressUpdate.emit(0)
			for shotnum, s in enumerate(shots):
				f = self._do_copy(seqname=seqname,
				                  seqnum=seqnum,
				                  seqcount=len(self.boogers),
				                  s=s,
				                  shotnum=shotnum+1,
				                  shotcount=len(shots),
				                  step=step)

				if self.progressBar.cancelled:
					print 'DIE, MUTHAFUCKA 2'
					return

		if not self.progressBar.cancelled:
			#self.progressBar.setWindowTitle('Mirroring %s audio files' % (seqname))
			self.progressMessage.emit('Syncing audio files')

			audiodir = self.paths.GET('audio_sequence', seqname=seqname).parent
			if not audiodir.exists():
				return

			audiofiles = audiodir.files('*.wav')
			self.progressMax.emit(len(audiofiles))

			for i, wav in enumerate(audiofiles):
				if self.progressBar.cancelled:
					print 'DIE, MUTHAFUCKA 3'
					return

				self.progressUpdate.emit(i+1)
				local = self.paths.get_local_path(wav)
				try:
					print 'copy AUDIO', wav, local
					wav.copy(local)
				except Exception as err:
					print 'ERROR', f
					print err.__class__.__name__, err

	def _do_copy(self, seqname=None, step=None, seqnum=None, s=None, seqcount=None,
	            shotcount=None, shotnum=None):
		self.progressUpdate.emit(shotnum)
		shotname = s['name']

		imseq_server = self.paths.get_image_sequence(seqname=seqname,
		                                             shotname = s['name'],
		                                             step = step,
		                                             cut_in = s['cut_in'],
		                                             cut_out = s['cut_out'])

		if not imseq_server.parent.exists():
			return

		files = imseq_server.parent.files(types=['jpg','png'])
		filecount = len(files)

		print ('Syncing '+shotname+' '+step)

		message = self.message_text % locals()
		if self.zero_size:
			message += '\nReplaced %s 0kb files with placeholders' % len(self.zero_size)
		self.progressMessage.emit(message)

		for filenum, f in enumerate(files):
			if self.progressBar.cancelled:
				break
			local = self.paths.get_local_path(f)
			try:
				if _do_copy:
					if f.size() == 0:
						(self.placeholder + f.ext).copy(local, overwrite=True)
						print 'ZERO', f
						self.zero_size.append(f)
					else:
						print 'copy', f, local
						f.copy(local)
			except Exception as err:
				print 'ERROR', f
				print err.__class__.__name__, err

	def when_done(self, cancelled=False):
		seqnum = self.seqname and '1 sequence' or '%s sequences' % len(self.boogers)
		timed = int(time.time()-self.time)

		message =  'Synced %(seqnum)s in %(timed)s seconds.' % locals()
		if self.zero_size:
			message += '\nReplaced %i empty files with placeholders' % len(self.zero_size)

		self.progressBar.progressBar.hide()
		self.progressBar.pushButton.hide()
		self.progressMessage.emit(message)


class CheckFilesThread(CopyFilesThread):
	message_text = (
	    'Checking %(seqnum)s of %(seqcount)s sequences:  %(seqname)s\n'
	    'Shot %(shotname)s - '
	    '%(shotnum)s of %(shotcount)s shots'
	    '/ %(filecount)s files.\n\n'
	    'Found %(num_zero)s files of 0 kb.')
	#'Found %(missing_dirs)s missing shot folders')

	progressbar_title = 'Check files'

	def __init__(self, check_size=True, check_exists=True, **kwargs):
		self.check_size = check_size
		self.check_exists = check_exists
		self.zero_size = []
		self.missing_dirs = []

		pth = 'N:/pelle2/_config/render_errors'
		from socket import gethostname
		user = os.environ.get('USER', os.environ.get('USERNAME'))
		self.logfile = Path('%s/%s_%s_%s.txt' % (pth, time.strftime("%Y-%m-%d_%H-%M-%S"),
		                                         gethostname(), user))
		super(CheckFilesThread, self).__init__(**kwargs)

	def _do_sequence(self, seqname, seqnum, shots):
		print '_do_sequence', seqname
		seqcount = len(self.boogers)
		num_zero = 0
		shotcount = len(shots)

		for step in ('block', 'light',):
			self.progressUpdate.emit(0)
			for shotnum, s in enumerate(shots):
				self.progressUpdate.emit(shotnum)

				shotname = s['name']
				imseq = self.paths.get_image_sequence(seqname=seqname,
		                                             shotname = s['name'],
		                                             step = step,
		                                             cut_in = s['cut_in'],
		                                             cut_out = s['cut_out'])
				if not imseq.parent.exists():
					self.missing_dirs.append(imseq.parent)
					continue

				jpg = self.projectname=='solan' and '*.jpeg' or '*.jpg'
				files = imseq.parent.files()

				for f in files: # f  = files[0]
					if not f.ext.lower() in ('.exr','.jpg','.jpeg','.png','.tif', '.tga','.dpx'):
						continue
					if f.size() == 0:
						self.zero_size.append((s, f))

					num_zero = len(self.zero_size)
					filecount = len(files)
					missing_dirs = len(self.missing_dirs)
					self.progressMessage.emit(self.message_text % locals())

				if self.progressBar.cancelled:
					self.when_done(True)
					return

	def when_done(self, cancelled=False):
		message = ('', ('Checking was cancelled by user. This log only shows '
		                'errors found up to that point.\n'))[cancelled]
		found_errors = False
		if self.zero_size:
			messsage = (str('-'*80) +  '\nZERO SIZE FILES:\n' + \
			            '\n'.join([f[1] for f in self.zero_size]))
		else:
			message = 'No zero size files found'

		print messsage

		self.logfile.write(messsage)
		self.progressBar.progressBar.hide()
		self.progressBar.pushButton.hide()

		seqnum = self.seqname and '1 sequence' or '%s sequences' % len(self.boogers)
		finished_message = ('Finished checking %s in %s seconds.\n'
		                    'Found %s zero size files') \
		    % (seqnum, int(time.time()-self.time), len(self.zero_size))
		self.progressMessage.emit(finished_message)



class SyncImseqs(object):
	__thread_class__ = CopyFilesThread

	def __init__(self, projectname='pelle2', cache=False,
                 parent=None, exit_on_close=False):
		self.parent = parent
		self.cache = cache
		self.projectname = projectname
		self.exit_on_close = exit_on_close
		self.threads = []
		self.boogers = None
		self.data = None#self.cache and Path('fistfuck.pcl').read(pickle=True) or None

	def _run(self, **kwargs):
		thread = self.__thread_class__(self.parent,
		                               projectname = self.projectname,
		                               exit_on_close = self.exit_on_close,
		                               **kwargs)
		self.threads.append(thread)
		thread.start()


	def run_all(self):
		thread = self._run(data=self.data)

	def run_seq(self, seqname):
		thread = self._run(seqname=seqname)


##	def run_all(self):
##		#if self.cache:
##		#data = self.cache and Path('fistfuck.pcl').read(pickle=True) or None
##
##		thread = CopyFilesThread(self.parent,
##	                             projectname = self.projectname,
##	                             data = self.data,
##	                             exit_on_close = self.exit_on_close)
##		self.threads.append(thread)
##		thread.start()
##
##	def run_seq(self, seqname):
##		sethread = CopyFilesThread(self.parent,
##	                             projectname = self.projectname,
##	                             seqname = seqname,
##	                             exit_on_close = self.exit_on_close)
##		self.threads.append(thread)
##		thread.start()


class CheckImseqs(SyncImseqs):
	__thread_class__ = CheckFilesThread

	def __init__(self, check_size=True, check_exists=True, **kwargs):
		self.check_size = check_size
		self.check_exists = check_exists
		super(CheckImseqs, self).__init__(**kwargs)


class ProgressBarWin(QtGui.QDialog):
	def __init__(self, parent=None, app=None, width=200, exit_on_close=None, title='Processing'):
		super(ProgressBarWin, self).__init__(parent)

		self.setWindowTitle(title)
		self.setWindowIcon(qicons.icon(qicons.actions.sync))

		self.width = width
		self.exit_on_close = exit_on_close
		self.cancelled = False

		self.setupUi(self)
		self.pushButton.clicked[bool].connect(self.cancel)

		self.show()
		#self.app.processEvents()

	def setupUi(self, Dialog):

		Dialog.resize(self.width, 0)
		Dialog.setMinimumSize(QtCore.QSize(self.width, 0))
		self.verticalLayout = QtGui.QVBoxLayout(Dialog)

		self.horizontalLayout = QtGui.QHBoxLayout()

		self.progressBar = QtGui.QProgressBar(Dialog)
		self.progressBar.setMinimum(0)
		self.progressBar.setMaximum(0)
		self.progressBar.setValue(-1)

		self.horizontalLayout.addWidget(self.progressBar)
		self.pushButton = QtGui.QPushButton(Dialog)

		self.horizontalLayout.addWidget(self.pushButton)
		self.verticalLayout.addLayout(self.horizontalLayout)
		self.label = QtGui.QLabel(Dialog)
		#self.label.setMinimumSize(QtCore.QSize(self.width-40, 30))

		self.verticalLayout.addWidget(self.label)

		QtCore.QMetaObject.connectSlotsByName(Dialog)

		#Dialog.setWindowTitle(title)
		self.pushButton.setText('Cancel')
		#self.label.setText('Starting')

	def closeEvent(self, x):
		self.cancel()

	def cancel(self, *x):
		self.hide()
		self.cancelled = True
		if self.exit_on_close:
			sys.exit(0)

	def setMinimum(self, size):
		self.progressBar.setMinimum(size)

	def setMaximum(self, size):
		self.progressBar.setMaximum(size)

	def setText(self, text):
		#return
		self.label.setText(text)
		#QtGui.QApplication.processEvents()

	def setValue(self, value):
		self.progressBar.setValue(value)
		#self.progressBar.update()
		#QtGui.QApplication.processEvents()

if __name__=='__main__':
	app = QtGui.QApplication([])
	# important: class must be cast to object, or thread may be destroyed prematurely
##	check = CheckImseqs('pelle2', exit_on_close=True)
##	check.run_all()
##	#check.run_seq('q048.0')

	sync = SyncImseqs('pelle2', exit_on_close=True)
	sync.run_all()
	#sync.run_seq('q034.0')



	import sys
	sys.exit(app.exec_())