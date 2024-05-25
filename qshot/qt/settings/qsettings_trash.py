import _qshot_bootstrap

class ConfigMenu(QtGui.QMenu):
	signal_restore_defaults = QtCore.Signal()
	signal_save_settings    = QtCore.Signal()

	if qshot._DEV24.qsettings_save_backup_command:
		signal_backup_settings  = QtCore.Signal()
		signal_restore_settings = QtCore.Signal()

	if qshot._DEV24.qsettings_save_backup_command:
		self.addSeparator()
		qth.makeAction(
			self, 'Backup Settings',
			lambda *x: self.signal_backup_settings.emit(),
			qtawesome.icon('msc.save-as')
		)

		qth.makeAction(
			self, 'Restore from Backup',
			lambda *x: self.signal_restore_settings.emit(),
			qtawesome.icon('fa.mail-reply')
		)

if _qshot_bootstrap.DEV2024.qsettings_save_backup_command:
	def save_backup(self):
		from qshot.qt.settings import qsettings
		backup_date = dt.datetime.now()

		self.save_preferences()

		bkp = qsettings.save_backup('qshot-3.0', 'QshotWindow', backup_date)
		bkp = qsettings.save_backup('qshot-3.0', 'OLD_CONFIG', backup_date)
		if qshot.DEBUGMODE:
			bkp.parent.startfile()#openSettingsDir()
		self._app.window.showInfo(
			'Saved settings to %s' % bkp,
			'Backup Settings'
		)

def restore_backup(self):
	from qshot.qt.qsettings import restore_backup_dialog
	happy = restore_backup_dialog(
		self._app.window, (
			('qshot-3.0', 'QshotWindow'),
			('qshot-3.0', 'OLD_CONFIG'))
	)
	if happy:
		self._cleared_settings = True # stops writing any more prefs
		self._app.window.showInfo(
			title = 'Happy Ballzz',
			message = 'Restored settings. Please restart QShot!'
		)
	else:
		self._app.window.showError(
			title = 'Something went wrong',
			message = 'Failed to restore preferences'
		)


if qshot._DEV24.qsettings_save_backup_command:
	"""
	if _qshot_bootstrap.DEV2024.qsettings_save_backup_command:
		def save_backup(self):
			from qshot.qt.settings import qsettings
			backup_date = dt.datetime.now()

			self.save_preferences()

			bkp = qsettings.save_backup('qshot-3.0', 'QshotWindow', backup_date)
			bkp = qsettings.save_backup('qshot-3.0', 'OLD_CONFIG', backup_date)
			if qshot.DEBUGMODE:
				bkp.parent.startfile()#openSettingsDir()
			self._app.window.showInfo(
				'Saved settings to %s' % bkp,
				'Backup Settings'
			)

	def restore_backup(self):
		from qshot.qt.qsettings import restore_backup_dialog
		happy = restore_backup_dialog(
			self._app.window, (
				('qshot-3.0', 'QshotWindow'),
				('qshot-3.0', 'OLD_CONFIG'))
		)
		if happy:
			self._cleared_settings = True # stops writing any more prefs
			self._app.window.showInfo(
				title = 'Happy Ballzz',
				message = 'Restored settings. Please restart QShot!'
			)
		else:
			self._app.window.showError(
				title = 'Something went wrong',
				message = 'Failed to restore preferences'
			)


	"""
	def save_backup(group, name, backup_date=None, auto_backup=False):
		backupPath = settings_path(
			group, name, backup=True, backup_date=None, auto_backup=auto_backup
		)
		settings = JsonSettings(group, name, filepath=backupPath)
		settings.save()
		return backupPath

	def latest_backup(group, name, auto_backup=False):
		# type: (str, str, bool) -> Path
		backup_root = settings_path(group, name, backup=True, auto_backup=auto_backup)
		if backup_root.up(2).exists():
			backup_root = backup_root.up(2)
			# regext on folder names to assert that they\re actual backupfolders following the pattern '2023-11-03_21.21.08'
			backupDirs = [
				folder for folder in backup_root.dirs()
				if folder.fnmatch('*202*-*-*')
			]
			backupDirs.sort()
			if backupDirs:
				backupfile = backupDirs[-1] / name + '.json'
				if backupfile.exists():
					return backupfile
	"""
	def auto_backup(ids):
		# Make a new backup if latest backup is older than 24 hours
		now = dt.datetime.now()
		latest = latest_backup(*ids[0], auto_backup=True)
		if not latest or latest.modified() < (time.time() - 60*60*24):#24*60*60):
			for group, name in ids:
				save_backup(group, name, now, auto_backup=True)
			return True
		else:
			return False
	"""
	def restore_backup_dialog(parent, ids):
		# type: (QtGui.Qidget, list[list[str, str]]) -> bool
		happy = False
		startdir = settings_path(*ids[0]).up(2)
		fb = QtGui.QFileDialog(parent, 'Restore backup', startdir)
		fb.setFileMode(QtGui.QFileDialog.Directory)
		# get the selected folder
		if fb.exec_():
			backupdir = Path(fb.selectedFiles()[0])
			for group, name in ids:
				backupfile = backupdir / name + '.json'
				if backupfile.exists():
					restore_backup(group, name, backupfile)
					happy = True
		return happy

	def restore_backup(group, name, backupfile=''):
		# type: (str, str, str) -> tuple[Path, dict]
		if not backupfile:
			backupfile = latest_backup(group, name)

		json_settings = JsonSettings(group, name, backupfile)
		settings = json_settings.read()

		from qshot.qt.QtCore import QSettings
		qsettings = QSettings(group, name)
		for k, v in settings.items():
			qsettings.setValue(k, v)
		return backupfile, settings



def settings_path(group, name, python_version=sys.version_info.major):
	# type: (str, str, str) -> Path
	ext = 'py' if format=='python' else format
	assert isinstance(python_version, int)
	"""
	if backup or auto_backup:
		backup_date = backup_date or dt.datetime.now()
		if auto_backup:
			path = Path(
				'%userprofile%/_qshot/settings_autosave/{group}/{date}/{name}.{ext}'
				.format(
					date = backup_date.strftime('%Y-%m-%d'),
					**locals()
				)).expandvars()
		else:
			path = Path(
				'%userprofile%/_qshot/settings_backup/{group}/{date}/{name}.{ext}'
				.format(
					date = backup_date.strftime('%Y-%m-%d_%H.%M.%S'),
					**locals()
				)).expandvars()
	else:
	"""
	#path = Path(
	#	'%userprofile%/_qshot/settings/{group}/{name}.{ext}'
	#	.format(**locals())
	#).expandvars()

	path = Path(
		'%userprofile%/_qshot/settings/qshot3-py{python_version}/{group}-{name}.json'
		.format(py_version=sys.version_info.major, **locals())
		).expandvars()

	return path