# -*- coding: utf-8-*-
from __future__ import print_function

import os, sys
if __name__=='__main__':
	_here = os.path.dirname(__file__)
	if _here == '': _here = os.getcwd()
	import imp as _imp; _x = os.path.dirname(_here)
	while os.path.basename(_x) != 'qshot': _x = os.path.dirname(_x)
	_imp.load_module('startup', *_imp.find_module('startup', [_x])).startup()
	del _here, _x, _imp


from qsix import *
from qshot.qt import set_windows_app_id, QtCore, Qt, QtGui, QtWidgets as QtWdg
from qshot.qt import qthelpers as qth
from qshot.qt.widgets.pathWidget import PathWidget
from qshot import icons2 as qicons


from qshot.apps.export_movie import dialog_ui
from qshot.apps.export_movie import dialog_basic_ui
from qshot.apps.export_movie import export_movie

class Window(QtWdg.QMainWindow):
	def __init__(self, parent=None):
		super(Window, self).__init__(parent)
		self.ui = dialog_basic_ui.Ui_MainWindow()
		self.ui.setupUi(self)
		self.ui.w_source.fileMode = 'AnyFile'
		self.ui.w_audio.fileMode = 'AnyFile'
		#self.resize(666, 480)
		self.resize(666, 390)

		self.widgets = dict((name[2:], widget) \
                            for name, widget in self.ui.__dict__.items() \
                            if name.startswith('w_'))

		#self.ui.w_source.setText('C:/Users/jo/.PyCharmCE2019.3/nissedildo.rv')
		#self.ui.w_outputdir.setText('C:/Users/jo/.PyCharmCE2019.3')
		#self.ui.w_outputname.setText('nissedildo2-s-ssss')

		##self.ui.w_source.setText('N:/kardemommeby/feature/output/comp/q065.0/shots/q065.0_s001.0/v001/q065.0_s001.0_comp_v001.02001.exr')
		##self.ui.w_outputdir.setText('N:/kardemommeby/feature/output/comp/q065.0/shots/q065.0_s001.0')
		##self.ui.w_outputname.setText('gubbetryne55')
		##self.ui.w_audio.setText('N:/kardemommeby/feature/footage/q007.3/audio/q007.3_s001.0_v001.wav')

		self.setWindowIcon(qicons.launcher.QuickTime.QIcon)
		self.ui.stupidLabel.setText(u'You can have a good time or a QuickTime ™')

		self.ui.buttonBox.accepted.connect(self.accept)
		set_windows_app_id('ExportMov')


	def values(self):
		values = {}
		changedValues = {}
		for name, widget in viewitems(self.widgets):
			if isinstance(widget, PathWidget):
				values[name] = widget.text()
			elif hasattr(widget, 'getValue'):
				values[name] = widget.getValue()
			else:
				try:
					values[name] = qth.getValue(widget)
				except Exception as err:
					print('Error on widget w_%s: %s' % (name, repr(err)))

		#values['codec'] = 'dnxhd' if values['codec_dnxhd'] else 'h264'
        #
		#if values['originalSize']:
		#	del values['width'], values['height'], values['scale']
		#elif values['enablePixelSize']:
		#	del values['scale']
		#else:
		#	del values['width'], values['height']
        #
		#for k in ('codec_dnxhd', 'codec_h264', 'enablePixelSize', 'enableScale', 'originalSize'):
		#	del values[k]

		return values

	def accept(self):
		v = self.values() # not dict
		missing = []
		for required in ('source', 'outputdir', 'outputname'):
			if not v.get(required):
				missing.append(required)
		if missing:
			QtGui.QMessageBox.critical(self, 'No No No',
			                           'Missing %s' % ', '.join(missing))
			return
		import pprint
		pprint.pprint(v)
		command = ['python',
				   export_movie.__file__.replace('.pyc', '.py'),
				   '"{source}"',
				   '-fps {fps}' ,
				   ##'-codec {codec}',
				   ]

		if v['audio']:
			command.append('-audio "{audio}"')

		##if v.get('width') or v.get('height'):
		##	command.append('-outres %sx%s' % (v['width'] or 0, v['height'] or 0))
        ##
		##if v.get('scale'):
		##	command.append('-scale {scale}')

		outputname = v['outputname']
		if not outputname.lower().endswith('.mov'):
			outputname = outputname + '.mov'
		command.append('-o "%s"' % os.path.normpath(v['outputdir'] + '/' + outputname))
		commandstr = (' '.join(command)).format(**v)
		print(commandstr)
		os.system('start '+commandstr)


def run():
	app = QtWdg.QApplication(sys.argv)
	from qshot.qt.style import applyStyle, applyQDarkStyleSheet
	applyStyle()

	window = Window()

	window.show()
	sys.exit(app.exec_())