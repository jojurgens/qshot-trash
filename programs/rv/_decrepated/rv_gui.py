import time
from qshot.qt import QtCore
from qshot.qt import QtGui

#import qshot.lib.helpers as h
try:
	import ui.rv_ui as rv_ui
except:
	import rv_ui

	def plural(value, word, plural=None):
		'''Prints number of something. Singular if just 1, plural if more.'''
		if value==1:
			return str(value)+' '+word
		else:
			if plural: # plural form defined
				return str(value)+' '+plural
			else:
				return str(value)+' '+str_plural(word)

def sec2str(t, pretty=True, shortname=False, microseconds=None):
	'''Convert a number representing floating point seconds to string.'''
	if t<10 and microseconds is None:
		microseconds = True

	if not shortname:
		names = ['hours', 'minutes', 'seconds', 'micro seconds']
	else:
		names = ['hr', 'min', 'sec', 'ms']

	if t<0.001 and t>0.0001:
		return pretty and '%s %s a' % (round(t, 4), names[2]) or '00:00:00'
	if t<0.0001:
		return pretty and '0.0 %s b' % names[2] or '00:00:00'
	#prinxt t
	rediv = lambda ll,b : list(divmod(ll[0],b)) + ll[1:]
	vals = tuple(reduce(rediv,[[t*1000,],1000,60,60]))
	h,m,s,ms = [int(v) for v in vals]
	ms=round(ms,1)

	if pretty:
		text = ''
		if h:
			text = '%s %s, ' % (h, names[0])
		if text or m:
			text += '%s %s, ' % (m, names[1])
		if text or s or ms :
			if microseconds and ms or ms and s==0:
				text += '%s.%02d %s' % (s, ms, names[2])
			else:
				text += '%s %s' % (s, names[2])
		return text
	else:
		if microseconds:
			return "%02d:%02d:%02d.%02d" % (h,m,s,ms)
	return "%02d:%02d:%02d" % (h,m,s)



class RvBox(rv_ui.Ui_Form):
	def __init__(self, parent, owner=None, shots=None, audio=''):
		super(RvBox, self).__init__()
		self._parent = parent
		self._owner = owner
		self.SHOTS = shots
		self._audio = audio
		self.setupUi(parent)
		self._rv = None
		self.app = QtGui.QApplication.instance()
		self.initSlots()


	def initSlots(self):
		self.button_play_all.clicked[bool].connect(self.play)
		#self.button_export_movie.clicked[bool].connect(self.convert)
		self.button_kill_rvs.clicked[bool].connect(self.kill)

	def update(self, shots, audio=None):
		self.SHOTS = shots
		self._audio = audio

##	def getShots(self):
##		shotlist = []
##		for s in self.SHOTS:
##			shotlist.append({
##				'cut_in': s['cut_in'],
##				'cut_out': s['cut_out'],
##				'imseq': s['imseq'],
##			    'name': s['name']})
##			#shotlist[-1]['cut_out'] = shotlist[-1]['cut_in'] + 5
##		return shotlist

##	def getAudio(self):
##		if self._audio:
##			return self._audio
##		return r'N:/solan/edit/audio/sequences/%s.wav' % self._owner.getSeqName()


	def play(self, shots=None, audio=None, gaps=0, ___audio_export=False,
	         initial_audio_offset = 0, UGLY=239239, **kwargs):
		if not isinstance(UGLY, bool):
			raise ValueError('UGLY')
		# todo: don't take shots, audio args - except WHICH items in playlist to play
		# only set shots, audio in init
		shots = shots or self.SHOTS
		if not shots:
			QtGui.QMessageBox.critical(None, 'Error',
				                   'Could not find image sequences',
				                   QtGui.QMessageBox.Ok, QtGui.QMessageBox.Cancel)
			return

		audio = audio or self._audio

		# disable the play button for a second to avoid doubleclicks
		self.button_play_all.setDisabled(True)
		self.button_play_all.setText('Loading...')
		self.app.processEvents()


		import rv
		reload(rv)
		self._rv = rv.Rv(
			INPUT = shots,
			AUDIO = audio,
		    gaps = gaps,
		    UGLY = UGLY,
		    initial_audio_offset = initial_audio_offset,
		    **kwargs
		)

		self._rv.play()

		# doubleclick signal?
		time.sleep(1)
		self.button_play_all.setEnabled(True)
		self.button_play_all.setText('Play All')


##	def beforePlay(self, shots):
##		if not shots:
##			QtGui.QMessageBox.critical(None, 'Error',
##				                   'Could not find image sequences',
##				                   QtGui.QMessageBox.Ok, QtGui.QMessageBox.Cancel)
##			return
##
##		self.button_play_all.setDisabled(True)
##		self.button_play_all.setText('Loading...')
##		self.app.processEvents()



##	def convert(self, shots=None, UGLY=2334, **kwargs):
##		if not isinstance(UGLY, bool):
##			raise ValueError('UGLY')
##		shots = shots or self.SHOTS
##		errors = []
##		happy = []
##
##		self._owner.window.setDisabled(True)
##		#self.app.processEvents()
##		#self._owner.dockWidget.setDisabled(True)
####		progr = self._owner.progressBar = ProgressBarWin()
####		progr.progressbar.setMinimum(1)
####		progr.progressbar.setMaximum(len(shots))
##		import rv
##
##		tm = time.time()
##		for i, s in enumerate(shots):
##			RV = rv.Rv(
##			    INPUT = [s],
##			    AUDIO = self._audio,
##			    UGLY = UGLY
##			    #overlay = {'name': s['name'], 'projectname': 'Solan Animatic 2', 'copyright': 'Qvisten/Maipo'}
##			)
##
##			try: # signal
##				self._owner.window.setStatusTip('Converting %s of %s: %s' \
##				                                % (i+1, len(shots), s['name']))
##			except:
##				pass
##
##			prinxt '\n' + ('-'*80) + '\n'
##			prinxt 'Converting %s of %s: %s' % (i+1, len(shots), s['name'])
##			self.app.processEvents()
##
##			result = RV.convert('n:/solan/edit/testing/%s_animatic.mov' % s['name'])
##
##			if result:
##				happy.append(RV)
##			else:
##				errors.append(RV)
##
####		progr.hide()
##		self._owner.window.setStatusTip('')
##		self._owner.window.setEnabled(True)
##		self.app.processEvents()
##
##		count = plural(len(shots), 'shot')
##		timestr = sec2str(time.time()-tm)
##		QtGui.QMessageBox.information(self._owner.window, 'Export finished',
##		                           'Exported %s in %s' % (count, timestr),
##				                   QtGui.QMessageBox.Ok, QtGui.QMessageBox.Cancel)

	def kill(self, x):
		import rv
		rv.kill(x)

if __name__=='__main__':
	#app = QtGui.QApplication([])
	#widget = QtGui.QWidget()
	import ui.solan_shots
	from qtlib.core import launch

	launch(RvBox, shots=ui.solan_shots.SHOTS,
	       audio=r'N:\solan\edit\audio\sequences\q026.0.wav',
	       dark=False)#, widget)#, app, runs=True)