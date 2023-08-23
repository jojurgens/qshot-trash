from __future__ import absolute_import
from .application import *
from .application2 import Application2
from .preferences import *
from .support import compatibility
from _qshot_bootstrap import _IS_MAYA, _IS_NUKE

# This is some completely forgotten refactor, I think. Only used by QLoad's
# Explorer context menu
def override(func):
	def wrapper(*args, **kwargs):
		self = args[0]
		app = get_app_from_parent(self)
		override = app.appOverrides.get(func.__name__, {})
		result = None
		if override:
			override_func = override['func']

			if override['execute'] == 'replace':
				# Execute the override function INSTEAD of the original decorated one
				result = override_func(*args, **kwargs)

			elif override['execute'] == 'before':
				# Execute the override function BEFORE the original decorated one
				# and pass the resuklt as arguments to the standard function
				override_result = override_func(*args, **kwargs)
				if not isinstance(override_result, dict):
					raise TypeError('Override before functions must return a dict')
				kwargs.update(override_result)
				result = func(*args, **kwargs)

			elif override['execute'] == 'after':
				# execute the origional decorated function FIRST, then combine
				# its return with that of the override function
				original_result = func(*args, **kwargs)
				result = override_func(original_result=original_result,
				                       *args, **kwargs)
		else:
			result = func(*args, **kwargs)
		return result
	return wrapper

def _raise_39(what):
	import qshot
	if '3.9' in qshot.__version__:
		if 'dev' in __file__.lower():
			raise DeprecationWarning(what)
		return False
	return True