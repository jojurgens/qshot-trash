import os, sys
import qshot
from qshot.qt import QtCore as Qc, mayaWindow
from qshot.qt import QtGui as Qg
from qshot.qt.QtCore import Qt
from qshot.qt.QtCore import *
from qshot.qt.QtGui import *
from qshot.qt import QtCore, QtGui
import qshot.configg.gui as config_gui

MOVE_WINDOW = False
DEFAULT_STYLE = config_gui.look['style']
if QtGui.qt5:
	DEFAULT_STYLE = 'Fusion'

if config_gui.SCHEME=='motif':
	DEFAULT_STYLE = 'motif'
##if config_gui.SCHEME=='white':
##	DEFAULT_STYLE = 'WindowsVista'

def qApplication(qapp=None):
	"""
	Return QApplication instance. Creates it if it doesn't already exist
	"""
	instance = Qg.QApplication.instance()
	if instance and qapp and instance is not qapp:
		raise Exception('instance is not qapp')
	if not instance:
		return Qg.QApplication(sys.argv)
	return instance



def _showWidget(widget=None, parent=None):
	if hasattr(widget, 'show'):
		widget.show()
	elif hasattr(widget, 'window'):
		widget.window.show()
	elif hasattr(widget, 'widget'):
		widget.widget.show()
	else:
		parent.show()


##def mayaWindow():
##	if 'maya' not in sys.executable.lower():
##		return None
##
##	# PySide
##	import qshot
##	import maya.OpenMayaUI as apiUI
##
##	if qshot.QT_VERSION=='PySide':
##		import shiboken
##		ptr = apiUI.MQtUtil.mainWindow()
##		if ptr is not None:
##			return shiboken.wrapInstance(long(ptr), QtGui.QMainWindow)
##	else:
##		import sip
##		mainWindow = apiUI.MQtUtil.mainWindow()
##		return sip.wrapinstance(long(mainWindow), Qc.QObject)


def launch(thing, parent=None, qapp=None, plastique=False, dark=False, show=True,
           child=None, sysexit=True, exec_=True, *args, **kwargs):
	"""
    There are several ways of launching a gui. To load any gui - whether it be an
    instance of QMainWindow or any QWidget, you can call launch directly
    with the gui class as the first argument, followed by any arguments that
    willl be passed to the gui's constructor (__init__) method.

    So, instead of the traditional ::

      qapp = QtGui.Qapplication()
      gui = MyGui(parent=None)
      gui.show()
      sys.exit(qapp.exec_())

    You can do this: ::

      launch(MyGui, parent=None)

    Aditionally, you can add the launch as a classmethod on the gui class: ::

      MyClass(QWidget):
         def __init__(self, parent):
             super(MyClass, self).__init__(parent)

         @classmethod
         def launch(self, *args, **kwargs):
             return launch(self, *args, **kwargs)

    And then just start the gui by calling

      MyGui.launch(parent=None)

    Launch automatically figures out if you're running inside Maya, so that any
    gui launched inside Maya is parented properly to the main Maya window.
	"""
	if isinstance(thing, Qg.QWidget):
		widget = thing
		class_ = None
	else:
		widget = None
		class_ = thing
	del(thing)


	if 'maya' in sys.executable.lower():
		parent = mayaWindow()
		widget = class_(parent, *args, **kwargs)
		widget.qapp = None
		if show:
			_showWidget(widget, parent)
		return widget

	elif 'nuke' in sys.executable.lower():
		qapp = QtGui.QApplication # create qapp if doesnt exist, or use instance
		qapp.dark = True
		parent = QtGui.QApplication.activeWindow()
		widget = class_(parent, *args, **kwargs)
		if show:
			_showWidget(widget, parent)

	else:
		qapp = qApplication(qapp) # create qapp if doesnt exist, or use instance
		qapp.dark = dark # hack
		qapp.DARK_SCHEME = dark # hack
		qapp.setStyle(DEFAULT_STYLE) # jadda jadda, just set it no matter what foer nwo, to get white sceme to work

		if class_ is not None:
			widget = class_(parent, *args, **kwargs)

		if not qshot.SCHEME=='light':
			from darkscheme import applyScheme
			widget.colorScheme = applyScheme(widget, dark)

		if show:
			_showWidget(widget, parent)


		if 'coverage' in sys.argv:
			qapp.exec_()
			return widget

		# from orig:
		if exec_ and not child: # how to know if this belongs to a running qapp instance? query for other qapp children?
			if sysexit:
				sys.exit(qapp.exec_())
			else:
				qapp.exec_()

	return widget # caller class instance


if __name__=='__main__':
	from qtlib.demos import demo_gui

	class Demo2(QtGui.QMainWindow):
		def __init__(self, parent):
			# must call parent MainWindow class first
			super(Demo2, self).__init__(parent)

			# required. This will be the parent to rest of the gui
			# Make sure you set this as the window's central widget
			self.widget = QtGui.QWidget()

			# MainWindow is not a QMainWindow subclass in itself. The actual
			# Qt window is simply an attribyte on the MainWindow instance
			self.setCentralWidget(self.widget)

			# All layouts and widgets, except the main widget and toolbars,
			# are accessible through the gui attribute. This keeps the MainWindow
			# instance nice and clean, woth only custom attributes
			self.gui = demo_gui.Ui_Form()

			# Execute the Qt ui file
			self.gui.setupUi(self.widget)

	launch(Demo2, dark=True, sysexit=False)
	launch(Demo2, sysexit=True)
