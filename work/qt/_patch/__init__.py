from qshot.qsix import basestring

def isQtInstance(obj, names):
	if isinstance(names, basestring):
		names = [names]
	result = False
	for name in names:
		if isinstance(obj, getattr(QtGui, name)):
			result = True
			break
		if _qt5_monkeypatch\
		   and isinstance(obj, getattr(_qt5_monkeypatch, name)):
			result = True
			break
	return result