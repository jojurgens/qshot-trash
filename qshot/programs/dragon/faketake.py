#!/usr/bin/python
# -*- coding: utf-8-*-

# ------------------------------------------------------------------------------
# set sys.path
import imp, os, sys
x = os.path.dirname(__file__)
while os.path.basename(x) != 'qshot':
	x = os.path.dirname(x)
startup = imp.load_module('startup', *imp.find_module('startup', [x]))
startup.startup()
del(imp, startup)
# ------------------------------------------------------------------------------


from PyQt4 import QtGui, QtCore, Qt
from PyQt4.phonon import Phonon
from qshot import Path
RESOURCES = os.path.dirname(__file__) + '/resources/'

import qconfig.environment as qenv
IMGCK = qenv.getenv('imagemagick') + '/convert.exe'
COMMAND = IMGCK + (' -background lightblue -fill blue -font Arial'
                   ' -size 1056x704  -pointsize 160 -gravity center'
                   r' label:{0}  {1}/{2}')


class Click(QtCore.QObject):

	def __init__(self, soundFile, parent=None):
		super(Click, self).__init__(parent)

		self.soundFile = soundFile

		self.mediaObject = Phonon.MediaObject(self)
		self._audioOutput = Phonon.AudioOutput(Phonon.MusicCategory, self)
		self._path = Phonon.createPath(self.mediaObject, self._audioOutput)
		self.mediaSource = Phonon.MediaSource(RESOURCES + 'camera-shutter-click-03.mp3')
		self.mediaObject.setCurrentSource(self.mediaSource)

	def play(self):
		self.mediaObject.stop()
		self.mediaObject.seek(0)
		self.mediaObject.play()

#def fake_frame(takedir)

class FakeTake(QtGui.QWidget):
	def __init__(self, parent=None):
		super(FakeTake, self).__init__(parent)
		self.click = Click(self)
		self.gui = Ui_FakeTake()
		self.gui.setupUi(self)

		icon = QtGui.QIcon()
		icon.addPixmap(QtGui.QPixmap(RESOURCES + "h16reflex_1.jpg"))
		self.gui.pushButton.setIcon(icon)
		self.gui.label.setText(u"Qvisten FakeTake ™")

		self.gui.pushButton.clicked.connect(self.shoot)
		self.gui.pushButton_2.clicked.connect(self.openDir)

	def openDir(self):
		Path(self.gui.lineEdit.text()).startfile()

	def shoot(self):
		self.setCursor(QtCore.Qt.BusyCursor)
		self.click.play()
		takedir = Path(self.gui.lineEdit.text())
		files = takedir.files('*.cr2')
		filename = takedir.name + '_%04d.jpg' % (len(files)+1)

		imagemagick = COMMAND.format(len(files)+1, takedir, filename)
		import subprocess
		process = subprocess.Popen(imagemagick)
		print process.communicate()

		jpg = Path(takedir, filename)
		cr2 = jpg.copy(jpg.replace('jpg','cr2'))



		feed = takedir.name.replace('_X1','_feed')
		feed = 'feed_' + '_'.join(filename.split('_')[1:])
		feed = Path(jpg.up(2), 'feed', feed)# takedir.name.replace('_X1','_feed')
		jpg.copy_to(feed, overwrite=True)
		jpg.copy_to(feed+'/hq', overwrite=True)

		xml = takedir.parent / 'take.xml'
		text = xml.read()

		if '<scen:edl/>' in text:
			first, second = text.split('<scen:edl/>')
			text = """%s
  <scen:edl>
    <scen:vframe vframe="1" file="1"/>
  </scen:edl>%s""" % (first, second)
		else:
			first = text.split('<scen:edl>')[0]
			second = text.split('</scen:edl>')[1]
			frames = []
			for i, f in enumerate(files):
				frames.append('    <scen:vframe vframe="{0}" file="{0}"/>'.format(i+1))
			text = """%s<scen:edl>\n%s\n  </scen:edl>\n%s""" % (first, '\n'.join(frames), second)

		xml.write(text)
		self.setCursor(QtCore.Qt.ArrowCursor)




if __name__=='__main__':
	from qshot.ui.faketake_ui import Ui_FakeTake

	app = QtGui.QApplication([])
	take = FakeTake()
	take.show()
	sys.exit(app.exec_())