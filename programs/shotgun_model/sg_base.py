import cPickle
#from qshot.lib.qpath import Path

_SHOTGUN = None
@property
def _shotgun():
	if _SHOTGUN:
		return _SHOTGUN
	try:
		import _dependencies.shotgun as shotgun
	except:
		import apps.shotgun as shotgun
	_SHOTGUN = shotgun.Shotgun()

from schema import SchemaError
from _exceptions import *


def plural(word):
	if word.endswith('s'):
		return word + 'es'
	elif word.endswith('y') and not word.lower().endswith('day'):
		return word[:-1] + 'ies'
	return word + 's'

def typestr(x):
	return str(type(x)).split("'")[1].split("'")[0]


def timer(func):
	def wrapper(*args, **kw):
		class_functionName = args[0].__class__.__name__ + '.' + func.func_name
		tm = time.time()
		res = func(*args, **kw)
		print "%s: %s seconds" % (class_functionName, round(time.time()-tm, 4))
		return res
	return wrapper

##class _shotgun(object):
##	__shotgun__ = None
##	def __init__(self):
##		if not self.__shotgun__:
##			self.__class__.__shotgun__ = apps.shotgun.Shotgun()
##		self.shotgun = self.__shotgun__

##
##def _setShitFuckers(slf):
##	if not slf._schema__:
##		slf._schema__ = schema().schema
##	if not slf._schema__:
##		slf.__shotgun__ = _shotgun().shotgun
##	slf.schema = slf._schema__
##	slf.sg = slf.__shotgun__