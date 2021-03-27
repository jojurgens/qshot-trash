import os, sys
import qshot
from qshot.qt import QtGui, QtCore, Qt
import qshot.qt.qthelpers as qth
import qshot.icons2 as qicons
##import qshot.qt.tank.qshot_console


class IPythonDialog(QtGui.QDialog):
	killed = QtCore.Signal()
	def __init__(self, parent, widget, kernel_client, kernel_manager, initial_namespace, override_close=True):
		QtGui.QDialog.__init__(self, parent)
		self.setWindowFlags(self.windowFlags() | Qt.WindowMinimizeButtonHint | Qt.WindowMaximizeButtonHint)
		self.setWindowTitle('IPython')

		self.menu = QtGui.QMenuBar(self)
		qth.makeAction(self.menu, 'New Shell', self.newInstance)
		qth.makeAction(self.menu, 'Kill Kernel', self.stop)

		layout = QtGui.QVBoxLayout(self)
		layout.addWidget(self.menu)
		layout.addWidget(widget)

		self._kernel_client = kernel_client
		self._kernel_manager = kernel_manager
		self._override_close = override_close
		self._initial_namespace = initial_namespace

	def closeEvent(self, event):
		if self._override_close:
			self.hide()
		else:
			self._kernel_client.stop_channels()
			self._kernel_manager.shutdown_kernel()
			QtGui.QDialog.closeEvent(self, event)

	def newInstance(self):
		wdg = ipython(self.parent(), **self._initial_namespace)
		wdg.show()

	def stop(self):
		self._override_close = False
		self.close()
		self.killed.emit()

def ipython(parent, overrideClose=True, **namespace):
	from qshot.qt import QtGui, QtCore, Qt
	from IPython.qt.console.rich_ipython_widget import RichIPythonWidget
	from IPython.qt.inprocess import QtInProcessKernelManager
	_initial_namespace = namespace.copy()

	kernel_manager = QtInProcessKernelManager()
	kernel_manager.start_kernel()
	kernel = kernel_manager.kernel
	#kernel.gui = 'qt4'

	kernel_client = kernel_manager.client()
	kernel_client.start_channels()
	kernel_client.namespace = parent

	widget = RichIPythonWidget(parent=parent)
	widget.kernel_manager = kernel_manager
	widget.kernel_client = kernel_client

	namespace, banner = get_namespace(namespace)
	namespace.update({
	    'ipython_widget': widget,
	    'kernel': kernel
	})
	kernel.shell.push(namespace)

	banner.extend(['kernel  IPython kernel',
	               '        %s' % kernel,
	               'ipython_widget'])

	kernel.shell.banner2 = '\n'.join(banner)

	dlg = IPythonDialog(parent, widget, kernel_client, kernel_manager, _initial_namespace)
	dlg.resize(700, 500)
	return dlg

def spyder_shell(parent, **namespace):
	'''Add a spyderlib internalShell'''
	# todo: Use Maya Scripteditor inside Maya?
	if not any(['spyderlib-py26' in p for p in sys.path]):
		sys.path.insert(1, qshot.VENDOR_DIR+'/spyderlib-py26')

	import spyderlib.widgets.internalshell as shell

	namespace, banner = get_namespace(namespace)


##	if 'shell' not in self.app.registry.things:
	#parent.dockWidget = QtGui.QDockWidget("Python Shell")

	#import qshot.qt.all as q
	window = QtGui.QMainWindow(parent)
	window.resize(600, 500)
	window.setWindowTitle("Spyder Shell")
	window.setWindowIcon(qicons.icons.command_prompt_16.QIcon)

	widget = QtGui.QWidget(window)
	lay = QtGui.QVBoxLayout()
	widget.setLayout(lay)
	window.setCentralWidget(widget)
	widget.setContentsMargins(0,0,0,0)
	lay.setContentsMargins(0,0,0,0)

	shellWidget = shell.InternalShell(window, namespace=namespace,
	                                  message='\n'.join(banner))
	lay.addWidget(shellWidget)
	return window, shellWidget

def qshot_scripteditor(parent, **namespace):
	import qshot.qt.tank.qshot_console
	namespace, docs = get_namespace(namespace)
	return qshot.qt.tank.qshot_console.showInQshot(parent, namespace, docs)

def rv_scripteditor(parent):
	import qshot.qt.tank.qshot_console
	return qshot.qt.tank.qshot_console.showInRv(parent, app)

def get_namespace(namespace):
	import qshot, os
	try:
		import studio
	except ImportError:
		try:
			import qshot_deploy
			sys.path.append(qshot_deploy.SYS_PATH['studio'])
			import studio
		except:
			studio = None

	namespace = namespace or {}
	namespace.update({
        'qshot':  qshot,
        'studio': studio
    })

	doc = ['qshot   The main Qshot namespace',
           '        ' + os.path.dirname(qshot.__file__)]
	if 'app' in namespace:
		doc.extend([
	        'app     The main app instance',
	        '        %s' % namespace['app']])
	if 'window' in namespace:
		doc.extend([
	        'window  Main window',
	        '        %s' % namespace['window']])
	if studio:
		doc.extend(['studio  The Studio package',
	                '        ' + os.path.dirname(studio.__file__)])
	return namespace, doc