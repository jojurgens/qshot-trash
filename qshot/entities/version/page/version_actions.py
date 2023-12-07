from __future__ import print_function
from qshot.qsix import unicode, map2
import six

import qshot
from qshot import Path
from qshot.qt import QtGui, Qt, QtCore
import qshot.api.version as version
from qshot.qsix import unicode, reload, map2

LOG = qshot.loggers.getLogger(__name__)


def purge(menu, action, versions, deadline=False, callback=None):
	from qshot.qt import process_dialog
	parent = qshot.get_app(menu).window

	jobs = []
	for v in versions:
		release = 'dev' if v['step']=='animcache' else 'master'
		flags = [
			r'S:\pipeline\qscripts\qpurge\qpurge-%s\qpurge' % release,
			action,
		]
		if deadline:
			flags.append('-deadline')
		flags.append(str(v['id']))
		jobs.append(flags)

	reload(process_dialog)
	process_dialog.run(
		parent = parent,
		executable = r'C:\Python27\python.exe' if deadline else r'C:\Python37\python.exe',
		commands = jobs
	)

	menu.signal_command.emit(
		'save_multiple_jan2017', {
			'column': 'status',
			'entities': qshot._entity_hash(versions),
			'hello': 738356,
			'value': 'purging' if action=='purge' else 'restoring'
		}
	)


def load_related_versions(page, versions): # spagheti hack
	LOG.debug('')
	shot_ids =  [x['shot_id'] for x in versions]
	page.setCustomSearch('shot_id:%s' % ','.join(map2(str, shot_ids)))

def open_assdir_hack(widget, versions):
	LOG.debug('')
	missing = []
	for v in versions:
		from qshot.filesys import PROJECTPATHS_NEEDFIX
		asspath = Path(
			r'\\qfile02\rendertemp\{prj}\output\{step}\{seq}\shots'
			'\{shot}\{vname}'.format(
				seq=v['seqname'],
				prj=v['projectname'],
				step=v['step'],
				shot=v['shotname'],
				vname=v['name']
			))
		if any([x in str(v['tagstr']).lower() for x in ('ass purged', 'ass deleted')]):
			asspath = asspath.replace('rendertemp', r'rendertemp\purgatory')

		if asspath.exists():
			asspath.startfile()
		elif asspath.parent.exists():
			asspath.parent.startfile()
		else:
			missing.append(asspath)

	if missing:
		QtGui.QMessageBox.information(
			widget, 'AssPath', 'Could not find\n' + '\n'.join(missing)
		)


def rv_compare(menu, what):
	import qshot.filesys.version_path as vp
	slected = menu.selectedEntities()
	from qshot.sql.model import Version
	versions = Version.find(Version.id.in_([x['id'] for x in slected]))

	path1 = vp.extract_path(versions[0], check_exists=True, movie=False)
	if not path1:
		path1 = vp.extract_path(versions[0], check_exists=True, movie=True)
	path2 = vp.extract_path(versions[1], check_exists=True, movie=False)
	if not path2:
		path2 = vp.extract_path(versions[1], check_exists=True, movie=True)

	import subprocess
	command = (
		r'"C:\qvisten_pipeline\programfiles\rv\bin\rv.exe"  '
		'"%s" "%s" -wipe'
	) % (path1, path2)
	LOG.info(command)
	subprocess.Popen(command)


class DuplicateVersionDialog(QtGui.QDialog):
	def __init__(self, parent):
		super(DuplicateVersionDialog, self).__init__(parent)
		lay = QtGui.QVBoxLayout(self)
		self.setLayout(lay)

		self.label = QtGui.QLabel(
			'Enter the database id for the shot you want '
			'to link this version to', self
		)
		self.idBox = QtGui.QSpinBox(self)
		self.idBox.setMaximum(999999)
		lay.addWidget(self.label)
		lay.addWidget(self.idBox)

		self.buttonBox = QtGui.QDialogButtonBox(self)
		self.buttonBox.setStandardButtons(
			QtGui.QDialogButtonBox.Ok |  QtGui.QDialogButtonBox.Cancel
		)
		self.buttonBox.accepted.connect(self.accept)
		self.buttonBox.rejected.connect(self.reject)
		lay.addWidget(self.buttonBox)

	def accept(self):
		LOG.debug('Duplicate versions')
		shotID = self.idBox.value()
		if shotID in (None, -1, 0):
			QtGui.QMessageBox.critical(
				self, 'Buuuaaargggh', 'Enter the database id')
		else:
			try:
				if not self.parent().selectedEntities():
					QtGui.QMessageBox.critical(
						self, 'Seriously...', 'Select a version first')
					return
				version.duplicate_version(self.parent().selectedEntities()[0], shotID)
			except Exception as err:
				QtGui.QMessageBox.critical(
					self, err.__class__.__name__, unicode(err)
				)
				six.reraise(*sys.exc_info())

			super(DuplicateVersionDialog, self).accept()