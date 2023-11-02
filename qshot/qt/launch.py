from __future__ import absolute_import
import os, sys
import qshot
from qshot.qt import QtGui, Qt, QtCore
from qshot.qt.QtCore import *
from qshot.qt.QtGui import *

MOVE_WINDOW = False
DEFAULT_STYLE = 'Plastique'
if qshot.qt._QT5:
	DEFAULT_STYLE = 'Fusion'


def _showWidget(widget=None, parent=None):
	if hasattr(widget, 'show'):
		widget.show()
	elif hasattr(widget, 'window'):
		widget.window.show()
	elif hasattr(widget, 'widget'):
		widget.widget.show()
	else:
		parent.show()


def launch(thing, parent=None, qapp=None,
		   plastique=None, dark=True,
		   show=True,
           child=None, sysexit=True, exec_=True, return_qapp=False, *args, **kwargs):
	"""
    There are several ways of launching a gui. To load any gui - whether it be an
    instance of QMainWindow or any QWidget, you can call launch directly
    with the gui class as the first argument, followed by any arguments that
    will be passed to the gui's constructor (__init__) method.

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
	if 'qapp' in kwargs:
		qshot.RAISE_HELL('deprecated argument qapp')
		kw
	if isinstance(thing, QtGui.QWidget):
		widget = thing
		class_ = None
	else:
		widget = None
		class_ = thing

	if qshot.EXECUTABLE != 'python':
		if not parent:
			from qshot.qt import getMainWindow
			parent = getMainWindow()

		widget = class_(parent, *args, **kwargs)

		from qshot.qt.darkscheme import applyScheme
		widget.colorScheme = applyScheme(widget, dark)

		if show:
			_showWidget(widget, parent)
		return widget

	else:
		# create qapp if doesnt exist, or use instance
		qapp = QtGui.QApplication.instance() or QtGui.QApplication([])

		if DEFAULT_STYLE:
			qapp.setStyle(DEFAULT_STYLE)

		try:
			widget = class_(parent, *args, **kwargs)
		except TypeError:
			try:
				widget = class_(parent)
			except TypeError:
				widget = class_()

		if not qshot._GUI_STYLE=='light':
			from qshot.qt.darkscheme import applyScheme
			widget.colorScheme = applyScheme(widget, dark)

		if show:
			_showWidget(widget, parent)


		if 'coverage' in sys.argv:
			qapp.exec_()
			return widget

		if exec_:
			if sysexit:
				sys.exit(qapp.exec_())
			else:
				qapp.exec_()

	if return_qapp:
		return qapp, widget
	return widget # caller class instance


if __name__=='__main__':
	from qshot.qt.style.demo.qshot_example import WidgetGallery
	launch(WidgetGallery)
