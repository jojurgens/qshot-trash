from __future__ import print_function
import six
import os
import qshot
from qshot import Path, USERNAME
from qshot.qt import QtGui, Qt, QtCore
import qshot.api.version as version
from qshot.qsix import unicode
from qshot.qsix import map2

def purge(widget, action, versions):
	ids = [v['id'] for v in versions]
	purgepy = qshot._PYTHON + ' ' + qshot.ROOT + '/entities/version/purge_frames.py'
	command = '%s %s %s' % (purgepy, action,  ' '.join(map2(str, ids)))
	print(command)

	reply = QtGui.QMessageBox.critical(widget, 'Death Murder Kill',
                                ('Are you absolutely sure about this?\n'
                                 'The files will be REMOVED from the main server!'),
                                QtGui.QMessageBox.Yes | QtGui.QMessageBox.No,
                                QtGui.QMessageBox.No)

	if reply==QtGui.QMessageBox.Yes:
		os.system('start '+command)

	if USERNAME == 'jo.jurgens':
		clipboard = QtGui.QApplication.clipboard()
		clipboard.setText(command)

def load_related_versions(page, versions): # spagheti hack
	shot_ids =  [x['shot_id'] for x in versions]
	page.setCustomSearch('shot_id:%s' % ','.join(map2(str,shot_ids)))

def open_assdir_hack(widget, versions):
	missing = []
	for v in versions:
		asspath = Path(r'\\qfile02\rendertemp\{prj}\output\{step}\{seq}\shots'
	                   '\{shot}\{vname}').format(seq=v['seqname'],
	                                             prj=v['projectname'],
	                                             step=v['step'],
	                                             shot=v['shotname'],
	                                             vname=v['name'])
		if any([x in str(v['tagstr']).lower() for x in ('ass purged', 'ass deleted')]):
			asspath = asspath.replace('rendertemp', r'rendertemp\purgatory')

		if asspath.exists():
			asspath.startfile()
		elif asspath.parent.exists():
			asspath.parent.startfile()
		else:
			missing.append(asspath)

	if missing:
		QtGui.QMessageBox.information(widget, 'AssPath',
	                                  'Could not find\n' + '\n'.join(missing),
	                                  QtGui.QMessageBox.Ok)

def submit_denoise(widget, versions, five_k=False, force=False):
	import qshot.sm.denoise as denoise
	for vrs in versions:
		denoise.submit_knerten_denoise(vrs)


def rv_compare(widget, what):
	import qshot.projectpaths.version_path as vp
	slected = widget.selectedEntities()
	from qshot.sql.model import Version
	versions = Version.find(Version.id.in_([x['id'] for x in slected]))

	path1 = vp.extract_path(versions[0], check_exists=True, movie=False)
	if not path1:
		path1 = vp.extract_path(versions[0], check_exists=True, movie=True)
	path2 = vp.extract_path(versions[1], check_exists=True, movie=False)
	if not path2:
		path2 = vp.extract_path(versions[1], check_exists=True, movie=True)

	import subprocess
	command = (r'"C:\qvisten_pipeline\programfiles\rv\bin\rv.exe"  '
               '"%s" "%s" -wipe') % (path1, path2)
	print(command)
	subprocess.Popen(command)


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
			try:
				if not self.parent().selectedEntities():
					QtGui.QMessageBox.critical(self, 'Seriously...', 'Select a version first',
							                   QtGui.QMessageBox.Ok)
					return
				version.duplicate_version(self.parent().selectedEntities()[0], shotID)
			except Exception as err:
				QtGui.QMessageBox.critical(self, err.__class__.__name__,
				                           unicode(err), QtGui.QMessageBox.Ok)
				six.reraise(*sys.exc_info())

			super(DuplicateVersionDialog, self).accept()