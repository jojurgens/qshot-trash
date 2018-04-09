import qshot
from qshot.qt import *
Signal = QtCore.Signal
Slot = QtCore.Slot
Property = QtCore.Property

def wrapVariant(x):
    return x
def unwrapVariant(x):
    return x
QT_WRAPPER = qshot.QT_VERSION
