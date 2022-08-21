from . import api
from . import util
from . import mel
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

PyNode = unicode
Attribute = unicode
SCENE = unicode