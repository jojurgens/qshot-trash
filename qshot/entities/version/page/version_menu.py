import os, sys
from qshot.qt import QtCore as Qc
from qshot.qt import QtGui as Qu
from qshot.qt import Qt
from qshot import Path
QtCore, QtGui = Qc, Qu

import qshot.icons2 as qicons2
from qshot.qt.qthelpers import makeAction
import qshot.loggers
import qshot.gui.menus
import qshot.help as help


# task menu, version menu, are almost the same
class ViewContextMenu(qshot.gui.menus.ViewContextMenu):

	__logname = 'qgui.menus.ViewContextMenu'
	__debug = qshot.loggers.register_logger(__logname).debug
	__signal = qshot.loggers.register_logger(__logname+'.signals').warn

	def add_items(self):
		self.__debug('')
		if not self.parent_is_subtab():
			self.makeAction("Jump to ShotList",
				            lambda *x: self.jump_to_shotlist(),
				            icon = qicons2.arrow.thin_left_12,
			                actionName = 'version_jump_to_shotlist')

			self.makeAction("Load All Shot versions",
				            lambda *x: self.load_siblings(),
				            icon = qicons2.arrow.thin_down_8,
			                actionName = 'version_load_all_shotversions')
		self.addSeparator()
		self.makeAction("Open Version Folder",
	                    lambda x: self.signal_command.emit('open_dir_signalBanana',{}),
	                    icon = qicons2.actions.nounproject_folder_open)

		if self.selected[0].sourcedata['projectname']=='kutoppen':
			self.makeAction("Open Ass Folder",
				            lambda x: self.__openAssFolderHack(),
				            icon = qicons2.actions.nounproject_folder_open)
		self.addSeparator()

		self.makeAction('Compare Selected',
				        lambda *x: rv_compare(self, 'wipe_selected'),
				        icon = qicons2.apps.rv,
		                enabled = len(self.selected)==2,
		                actionName = 'version_wipe_selected')
		self.addSeparator()

		self.makeAction("Move Frames",
	                    lambda *x: self.purgeMove('move'),
	                    icon = qicons2.actions.move_files,
				        actionName = 'version_move_files')
		self.makeAction("Purge Frames",
	                    lambda *x: self.purgeMove('purge'),
	                    icon = qicons2.actions.kill,
		                actionName = 'version_purge_files')
		self.makeAction("Purge Ass",
	                    lambda *x: self.purgeMove('purge_ass'),
	                    icon = qicons2.actions.kill,
		                actionName = 'version_purge_ass')
		self.addSeparator()

		self.makeAction("Duplicate Version",
	                    lambda *x: self.duplicateVersion(),
	                    icon = qicons2.shotgun.Version,
				        actionName = 'version_duplicate')

		self.makeAction("Submit Knerten Denoise",
	                    lambda *x: self.submitDenoise())
##		self.makeAction('Rvio: Exr to jpg',
##		                lambda *x: self.rvio_command('exr_to_jpg'),
##		                icon = qicons2.apps.rv)
##		self.makeAction('Rvio: Jpg to mov',
##		                lambda *x: self.rvio_command('exr_to_jpg'),
##		                icon = qicons2.apps.rv)

	def jump_to_shotlist(self, *x):
		sequence_ids = [q.sourcedata['sequence_id'] for q in self.selected]
		shot_ids     = [q.sourcedata['shot_id']     for q in self.selected]
		shotnames    = [q.sourcedata['shotname']    for q in self.selected]
		self.signal_command.emit('jump_to2', {'what': 'Shot',
		                                     'shot_ids': shot_ids,
		                                     'shotnames': shotnames,
		                                     'sequences': sequence_ids})

	def __openAssFolderHack(self):
		missing = []
		for v in self.selected:
			v = v.sourcedata
			asspath = Path(r'\\qtemp\rendertemp\kutoppen\output\{step}\{seq}\shots'
			               '\{shot}\{vname}').format(seq=v['seqname'],
			                                         step=v['step'],
			                                         shot=v['shotname'],
			                                         vname=v['name'])
			if asspath.exists():
				asspath.startfile()
			elif asspath.parent.exists():
				asspath.parent.startfile()
			else:
				missing.append(asspath)
		if missing:
			QtGui.QMessageBox.information(self, 'AssPath',
			                              'Could not find\n' + '\n'.join(missing),
			                              QtGui.QMessageBox.Ok)


	def purgeMove(self, action):
		ids = [q.sourcedata['id'] for q in self.selected]
		purgepy = qshot.PYTHON + ' ' + qshot.ROOT + '/entities/version/purge_frames.py'
		command = '%s %s %s' % (purgepy, action,  ' '.join(map(str, ids)))
		print command

		reply = QtGui.QMessageBox.critical(self, 'Death Murder Kill',
		                            ('Are you absolutely sure about this?\n'
		                             'The files will be REMOVED from the main server!'),
		                            QtGui.QMessageBox.Yes | QtGui.QMessageBox.No,
		                            QtGui.QMessageBox.No)

		if reply==QtGui.QMessageBox.Yes:
			bat = Path('R:/purgatory/history/%s_versions.bat').append_date(now=True)
			bat.write(command)
			bat.startfile()
			print bat

		if os.getenv('USERNAME',os.getenv('USER')) in ('jo','joju'):
			clipboard = QtGui.QApplication.clipboard()
			clipboard.setText(command)

	def duplicateVersion(self):
		self.dupeDialog = DuplicateVersionDialog(self)
		self.dupeDialog.show()

	def submitDenoise(self, five_k=False, force=False):
		import qshot.apps.sm_raw_to_exr.denoise as denoise
		reload(denoise)
		versions = [slected.sourcedata for slected in self.selected]
		for vrs in versions:
			denoise.submit_knerten_denoise(vrs)

##	def move(self, *x):
##		reply = QtGui.QMessageBox.critical(self, 'Death Murder Kill',
##		                                   ('Are you absolutely sure about this?\n'
##		                                    'The files will be REMOVED from the server!'),
##		                                   QtGui.QMessageBox.Yes | QtGui.QMessageBox.No,
##		                                   QtGui.QMessageBox.No)
##		if reply==QtGui.QMessageBox.Yes:
##			ids = [q.sourcedata['id'] for q in self.selected]
##			purgepy = qshot.ROOT + '/entities/version/purge_frames.py'
##			command = purgepy + ' move '.join(map(str, ids))
##
##			bat = Path('R:/purgatory/history/purge_versions.bat')
##			bat.write(command)
##			bat.startfile()
##
##			if os.getenv('USERNAME',os.getenv('USER')) in ('jo','joju'):
##				clipboard = QtGui.QApplication.clipboard()
##				clipboard.setText(command)
##
##
##			#import os
##			#os.system(purgepy + ' ' + ' '.join(map(str, ids)))
####			versions = [s.sourcedata for s in self.selected]
####			commands = []
####			bat = Path('R:/purgatory/history/purge_versions.bat')
####			bat = bat.append_date(now=True)
####
####			for v in versions:
####				source = (v['path_root']+'/'+v['path_base']).replace('\\','/')
####				dest = source.replace('N:/', 'R:/purgatory/N/').replace('n:/', 'R:/purgatory/N/')
####				sourcedir = Path(source).parent
####				destdir = Path(dest).parent
####				print source
####				print dest
####
######				log = Path('R:/purgatory/history/{code}--{id}--.txt'.format(**v))
######				log = log.append_date().replace('--_','--').write('')
######				log
####				commands.append('robocopy /MOVE "{sourcedir}" "{destdir}" /E'\
####				                .format(**locals()))
######				                '/E /LOG:"{log}"').format(**locals()))
####			print '\n'.join(commands)
####			bat.write('\n'.join(commands))
####			import os
####			os.system.startfile()

	def load_siblings(self, *x):
		shot_ids =  [s.sourcedata['shot_id'] for s in self.selected]
		sidebar = self.parent_page().daddy.sidebar
		sidebar.custom_search_checkbox.setVisible(True)
		sidebar.custom_search.setVisible(False)
		sidebar.custom_search.setText('shot_id:%s' % ','.join(map(str,shot_ids)))
		sidebar.custom_search_checkbox.setChecked(True)
		sidebar.accordion_widget.setEnabled(False)
		sidebar._emit_filters_changed()

	def parent_page(self):
		# hacky
		return self.parent().CONTROLLER.parent()

	def parent_is_subtab(self):
		page = self.parent_page()
		return page.config_page['is_subtab']


class DuplicateVersionDialog(QtGui.QDialog):
	def __init__(self, parent):
		super(DuplicateVersionDialog, self).__init__(parent)
		lay = QtGui.QVBoxLayout(self)
		self.setLayout(lay)

		self.label = QtGui.QLabel('Enter the database id for the shot you want '
	                              'to link this version to', self)
		self.idBox = QtGui.QSpinBox(self)
		self.idBox.setMaximum(999999)
		lay.addWidget(self.label)
		lay.addWidget(self.idBox)

		self.buttonBox = QtGui.QDialogButtonBox(self)
		#self.buttonBox.setOrientation(Qt.Vertical)
		self.buttonBox.setStandardButtons(QtGui.QDialogButtonBox.Ok |  QtGui.QDialogButtonBox.Cancel)
		self.buttonBox.accepted.connect(self.accept)
		self.buttonBox.rejected.connect(self.reject)
		lay.addWidget(self.buttonBox)

	def accept(self):
		shotID = self.idBox.value()
		if shotID in (None, -1, 0):
			QtGui.QMessageBox.critical(self, 'Buuuaaargggh',
		                               'Enter the database id, you bozo',
		                               QtGui.QMessageBox.Ok)
		else:
			import qshot.api.version as version
			try:
				if not self.parent().selectedEntities():
					QtGui.QMessageBox.critical(self, 'Seriously...', 'Select a version first',
							                   QtGui.QMessageBox.Ok)
					return
				version.duplicate_version(self.parent().selectedEntities()[0], shotID)
			except Exception as err:
				QtGui.QMessageBox.critical(self, err.__class__.__name__,
				                           unicode(err), QtGui.QMessageBox.Ok)
				raise type(err), err, sys.exc_info()[2]

			super(DuplicateVersionDialog, self).accept()



def rv_compare(widget, what):
	slected = widget.selectedEntities()
	from qshot.sql.model import Version
	versions = Version.find(Version.id.in_([x['id'] for x in slected]))
	import subprocess
	command = (r'"C:\qvisten_pipeline\programfiles\rv\bin\rv.exe"  '
               '"%s" "%s" -wipe') % (versions[0].pathXX(), versions[1].pathXX())
	print command
	subprocess.Popen(command)
