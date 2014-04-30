import os, sys
sys.path.insert(0, r'S:\pipeline\qscripts\qscripts_jj2\qscripts\packages\qshot\qshot_2_1')
from qt import QtCore, QtGui, Qt
import environment as env
import environment_setup

try:
	from qshot.qgrid._dependencies.window3 import MainWindow
except:
	from qshot.qt.window import MainWindow

class EnvironmentGui(MainWindow):
	_app_id = ('qconfig', 'EnvironmentGui')
	windowTitle = 'Qvisten Environment Setup!'

	def __init__(self, *args, **kwargs):
		self.reset_buttons = {}
		self.lineedits = {}
		super(EnvironmentGui, self).__init__(*args, **kwargs)


	def show(self):
		super(EnvironmentGui, self).show()

		environment_setup.qt_set_required_variables(self)
		environment_setup.qt_checkout_required_programs(self)


	def setupUi(self, MainWindow):
		self.fields = {}
		self.setWindowTitle('Qvisten Environment Setup')

		self.centralwidget = QtGui.QWidget(MainWindow)
		self.verticalLayout = QtGui.QVBoxLayout(self.centralwidget)

		self.tabWidget = QtGui.QTabWidget(self)
		self.tabWidget.setContentsMargins(0,0,0,0)
		self.verticalLayout.addWidget(self.tabWidget)

		self.tab_paths = self.add_tab('Paths',   self._path_rows, self._path_buttons, env.PATH_DEFAULTS)
		self.tab_paths = self.add_tab('Scripts', self._path_rows, self._path_buttons, env.SCRIPT_DEFAULTS)
		self.tab_programs = self.add_tab('Programs', self._programs_rows, self._programs_buttons, env.PROGRAM_DEFAULTS)

		self.setCentralWidget(self.centralwidget)
		#self.tabWidget.setCurrentIndex(0)

	def add_tab(self, name,  items_method, button_method, entries):
		tab = QtGui.QWidget()
		self.tabWidget.addTab(tab, name)
		layout = QtGui.QVBoxLayout(tab)
		tab.setLayout(layout)

		items_method(layout, entries)

		spacer = QtGui.QSpacerItem(1, 2, QtGui.QSizePolicy.Minimum, QtGui.QSizePolicy.Expanding)
		layout.addItem(spacer)

		button_layout = QtGui.QHBoxLayout()
		layout.addLayout(button_layout)
		spacer = QtGui.QSpacerItem(2, 1, QtGui.QSizePolicy.Expanding, QtGui.QSizePolicy.Minimum)
		button_layout.addItem(spacer)

		button_method(button_layout)

		return tab, button_layout


	def _path_rows(self, layout, entries):
		for entry in entries:
			if entry is None:
				spacer = QtGui.QSpacerItem(1, 10, QtGui.QSizePolicy.Fixed)
				layout.addItem(spacer)
				continue

			key, default, doc =  entry['key'], entry['value'], entry['help']

			value = env.getenv(key)

			row = QtGui.QHBoxLayout()
			label = QtGui.QLabel(key)

			field = QtGui.QLineEdit()
			field.setText(value)
			field.ORIGINAL_VALUE = value
			field.REQUIRED = entry.get('required')

			helptext = QtGui.QLabel(doc)
			self.fields[key] = field

			row.addWidget(label)
			row.addWidget(field)

			butt = self.button_menu(entry, field)
			row.addWidget(butt)

			row.addWidget(helptext)

			label.setFixedWidth(130)
			field.setMinimumWidth(200)
			helptext.setFixedWidth(250)
			layout.addLayout(row)

			self.reset_buttons[key] = butt
			self.lineedits[key] = field


	def button_menu(self, entry, lineedit):
		butt = QtGui.QPushButton('')
		butt.setFixedWidth(15)
		butt.setFlat(True)
		butt.setToolTip(str(entry))
		menu = QtGui.QMenu()
		import qshot.qt.qthelpers as qth
		enabled = entry['current_value'] not in (None, entry['value'])
		butt.setEnabled(enabled)
		qth.makeAction(menu, 'Reset to default',
		               lambda x, e=entry, l=lineedit, b=butt: self.reset_default(e,l,b))
		butt.setMenu(menu)
		return butt

	def reset_default(self, entry, lineedit, button):
		if entry['value'] != entry['current_value']:
			lineedit.setText(entry['value'])
			button.setEnabled(False)

	#def _on_text_changed(self, key):



	def _path_buttons(self, button_layout):
##		self.reset_button = QtGui.QPushButton('Reset')
##		self.reset_button.setEnabled(False)

		self.apply_button = QtGui.QPushButton('Apply')
		self.apply_button.clicked.connect(self.save)

		#self.reset_button.setFixedWidth(100)
		self.apply_button.setFixedWidth(100)

		#button_layout.addWidget(self.reset_button)
		button_layout.addWidget(self.apply_button)


	def _programs_rows(self, layout, entries):
		for entry in entries:
			if entry is None:
				spacer = QtGui.QSpacerItem(1, 10, QtGui.QSizePolicy.Fixed)
				layout.addItem(spacer)
				continue

			key, default =  entry['key'], entry['value']
			value = env.getenv(key)

			row = QtGui.QHBoxLayout()
			label = QtGui.QLabel(key)

			field = QtGui.QLineEdit()
			field.setText(value)
			field.ORIGINAL_VALUE = value
			#field.REQUIRED = entry.get('required')

			self.fields[key] = field

			row.addWidget(label)
			row.addWidget(field)

			label.setFixedWidth(130)
			layout.addLayout(row)

		spacer = QtGui.QSpacerItem(1, len(layout.children()*25), QtGui.QSizePolicy.Expanding)
		layout.addItem(spacer)
##
##			button_layout = QtGui.QHBoxLayout()
##			layout.addLayout(button_layout)
##
##			spacer = QtGui.QSpacerItem(1, 1, QtGui.QSizePolicy.Expanding)
##			button_layout.addItem(spacer)

	def _programs_buttons(self, button_layout):
		self.checkout_button = QtGui.QPushButton('Local Checkout')
		self.checkout_button.setStatusTip('Copy applications to C drive')
		self.checkout_button.setFixedWidth(100)
		self.checkout_button.clicked.connect(lambda: local_checkout(True))

		button_layout.addWidget(self.checkout_button)


	def checkout_command(self):
		overwite = self.checkout_overwrite.isChecked()
		exist = []
		message = ''
		for k in LOCAL_CHECKOUT:
			if not overwite:
				local_path = env.getenv(k+'_LOCAL')
				if os.path.exists(local_path):
					exist.append(k)

		local_checkout(overwite)

		if exist:
			if len(exist)==1:
				message = exist[0] + ' has'
			elif len(exist)==2:
				message = exist[0] + ' and ' + exist[1] + ' have'
			else:
				message = '%s and %s have' % (', '.join(exist[:-1]), exist[-1])

			message += ' already been checked out. \n'+\
		        "Turn on 'Overwrite files' to replace existing files"

			QtGui.QMessageBox.critical(self.centralwidget, 'Files Exist',
		                               message, QtGui.QMessageBox.Ok)



	def save(self, *x):
		self.apply_button.setDisabled(True)
		self.setCursor(Qt.BusyCursor)
		update_envs = {}
		go_baby = 0
		try:
			for key, widget in self.fields.items():
				value = widget.text()
				if value != widget.ORIGINAL_VALUE:
					print key, widget.text()
					go_baby += 1
					if os.system('setx %s "%s"' % (key, value)):
						raise OSError('Failed to set env var %s' % key)
		except Exception as err:
			QtGui.QMessageBox.critical(self, 'Oh darn', str(err),
		                                  QtGui.QMessageBox.Ok)
			self.apply_button.setEnabled(True)
			return


		if go_baby:
			QtGui.QMessageBox.information(self, 'Happy Monkey',
		                                  ('Set %i environment values.\n\n'
		                                   '1. Close all qShot windows, Maya, Nuke and Hiero.\n'
		                                   '2. QUIT (not just restart) qTray.\n'
		                                   '3. Start qTray again from the Windows StartMenu (or run S:/qtray.pyw)') % go_baby,
		                                  QtGui.QMessageBox.Ok)
		else:
			QtGui.QMessageBox.information(self, 'Happy Monkey', 'No changes to save',
		                                  QtGui.QMessageBox.Ok)

		self.apply_button.setEnabled(True)
		self.setCursor(Qt.ArrowCursor)

if __name__=='__main__':
	EnvironmentGui.launch(dark=True)
