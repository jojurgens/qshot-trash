'''Fake PyMel module, to avoid errors when generating Sphinx documentation'''

from . import api
from . import util
from . import mel
from qshot.qsix import unicode

class ALL(object):
	def __getattr__(self, key):
		# just return a callable and pretend everyything went okay, haha
		return self.swallowsEverything

	def __setattr__(self, key, value):
		# just return a callable and pretend everyything went okay, haha
		return self.swallowsEverything

	def swallowsEverything(self, *args, **kwargs):
		pass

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