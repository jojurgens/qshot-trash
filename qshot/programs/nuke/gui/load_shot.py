# -*- coding: utf-8-*-
# [22:15.53] ERROR: qRead_master.Read1: Error reading pixel data from image file "N:/pelle2/footage/q017.0/shots/q017.0_s001.0/output_render/2012-10-05_14.34/q017.0_s001.0-beauty.1013.exr". Unexpected tile x coordinate.

"""
import qshot.programs.nuke.qread as qread
import qshot.programs.nuke.gui.load_shot as load_shot
reload(load_shot)
load_shot.QreadGui()


import sys
sys.path.append(r'C:\Program Files (x86)\Wing IDE 4.1')
import wingdbstub
wingdbstub.Ensure()
wingdbstub.debugger.ConnectToClient()

import sys
sys.path.append(r'C:\Program Files (x86)\Wing IDE 4.1.14-1')
import wingdbstub
wingdbstub.Ensure()
wingdbstub.debugger.ConnectToClient()


import sys
sys.path.append(r'C:\Program Files (x86)\Wing IDE 5.0')
import wingdbstub
wingdbstub.Ensure()
wingdbstub.debugger.ConnectToClient()


# print '\n'.join([n.name() for n in nuke.allNodes() if n.Class()=='Read'])

"""

import qshot.loggers as qlog

def refresh(window=None):
	if window:
		window.hide()
	import qshot.programs.nuke.gui.load_shot as gui
	reload(gui)
	gui.QreadGui()
'''
TODO: traceback decorator
'''

import sys,os,time
IS_NUKE = 'nuke' in sys.executable.lower()
IS_NUKE2 = IS_NUKE
DEV = os.getenv('USER', os.getenv('USERNAME')) == 'jo'

def wing():
	if DEV:
		try:
			import wing
			wing.Ensure()
		except Exception as err:
			print err

sys.path.insert(0, r'C:\qvisten_pipeline\python\py27-x64\PyQt-maya2014')

# import PySide, with fallback to PyQt in standalone
if IS_NUKE:
	from PySide import QtCore, QtGui
	QtCore.pyqtSignal = QtCore.Signal
	QtCore.pyqtSlot = QtCore.Slot
	QtCore.QString = unicode
	QtCore.Slot = QtCore.pyqtSlot
	QtCore.pyqtProperty = QtCore.Property
	QtCore.PYSIDE = True
else:
	from qshot.qt import QtCore, QtGui
	QtCore.PYSIDE = False
try:
	import nuke
except:
	# standalone; import fake nuke module
	import qshot.programs.nuke.dummy_nuke as nuke

import qshot
from qshot.lib.qpath import Path
import qshot.icons2 as qicons
import qshot.projectpaths.projectpaths as prp
import qshot.programs.nuke.qread as qread
import qshot.programs.nuke.main as qnuke
import qshot.qt.qthelpers as qth
from qshot.qt.widgets.separator import Separator

import qshot.sql.model as m

if DEV:
	reload(qread)
	reload(qth)
	reload(prp)

PROJECTNAME = 666

class LoadShot(object):
	def __init__(self, projectname, seqname, shotname):
		self.projectname = projectname
		self.seqname = seqname
		self.shotname = shotname
		self.projectpaths = prp.ProjectPaths(projectname, seqname=seqname, shotname=shotname)

	def get_shot_compfile(self):
		return self.projectpaths.get_compfile(self.seqname, self.shotname)


class QreadGui(QtGui.QMainWindow):
	window_width = 199
	window_height = ((540, 510)[IS_NUKE], (590, 550)[IS_NUKE])['current' not in __file__]
	if 'nuke9' in sys.executable.lower():
		window_height = 590

	__debug    = qshot.loggers.register_logger('LoadShotGui').debug
	__info     = qshot.loggers.register_logger('LoadShotGui').info
	__warn     = qshot.loggers.register_logger('LoadShotGui').warn
	__critical = qshot.loggers.register_logger('LoadShotGui').critical

	def __init__(self, parent=None, show=True, onLoad=None):
		self.__debug('CLEAR_LOGVIEW!')
		self.DICT = self.__dict__
		if not parent and IS_NUKE:
			# attach to Nuke window
			parent = QtGui.QApplication.activeWindow()
		super(QreadGui, self).__init__(parent)

		self.setWindowTitle('QRead %s' % qshot.__detailed_version__)

		self.centralwidget = QtGui.QWidget(self)
		self.setupUi()
		self.setCentralWidget(self.centralwidget)

		self.set_sequences()
		self.init_slots()

		self.SHAT = None

		#self.projectpaths = prp.ProjectPaths(PROJECTNAME)

		if show:
			#self.setWindowFlags(QtCore.Qt.FramelessWindowHint)
			self.setWindowFlags(QtCore.Qt.Tool)
			self.show()
			self.raise_()

		if onLoad:
			onLoad(self)

		self.set_seq_shot_menus_value()

##		# install openFile callback
##		nuke._scriptload_events['QreadGui:%i'%id(self)] = self.set_seq_shot_menus_value

	def set_seq_shot_menus_value(self):
		print 'set_seq_shot_menus_value'
		if qnuke.get_shotname():
			try:
				qth.setValue(self.sequencesComboBox, qnuke.get_seqname())
				qth.setValue(self.shotsComboBox, qnuke.get_shotname())
			except:
				pass


##	def closeEvent(self, event):
##		try:
##			del(nuke._scriptload_events['QreadGui:%i'%id(self)])
##		except:
##			pass
##		super(QreadGui, self).closeEvent(event)


	def init_slots(self):
		self.__debug('')
		self.sequencesComboBox.currentIndexChanged.connect(
			lambda x: self.set_shots(str(self.sequencesComboBox.currentText())))

		self.shotsComboBox.currentIndexChanged.connect(self.FUCK_MY_BANANA)


	def setupUi(self):
		self.__debug('')
		try:
			self.resize(self.window_width, self.window_height)
			self.setMinimumSize(QtCore.QSize(self.window_width, self.window_height))
		except:
			pass
		self.verticalLayout = QtGui.QVBoxLayout(self.centralwidget)

		self.formLayout = QtGui.QFormLayout()
		self.formLayout.setFieldGrowthPolicy(QtGui.QFormLayout.AllNonFixedFieldsGrow)

		pos = 0
		self.projectLabel = QtGui.QLabel(self.centralwidget)
		self.projectLabel.setText('Project')
		self.formLayout.setWidget(pos, QtGui.QFormLayout.LabelRole, self.projectLabel)

		self.projectComboBox = QtGui.QComboBox(self.centralwidget)
		self.formLayout.setWidget(pos, QtGui.QFormLayout.FieldRole, self.projectComboBox)
		self.projectComboBox.addItem('kongsberg_ics')
		self.projectComboBox.addItem('knutsen')
		self.projectComboBox.addItem('odd')
		self.projectComboBox.setCurrentIndex(2)


		pos += 1
		self.sequencesLabel = QtGui.QLabel(self.centralwidget)
		self.sequencesLabel.setText('Sequences')

		self.formLayout.setWidget(pos, QtGui.QFormLayout.LabelRole, self.sequencesLabel)
		self.sequencesComboBox = QtGui.QComboBox(self.centralwidget)
		self.formLayout.setWidget(pos, QtGui.QFormLayout.FieldRole, self.sequencesComboBox)

		pos += 1
		self.shotsLabel = QtGui.QLabel(self.centralwidget)
		self.shotsLabel.setText('Shots')

		self.formLayout.setWidget(pos, QtGui.QFormLayout.LabelRole, self.shotsLabel)
		self.shotsComboBox = QtGui.QComboBox(self.centralwidget)

		self.formLayout.setWidget(pos, QtGui.QFormLayout.FieldRole, self.shotsComboBox)
		self.verticalLayout.addLayout(self.formLayout)


		#self.sequencesLabel.hide()
		#self.sequencesComboBox.hide()
		#self.shotsLabel.hide()
		#self.shotsComboBox.hide()

		self.setupButtons()

		self.statusbar = QtGui.QStatusBar(self)
		self.setStatusBar(self.statusbar)

		self.FUCK_MY_BANANA()

	def setupButtons(self):
		self.__debug('')
		icons = qicons.nuke
		font = QtGui.QFont()
		font.setFamily(("Segoe UI"))
		font.setPointSize(8)

		icons = os.path.dirname(__file__) + '/icons/'

		self.buttonConfig = [
			('load_footage',      'Load Footage',          self.cmd_load_footage,    qicons.nuke.read,       ''),
			('clear',             'Clear Footage',         self.cmd_clear,           qicons.nuke.read_clear, 'Reset qRead and qWrite nodes'),
			('','','','',''),
			('open_master_tpl',   'Open Master Template',  self.cmd_open_master_tpl, qicons.filetypes.nk,     'Open the project template'),
			('open_seq_tpl',      'Open Seq Template',     self.cmd_open_seq_tpl,    qicons.filetypes.nk,     'Open the sequence template if it exists'),
			('open_nukefile',     'Open Shot Nuke File',   self.cmd_open_shotfile,   qicons.filetypes.nk,     'Open the latest Nuke file in the shot/comp folder - if it exists'),
			('','','','',''),
		    ('open_shotdir',      'Open Shot Folder',        self.cmd_open_shotdir,   qicons.filetypes.folder,   ''),
		    ('open_seqtpldir',    'Open Seq Template Folder',self.cmd_open_seqtpldir, qicons.filetypes.folder,    ''),
			('','','','',''),
			('save_seq_template', 'Save as Seq Template',  self.cmd_save_seq_template,qicons.actions.save_black, 'Save as the current sequence\'s template'),
			('save_shot',         'Save as Shot Nuke File',self.cmd_save_shot,        qicons.actions.save_black, 'Save the currently open file to the shot/comp folder'),
			('','','','',''),
			('submit_shot',       'Submit Shot',   self.cmd_submit_shot2,     qicons.apps.qube, 'Submit slap comp of current shot to Qube'),
			('submit_all',        u'BatchSlap ™',  self.cmd_submit_all,      qicons.apps.qube,
		     'Submit slap of all shots to Qube. Uses latest shot comp file if any exists; otherwise, uses seq or project template.'),
		]

		if 'current' not in __file__:
			self.buttonConfig.extend((
			    ('','','','',''),
			    ('refresh', 'Reload', lambda: refresh(self),
			     qicons.actions.refresh, 'Reload window')))


		for objectName, label, callback, icon, tip in self.buttonConfig:
			if objectName == '':
				sep = Separator(self.centralwidget)
				self.verticalLayout.addWidget(sep)
				continue
			else:
				button = QtGui.QPushButton(self.centralwidget)

				button.setStyleSheet('''
					QPushButton{text-align: left;}
					QPushButton:hover{color:orange;}
				    QPushButton:focus:pressed {background-color: transparent}''')

				#background-color: qlineargradient(x1: 0, y1: 0, x2: 0, y2: 1,
				#                                   stop: 0 #2a2a2a, stop: 1 #ff0000););
				button.setFlat(True)

				try:
					button.setIcon(icon.getQIcon())
				except:
					pass

				button.setText('  '+label)
				button.setMinimumWidth(self.window_width-20)

				tip = tip or label
				button.setToolTip(tip)
				button.setStatusTip(tip)
				button.clicked[bool].connect(callback)

				setattr(self, 'button_'+objectName, button)

				self.verticalLayout.addWidget(button)

##		# insert checkBoxes
##		hlayout = QtGui.QHBoxLayout()
##		self.neatvideo = QtGui.QCheckBox('Neat Video')
##		self.sapphire = QtGui.QCheckBox('Sapphire')
##		hlayout.addWidget(self.neatvideo)
##		hlayout.addWidget(self.sapphire)
##		hlayout.addWidget(QtGui.QLabel(' '))
##		self.verticalLayout.insertLayout(16, hlayout)

	def FUCK_MY_BANANA(self):
		self.__debug('')
		seqname = qth.getValue(self.sequencesComboBox)
		shotname = qth.getValue(self.shotsComboBox)

		seq_set  = seqname != ''
		shot_set = shotname != ''

		self.nukefile = shotname \
		    and self.get_shot_compfile(seqname, shotname) or None


		if seqname:
			#compfile = self.get_shot_compfile()
			#compfile_exists = self.nukefile.exists()
			#self.button_save_shot.setEnabled(not compfile.exists())

			#self.button_open_master_tpl.setEnabled(IS_NUKE)
			seq_tpl_exists = self.get_seq_template().exists()
			self.button_open_seq_tpl.setEnabled(seq_tpl_exists)
			self.button_open_seqtpldir.setEnabled(seq_tpl_exists)

			if self.nukefile:
				self.button_open_shotdir.setEnabled(self.nukefile.parent.parent.exists())
			else:
				self.button_open_shotdir.setEnabled(False)

			#self.button_open_nukefile.setEnabled(compfile_exists)
			wing()
			self.button_load_footage.setEnabled(shot_set and IS_NUKE2 and self.assert_comp(False))
##        if 'template' in nuke.root().knob('name').value().lower():
##            self.button_clear.setEnabled(True)
##        else:
			self.button_save_seq_template.setEnabled(True)
			self.button_save_shot.setEnabled(True)
			self.button_submit_shot.setEnabled(shot_set)
			self.button_submit_all.setEnabled(True)
		else:
			for name in [k for k in vars(self) if k.startswith('button_')]:
				getattr(self, name).setDisabled(False)

		self.button_open_master_tpl.setEnabled(True)
		self.button_clear.setEnabled(IS_NUKE2 and self.assert_comp(False))

		for wdg in (self.shotsLabel, self.shotsComboBox, self.button_save_seq_template):
			wdg.setEnabled(seq_set)

		if self.nukefile and self.nukefile._exists:
			self.button_save_shot.setEnabled(False)
			self.button_open_nukefile.setEnabled(True)
			name = 'v' + self.nukefile.stem.split('_v')[-1]
			self.button_open_nukefile.setText('  Open Nuke File (%s)' % name)
		else:
			self.button_save_shot.setEnabled(shot_set)
			self.button_open_nukefile.setEnabled(False)
			self.button_open_nukefile.setText('  Open Nuke File')

		if hasattr(self, 'button_refresh'):
			self.button_refresh.setEnabled(True)

	def ask(self, message, yes=QtGui.QMessageBox.Yes, no=QtGui.QMessageBox.No):
		self.__debug('')
		reply = QtGui.QMessageBox.question(self.centralwidget,
		                        'qRead', message, yes | no, no)
		return reply==yes


	def __setters(): pass

	def set_sequences(self):
		self.__debug('')
		self._sequences = m.Sequence.find(
		    m.Sequence.projectname==self.projectname())
		self.sequencesComboBox.addItem('')
		for seq in self._sequences:
			"""
			if seq.title:
				self.sequencesComboBox.addItem('%s - %s' % (seq.code, seq.title))
				self.sequencesComboBox.view().setMinimumWidth(250)
				self.sequencesComboBox.view().setMinimumHeight(600)
			else:
			"""
			self.sequencesComboBox.addItem(seq.code)


	def set_shots(self, seqname):
		self.__debug('')
		#if not seqname:
		#	self.FUCK_MY_BANANA(False)
		#	return
		seqname = seqname.split(' - ')[0]
		if seqname!=seqname:
			1
		self.setCursor(QtCore.Qt.BusyCursor)
		self.shotsComboBox.blockSignals(True)
		self.projectpaths = prp.ProjectPaths(self.projectname(), seqname)

		#self.FUCK_MY_BANANA(True)
		self._shotlist = m.Shot.find(m.Shot.projectname==self.projectname(),
		                             m.Shot.seqname==seqname)
		##self._shotlist = qshot.shotlist.ShotList(
		#	projectname=PROJECTNAME, seqname=seqname, datasource='maya')
		self.shotsComboBox.clear()
		#self.shotsComboBox.addItem('')
		for shot in self._shotlist:
			self.shotsComboBox.addItem(shot.code)
		self.shotsComboBox.view().setMinimumHeight(len(self._shotlist)*14)

		self.FUCK_MY_BANANA()
		self.shotsComboBox.blockSignals(False)
		self.setCursor(QtCore.Qt.ArrowCursor)


	def on_shot_selected(self, *x):
		self.__debug('')
		# set enabled states based on whether nuke comp exists
		seqname = qth.getValue(self.sequencesComboBox)
		shotname = qth.getValue(self.shotsComboBox)
		if not shotname:
			# probably just cleared it
			#self.button_open_master_tpl.setEnabled(False)
			return


		self.nukefile = self.get_shot_compfile()

		#prinxt self.nukefile, self.nukefile._exists
		if self.nukefile._exists:
			#self.button_save_shot.setEnabled(False)
			#self.button_open_nukefile.setEnabled(True)
			self.button_open_nukefile.setText('Open Nuke File (%s)' \
						                      % self.nukefile.versionname)
		else:
			#self.button_save_shot.setEnabled(True)
			#self.button_open_nukefile.setEnabled(False)
			self.button_open_nukefile.setText('Open Nuke File')

		self.FUCK_MY_BANANA()

		#self.button_open_shotdir.setEnabled(self.nukefile.parent.parent.exists())
		#self.button_load_footage.setEnabled(IS_NUKE)

	def __getters():pass

	def projectname(self):
		return self.projectComboBox.currentText()


	def get_master_template(self):
		self.__debug('')
		prpaths = prp.ProjectPaths(self.projectname())
		return prpaths.get_comp_template(what='comp_template_project')


	def get_seq_template(self):
		self.__debug('')
		return self.projectpaths.get_comp_template(what='comp_template_seq')


	def get_shot_compfile(self, seqname, shotname):
		self.__debug('')
		#seqname = seqname or qth.getValue(self.sequencesComboBox)
		#shotname = shotname or qth.getValue(self.shotsComboBox)
		return self.projectpaths.get_compfile(seqname, shotname)


	def assert_comp(self, nag=True):
		self.__debug('')
		# ensure that template or comp file is loaded
		readers = [n for n in nuke.allNodes() if 'qread' in n.name().lower()]
		if not readers:
			if nag:
				nuke.message('Please open a Nuke template or shot comp first')
			return False
		return True

	def __commands():pass

	def cmd_open_master_tpl(self):
		self.__debug('')
		tpl = self.get_master_template()
		self.cmd_open_nukefile(tpl, backup=True, remove_nuke_backup=True)
		self.FUCK_MY_BANANA()


	def cmd_open_seq_tpl(self):
		self.__debug('')
		tpl = self.get_seq_template()
		self.cmd_open_nukefile(tpl, backup=True, remove_nuke_backup=True)
		self.FUCK_MY_BANANA()


	def cmd_open_shotdir(self, seqname='', shotname=''):
		self.__debug('')
		seqname = qth.getValue(self.sequencesComboBox)
		shotname = qth.getValue(self.shotsComboBox)
		if seqname!=seqname:
			1
		os.startfile(self.projectpaths.get('shotdir', seqname, shotname))


	def cmd_open_seqtpldir(self):
		self.__debug('')
		tpl = self.get_seq_template()
		os.startfile(tpl.parent)


	def _make_backup(self, pth, move):
		# todo: extract to function
		self.__debug('')

		if pth.exists():
			backup_target_name = pth.append_date().name
			backup_target = Path(pth.parent, '.backup', backup_target_name)
			if not backup_target.exists():
				if move:
					pth.rename(backup_target)
					print 'Moved %s %s' % (pth.name, backup_target)
				else:
					pth.copy(backup_target)
					print 'Copied %s %s' % (pth.name, backup_target)
			elif pth.endswith('~') or pth.endswith('.autosave'):
				# force move nuke backup just in case
				backup_target_name = pth.append_date(now=True).name
				backup_target = Path(pth.parent, '.backup', backup_target_name)
				try:
					pth.rename(backup_target)
					print 'Force moved %s %s' % (pth.name, backup_target)
				except Exception as err:
					print err
					pass


	def cmd_open_shotfile(self):
		self.__debug('')
		seqname = qth.getValue(self.sequencesComboBox)
		shotname = qth.getValue(self.shotsComboBox)
		nukefile = self.get_shot_compfile(seqname, shotname)
		self.cmd_open_nukefile(nukefile)


	def cmd_open_nukefile(self, pth='', backup=False, remove_nuke_backup=False):
		# todo: extract to function
		self.__debug('')
		pth = Path(pth)# or Path(self.nukefile)

		if remove_nuke_backup:
			self._make_backup(pth+'~', True)
			self._make_backup(pth+'.autosave', True)

		if backup:
			self._make_backup(pth, False)

		if IS_NUKE:
			nuke.scriptClear()
			try:
				nuke.scriptOpen(pth)
			except RuntimeError as err:
				if 'this is nuke' in err.message:
					QtGui.QMessageBox.warning(self.centralwidget, 'Warning',
					                          err.message,
					                          QtGui.QMessageBox.Ok)
				else:
					raise(err)

			self.FUCK_MY_BANANA()
		else:
			import subprocess
			cmd = r'"C:\Program Files\Nuke6.3v8\Nuke6.3.exe" "%s"' % pth
			print cmd
			subprocess.Popen(cmd)


	def cmd_save_as(self, what):
		self.__debug('')
		if not self.assert_comp(False):
			QtGui.QMessageBox.critical(self.centralwidget, 'Error',
			                           'This does not appear to be a project template file',
			                           QtGui.QMessageBox.Ok)
			return

		current_file = nuke.root()['name'].value()

		if what=='shot':
			pth = self.nukefile.replace('VERSION', 'v001')
		else:
			pth = self.projectpaths.get_comp_template(what='seq')

		if IS_NUKE:
			pth.parent.mkdir()

		nuke.scriptSaveAs(pth)

		maybe_baby = self.ask(
		       'Saved file as <b>%s</b>. Do you want to reopen the original file (<b>%s</b>)?'\
		       % (str(pth.name), str(Path(current_file).name)))

		if maybe_baby:
			nuke.scriptClear()
			nuke.scriptOpen(current_file)

		self.FUCK_MY_BANANA()


	def cmd_save_seq_template(self):
		self.__debug('')
		if not self.assert_comp():
			return
		tpl = self.projectpaths.get_comp_template(what='seq')
		if IS_NUKE:
			self.cmd_clear()
			#tpl.parent.mkdir()
			#nuke.scriptSaveAs(tpl)
			self.cmd_save_as('seq')
		print 'Saved ' + tpl
		self.FUCK_MY_BANANA()


	def cmd_save_shot(self):
		self.__debug('')
		self.cmd_save_as('shot')


	def cmd_save_seq_template(self):
		self.__debug('')
		self.cmd_save_as('seq')


	def cmd_load_footage(self):
		self.__debug('')
		projectname = qth.getValue(self.projectComboBox)
		seqname     = qth.getValue(self.sequencesComboBox)
		shotname    = qth.getValue(self.shotsComboBox)

		if not self.assert_comp():
			return
		if not seqname or not shotname:
			nuke.message('Select a sequence and shot first, silly man')
			return
		self.load_footage(projectname, seqname, shotname)


	def load_footage(self, projectname, seqname, shotname, batch=False):
		self.__debug('')
		reload(qread)
		self.READ = qread.Qread(projectname, seqname, shotname)
		self.READ.reset()
		if 'qshot-dev' in __file__:
			self.READ.apply(quiet=True)
			if self.READ.errors:
				print 'FAIL', seqname, shotname
				self._submit_errors.append(','.join(self.READ.errors))
		else:
			try:
				apply = self.READ.apply(quiet=True)
				if apply == -18:
					message = ("Could not find any rendered footage for %s.")%shotname
					if batch:
						self._submit_errors.append(message)
						return False
					else:
						message += "\nPlease make sure Qshot's list of Versions is up to date."
						print message
						QtGui.QMessageBox.warning(self, "Nope, sorry", message,
						                          QtGui.QMessageBox.Ok)
			except Exception as err:
				print '-'*80
				print 'ERROR MESSAGE:'
				from qlib.error_handling import stacktrace
				stack = stacktrace(err)
				print '\n'.join(stack)
				print '-'*80

				message = ('That didn\'t work.\n%s: %s\n\n'
						   'Please mail the complete contents \nof the Script Editor to jo@qvisten.no'
						   % (err.__class__.__name__, err))

				QtGui.QMessageBox.warning(self, "Happy days are here again",
								          message, QtGui.QMessageBox.Ok)

		#print self.READ.readnodes['beauty']['file'].value()

		if self.READ.warnings:
			nuke.message('Errors occurred during load:\n\n' + '\n'.join(self.READ.warnings))

		# 2.0 return not self.READ.version.missing
		return True

	def _before_submit(self, progressbar=False, count=0, batch=False, seqname='', shotname=''):
		self.__debug('')
		self._submit_messages = []
		self._submit_errors = []

		current_file = Path(nuke.root().knob('name').value())

		if not current_file:
			nuke.message('No file loaded. Please load a template first')
			return False, False

		if not self.assert_comp(False):
			if not nuke.ask((current_file.name + ':\n\n'
			                 'Not sure if this is a correct qRead comp file.\n'
			                 'It may not have any qRead nodes; just standard Nuke Read nodes.\n'
			                 'Do you want to submit anyway?')):
				return False, False

		if '/.temp/' in current_file:
			if not self.ask(('This appears to be a temp file that has been auto saved '
			                 'during a previous submit. Do you really want to submit this?'),
		                    no = QtGui.QMessageBox.Cancel):
				return False, False

		if 'template' in current_file.lower() \
		   and not batch \
	       and self.get_shot_compfile(seqname, shotname).exists():
			if not self.ask(('A Nuke file already exists for this shot (%s).\n'
		                     'Are you sure you want to submit a slap comp using the template?')\
			                % self.get_shot_compfile(seqname, shotname).name,
		                    no = QtGui.QMessageBox.Cancel):
				return False, False

		if 'template' not in current_file and batch:
			nuke.message(('The currently open file does not appear to be a template file.\n'
			              'Please load the sequence or project template before BatchSlapping.'))
				#   'Are you sure you want to use this file for slap comping?')):
			return False, False
		else:
			if current_file==self.get_master_template() \
			   and self.get_seq_template().exists():
				if not self.ask(('A sequence template exists for this sequence. '
				                'Are you sure you want to submit slap using the project template?'),
				                no = QtGui.QMessageBox.Cancel):
					return False, False

		if self.ask('Do you want to save the current file first?'):
			if 'template' in current_file.lower():
				if self.ask(('No, seriously. Do you REALLY want to save this file?\n'
				            ' It\'s a template, not just a shot comp file')):
					nuke.scriptSave()
			else:
				nuke.scriptSave()

		prog = None
		if progressbar:
			prog = ProgressBarWin(self)
			prog.setMinimum(0)
			prog.setMaximum(count)

		self.button_submit_all.setEnabled(False)
		self.button_submit_shot.setEnabled(False)
		self.centralwidget.setCursor(QtCore.Qt.BusyCursor)

		return current_file, prog

	def _after_submit(self, message, orig_file, prog=None):
		self.__debug('')
		if Path(nuke.root().knob('name').value()) != orig_file:
			# re-open the initial nuke file (current file is some tempfile)
			nuke.scriptClear()
			if orig_file:
				nuke.scriptOpen(orig_file)

		self.button_submit_all.setEnabled(True)
		self.button_submit_shot.setEnabled(True)
		self.centralwidget.setCursor(QtCore.Qt.ArrowCursor)

		if prog:
			prog.hide()

		if message:
			nuke.message(message)
			print '-'*80
			print message
			print '-'*80


	def cmd_submit_all(self):
		self.__debug('CLEAR_LOGVIEW!')
		seqname = qth.getValue(self.sequencesComboBox)
		shotnames = [s.code for s in self._shotlist]

		current_file, prog = self._before_submit(True, len(shotnames), batch=True)

		if (current_file, prog) == (False, False):
			return

		shots_nukefiles = []
		errors = []

		for shotname in shotnames:
			SHAT = LoadShot(seqname, shotname)
			# use latest shot file if it exists; otherwise use current file
			shotfile = SHAT.get_shot_compfile()
			if shotfile.exists(): # use shot specific file
				shots_nukefiles.append((shotname, shotfile))
			else: # no shotfile, use current file
				shots_nukefiles.append((shotname, current_file))

		jobs = []
		for i, (shotname, nukefile) in enumerate(shots_nukefiles):
			print (shotname, nukefile)
			if prog.cancelled:
				#self._after_submit('', current_file, prog)
				break
			prog.setText(shotname)
			prog.setValue(i+1)

			nuke.scriptClear()
			self.__warn('nuke.scriptOpen(%s)' % nukefile)
			nuke.scriptOpen(nukefile)

			job = self.cmd_submit_shot(seqname, shotname, nukefile, batch=True)
			try:
				jobs.append(job['id'])
			except:
				'Minor error:',job
##			if job and len(job)==1:
##				jobs.append(job['id'])
##			elif job and len(job)>1:
##				jobs.append(job[0]['id'])
##			else:
##				prinxt 'no job'

##			except Exception as err:
##				message = '%s: %s - %s' % (shotname, err.__class__.__name__, err)
##				prinxt message
##				errors.append(message)

			QtGui.QApplication.processEvents()

		message = ''
		if self._submit_errors:
			message += 'Failed to submit %i shots:\n%s\n\n' \
			    % (len(self._submit_errors), '\n'.join(self._submit_errors))

		if self._submit_messages:
			message += ('Submitted %i shots:\n%s' \
			            % (len(self._submit_messages), '\n'.join(self._submit_messages)))

		self._after_submit(message, current_file, prog)


	def cmd_submit_shot2(self):
		seqname = qth.getValue(self.sequencesComboBox)
		shotname = qth.getValue(self.shotsComboBox)
		self.cmd_submit_shot(seqname, shotname)


	def cmd_submit_shot(self, seqname='', shotname='', nukefile='', batch=False):
		message = ("cmd_submit_shot(self, seqname='%(seqname)s', shotname='%(shotname)s',"
		           "nukefile='%(nukefile)s', batch=%(batch)s)")
		self.__warn(message); print message

		shotname = shotname or qth.getValue(self.shotsComboBox) # todo; Should we get from current file?
		seqname  = seqname  or qth.getValue(self.sequencesComboBox)

		if not batch:
			nukefile, x = self._before_submit(False, seqname=seqname, shotname=shotname)
			if (nukefile, x) == (False, False):
				self.button_submit_shot.setEnabled((shotname!=''))
				self.button_submit_all.setEnabled(True)
				return

		username = qshot.LoggedInUser.name
		rendertype = 'template' in nukefile.lower() and 'slap' or 'comp'
		jobname = 'p2: %s %s (nuke, %s)' % (shotname, rendertype, username)

		if 'template' in nukefile.lower():
			# load shot footage into template
			footage = self.load_footage(seqname, shotname, batch)
			if not footage:
				self._submit_errors.append('No footage found for '+shotname)
				if not batch:
					self._after_submit(self._submit_errors[0], orig_file=nukefile)
				return

##			self.__critical('v: %i-%i' % (self.READ._version.source_in,
##			                              self.READ._version.source_out))

		start, end = (nuke.root().knob('first_frame').value(),
				      nuke.root().knob('last_frame').value())

		#self.__critical('currentfile: %s - (%i/%i)' + nuke.root().knob('name').value(), start, end)

		tempfile = Path(nukefile.parent, '.temp', shotname+'.nk').append_date(now=True)
		tempfile.parent.mkdir()
		nuke.scriptSaveAs(tempfile)

		self.__critical('jobname: '+jobname)
		self.__critical('tempfile: '+tempfile)
		self.__critical('nukefile: '+nukefile)

		submit_args = dict(nukefile = tempfile,
		                   name = jobname,
		                   start=start,
		                   end=end,
		                   submitted_from = 'QreadGui',
		                   gui = False,
		                   UNITTEST = (not IS_NUKE))

		import qshot.programs.nuke.submit_qube as submit_qube
		#reload(submit_qube)

		try:
			jobs = submit_qube.submit_from_nuke(**submit_args)
		except Exception as err:
			print 'ERROR', err
			jobs = None

		if not IS_NUKE:
			time.sleep(0.5)
			import pprint
			pprint.pprint(jobs)

		if not jobs:
			if not batch:
				nuke.message('Failed to submit %s' % nukefile)
				return
			self._submit_errors.append('Qube submit failed for some reason on '+jobname)
			print 'Nothing submitted'
			self._after_submit('', orig_file=nukefile)
			return

		self._submit_messages.append('%s: %s (%i-%i) - qube %i' \
		                % (shotname, nukefile.name, start, end, jobs[0]['id']))

		if not batch:
			message = 'Submitted 1 job\n\n'+self._submit_messages[0]
			self._after_submit(message, orig_file=nukefile)

		return jobs[0]


	def cmd_clear(self):
		self.__debug('')
		if not self.assert_comp():
			return
		reload(qread)
		qread.Qread().reset()


class ProgressBarWin(QtGui.QDialog):
	def __init__(self, parent=None, app=None, width=200, exit_on_close=None, title='Processing'):
		super(ProgressBarWin, self).__init__(parent)

		self.setWindowTitle(title)
		#self.setWindowIcon(qicons.icon(qicons.actions.sync))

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



def node(name):
	nodes = [n for n in nuke.allNodes() if n.name()==name]
	if nodes:
		return nodes[0]

def testOnLoad(self):
	return
	if 'nuke' in sys.executable.lower():
		return
	qth.setValue(self.sequencesComboBox, 'q017.0')
	assert qth.getValue(self.shotsComboBox) == u'q017.0_s001.0'
	assert self.get_master_template() == 'N:/pelle2/footage/templates/pelle2_comp_template.nk'

	seq_template = self.get_seq_template()
	assert seq_template == 'N:/pelle2/footage/q017.0/shots/templates/q017.0_comp_template.nk'

	assert self.get_shot_compfile()   == 'N:/pelle2/footage/q017.0/shots/q017.0_s001.0/comp/q017.0_s001.0_comp_VERSION.nk'

	qth.setValue(self.sequencesComboBox, 'q017.0')
	self.get_shot_compfile()


def main():
	if IS_NUKE:
		try:
			app = QtGui.QApplication([])
		except:
			pass
		gui = LoadShotGui()
		gui.show()
	else:
		from qshot.qt.launch import launch
		launch(QreadGui, dark=True, onLoad=testOnLoad)

if __name__ == "__main__":
	main()
