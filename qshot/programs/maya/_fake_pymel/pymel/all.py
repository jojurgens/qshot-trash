from . import api
from . import util
from . import mel
from qshot.lib.dicts import DictMixin
from qshot.qsix import unicode

def about(**kwargs):
	if 'version' in kwargs or 'v' in kwargs:
		return '2012'
	if 'is64' in kwargs:
		return False
	if 'batch' in kwargs:
		return False
	return True

def internalVar(*args, **kwargs):
	return 'yeah yeah'

def namespace(*args, **kwargs):
	return args

def svnInit(x):
	return True


class _optionVar(DictMixin):
	pass
##	def get(self, key, default):
##		return default
optionVar = _optionVar()

PyNode = unicode
Attribute = unicode
SCENE = unicode

def sequenceManager(*args, **kwargs):
	if 'listShots' in kwargs:
		return []
	raise NotImplementedError('sequenceManager')