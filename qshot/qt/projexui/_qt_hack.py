from qshot import NULL
from qshot.qt import QT_VERSION as QT_WRAPPER
from qshot.qt import *
Signal = QtCore.Signal
Slot = QtCore.Slot
Property = QtCore.Property

# Simple hacks to avoid having to import xqt. We don't need it since we don't use QVariant
def wrapVariant(x):
    return x
def unwrapVariant(x, default=NULL):
    if x is None and default is not NULL:
        return default
    return x
