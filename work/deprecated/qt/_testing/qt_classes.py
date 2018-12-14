__init__

##if QT_VERSION.lower() == 'pyqt5':
##	#import tank.pyside2_patcher as _patch
##	#_patch.main()



##if QT_VERSION in ('PySide2','PyQt5'):
##	import _QtWrapper
##	from _QtWrapper import QtGui, QtWidgets, QtCore
##	Qt = QtCore.Qt
##	#QT_VERSION = _QtWrapper.__qt_version__
##	__version__ = _QtWrapper.__qt_version__
##	for k in dir(QtWidgets):
##		setattr(QtGui, k, getattr(QtWidgets, k))
##	#Qt.__binding_version__ = Qt._QtCore.PYQT_VERSION_STR
##else:

"""
##from PyQt4.QtCore import QT_VERSION_STR
##from PyQt4.pyqtconfig import Configuration
##
##print("Qt version:", QT_VERSION_STR)
##cfg = Configuration()
##print("SIP version:", cfg.sip_version_str)
##print("PyQt version:", cfg.pyqt_version_str)
"""


# Work in progress: Generate a file containing QtGui subclasses whose __init__
# method takes arguments corresponding to all properties normally accessed by
# setter methods.
'''
from qshot.qt import QtGui

for thing in [x for x in sorted(dir(QtGui)) if x.startswith('Q')]:
    cls = getattr(QtGui, thing)
    if callable(cls):
        print """

class %s(QtGui.%s):
    def __init__(self, parent,""" % (thing, thing)
        setters = [x for x in sorted(dir(cls)) if x.startswith('set')]
        for setter in setters:
            method = getattr(cls, setter)
            getter = setter[3].lower() + setter[4:]
            if not hasattr(cls, getter):
                if not hasattr(cls, 'is'+getter.capitalize()):
                    #print 'QtGui.%s.is%s' % (thing, getter.capitalize())
                    #print 'QtGui.%s.%s' % (thing, getter), '-', method
                    #thing
                    pass
            if getter != 'XXXparent':
                print '	             %s = None,' % getter
        print """	             ):
        args = locals(); del(args['self'])
        super(QtGui.%s, self).__init__(parent)
        setProperties(self, args)""" % thing

'''