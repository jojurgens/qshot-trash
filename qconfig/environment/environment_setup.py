import os
import environment as env


def set_required_variables():
	'''Checks current environment variables, and sets any required variables
	that are missing.
	'''
	sat = []
	for entry in [e for e in env.DEFAULTS if e]:
		if entry.get('required'):
			if not os.getenv(entry['key']):
				os.system('setx %s "%s"' % (entry['key'], entry['value']))
				sat.append(entry['key'])
	return sat


def checkout_required_programs(overwrite=False, bat=False):
	'''Copies required programs (Rv, ImageMagick, Ffmpeg etc) to local pipeline folder'''
	if overwrite:
		for k in env.LOCAL_CHECKOUT:
			sync_folders(env.getenv(k), env.getenv(k+'_LOCAL'), bat=bat)
	else:
		gotta_sync = check_required_programs()
		for server_path, local_path in gotta_sync:
			sync_folders(server_path, local_path, bat=bat)


def sync_folders(source, dest, bat=False):
	'''Syncs two folders. Uses robocopy on Windows - not implemented on Linux'''
	# /S : Copy subfolders.
	# /V : Produce verbose output log, showing skipped files
	# /PURGE : Delete dest files/folders that no longer exist in source.
	# /XF Exclude Files matching given names/paths/wildcards.
	flags = '/S /V /PURGE /XF *.pyc /XD *doc *html *src'
	command = ('Robocopy "%s" "%s" %s' % (source, dest, flags))
	if bat:
		import tempfile
		tmp = tempfile.NamedTemporaryFile(mode='w+b', bufsize=-1,
		                                  suffix='.bat', delete=False)
		tmp = tmp.name
		with open(tmp,'w') as f:
			f.write(command)
		print command
		os.startfile(tmp)
	else:
		os.system(command)

# ------------------------------------------------------------------------------

def check_required_variables():
	gotta_set = []
	for entry in [e for e in env.DEFAULTS if e]:
		if entry.get('required') and not os.getenv(entry['key']):
			gotta_set.append(entry)
	return gotta_set

def check_required_programs():
	gotta_set = []
	for k in env.LOCAL_CHECKOUT:
		server_path = env.getenv(k)
		local_path = env.getenv(k+'_LOCAL')
		if not os.path.exists(local_path):
			gotta_set.append((server_path, local_path))
		# get version file
		# compare
	return gotta_set

# ------------------------------------------------------------------------------

def qt_set_required_variables(parent):
	from PyQt4 import QtGui
	missing = check_required_variables()
	if missing:
		message = ('We need to set %i required environment value%s.\n'
		           'This may take a few seconds.\n\n'
                   'When done, please do the following:\n\n'
                    '1. Close ALL qShot windows - as well as Nuke.\n'
                    '2. QUIT (not just restart) qTray.\n'
                    '3. Start qTray again from the Windows StartMenu (or run S:/qtray.pyw)')\
                   % (len(missing), ('','s')[len(missing)>1])

		QtGui.QMessageBox.warning(parent, 'Oh Yeah!', message, QtGui.QMessageBox.Ok)
		set_required_variables()


def qt_checkout_required_programs(parent, overwrite=False):
	from PyQt4 import QtGui
	if not os.path.exists('c:/qvisten_pipeline'):
		message = ("Please create a folder on C:/ called 'qvisten_pipeline'")
		QtGui.QMessageBox.critical(parent, 'Missing folder', message, QtGui.QMessageBox.Ok)
		return

	missing = check_required_programs()
	if missing:
		class Dialog(QtGui.QDialog):
			message = ('We need to copy a few required files to c:/qvisten_pipeline.\n'
		               'This will make Rv start a lot faster, and shit like that.\n'
		               'This may take half a minute.\n\n'
			           'Do not close any of the windows that pop up while this is done.\n')

			def __init__(self, parent):
				super(Dialog, self).__init__(parent)
				layout = QtGui.QVBoxLayout(self)
				#self.setLayout(layout)

				label = QtGui.QLabel(self.message, self)

				butt_go = QtGui.QPushButton('Ok', self)
				butt_go.clicked.connect(self.go_baby)

				butt_cancel = QtGui.QPushButton('Do it later', self)
				butt_cancel.clicked.connect(self.close)

				layout.addWidget(label)
				layout.addWidget(butt_cancel)
				layout.addWidget(butt_go)

				self.setGeometry(300, 300, 290, 100)
				self.setWindowTitle('Missing required files')
				self.show()

			def go_baby(self):
				self.close()
				QtGui.QApplication.processEvents()
				checkout_required_programs(overwrite, bat=True)

		Dialog(parent)

##		message = ('We need to copy a few required files to c:/qvisten_pipeline.\n'
##		           'This will make Rv start a lot faster, and shit like that.\n'
##		           'This may take a few seconds.')
##		QtGui.QMessageBox.warning(parent, 'Oh Yeah!', message, QtGui.QMessageBox.Ok)
##		checkout_required_programs(overwrite)

if __name__=='__main__':
	checkout_required_programs(overwrite=False)
