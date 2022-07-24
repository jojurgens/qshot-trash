from __future__ import print_function
try:
	import pymel.all as p
except:
	p = None
from qshot.qt import QtGui,QtCore, Qt

class toggleWindows(object): # toggleWindows()
	"""Hide and restore visible windows.
	If ``setOpacity`` is True, window Z order will be preserved when restoring."""
	_windows = []
	def __init__(self, hide, setOpacity=False):
		self.setOpacity = setOpacity
		if hide:
			self.hide()
		else:
			self.restore()
##			if not self._windows:
##				print('Warning: No window state has been saved')
##			else:
##				self.restore()
##		else:
##			if self._windows:
##				self.restore()
##			else:
##				self.hide()

	def hide(self):
		self.__class__._windows = []
		windows = p.lsUI(wnd=True)
		#windows = [win.asQtObject() for win in windows]
		for win in windows: # windows[0].windowTitle()
			if win.name() not in ('MAYAWINDOW', 'MayaWindow', 'MAYAWINDOW|nexFloatWindow'):
				qtWin = win.asQtObject()
				print('hide',qtWin, qtWin.objectName())
				self._windows.append([qtWin, qtWin.pos()])
				if self.setOpacity:
					qtWin.setWindowOpacity(0)
				else:
					qtWin.hide()

	def restore(self):
		for qtWin, pos in self._windows:
			print('show',qtWin, qtWin.objectName())
			if self.setOpacity:
				qtWin.setWindowOpacity(100)
			else:
				qtWin.show()
				qtWin.move(pos)


def getVisiblePanels(panelType='', PySide=False):
	"""Returns list of panels that are
	currently visible in the main window's panel layout - as PyMel or PySide objects.
	This does *not* include torn off panels.	::

	  >>> getVisiblePanels('modelEditor')
	  [ui.ModelEditor('MayaWindow|formLayout1|viewPanes|modelPanel1')]
	  >>> getVisiblePanels('modelEditor', True)
	  [<PySide.QtGui.QWidget object at 0x0000000051DEF9C8>]
	"""
	# not implemented
	## By default, this will return PySide objects, but if PyQt is True, the
	## PySide objects are converted to PyQt objects
	if panelType=='modelPanel':
		raise Exception('Use modelEditor, not modelPanel')
	visible = p.mel.getVisiblePanels()
	panels = []
	for panel in p.lsUI(panels=True):
		if panel.name() in visible\
			or (panel.name().startswith('MayaWindow')
		        and panel.name().split('|')[-1] in visible):
			##print panel.name(), '--', panel.type()
			panels.append(panel)
	if panelType:
		panels = [panel for panel in panels if panel.type() == panelType]
	if PySide:
		panels = [panel.asQtObject() for panel in panels]
	return panels


def grabWindow(filepath=''): # grabWindow()
	#import qshot_loader
	toggleWindows(True, True)
##	if qshot_loader._LOADER:
##		qshot_loader._LOADER.window.setWindowOpacity(0)
	QtGui.QApplication.processEvents()

	winId = QtGui.QApplication.desktop().winId()
	pixmap = QtGui.QPixmap.grabWindow(winId)

	toggleWindows(False, True)
##	if qshot_loader._LOADER:
##		qshot_loader._LOADER.window.setWindowOpacity(100)
	if filepath:
		assert filepath.endswith('png')
		pixmap.save(filepath, 'png')
	return pixmap



##def wrapInstance(ptr, base=None, PyQt=True):
##	"""Convert a pointer to a Qt class instance.
##
##	:param int ptr: Pointer to QObject in memory.
##	:param class base: Base class to wrap with.
##	:returns: QWidget or subclass instance
##
##	https://github.com/westernx/uitools/blob/master/uitools/sip.py
##	https://github.com/westernx/uitools/blob/master/LICENSE.txt
##	"""
##	if ptr is None:
##		return None
##	ptr = long(ptr)
##
##	if PyQt:
##		import sip
##		return sip.wrapinstance(ptr, base or QtCore.QObject)
##
##	else:
##		import shiboken
##		if base is None:
##			# Do a generic wrap so that we can detect what type the object
##			# actually is.
##			q_obj = shiboken.wrapInstance(ptr, QtCore.QObject)
##			meta_obj = q_obj.metaObject()
##			class_name = meta_obj.className()
##			super_name = meta_obj.superClass().className()
##
##			base = (getattr(QtGui, class_name, None) or
##					getattr(QtGui, super_name, None) or
##					QtGui.QWidget)
##
##		return shiboken.wrapInstance(ptr, base)