from application import *
from preferences import *
from support import *
from base_application import BaseApplication
from _qshot_bootstrap import QT_VERSION, _IS_MAYA, _IS_NUKE, _IS_RV

# This is some completely forgotten refactor, I think. Only used by QLoad's
# Explorer context menu
def override(func):
	def wrapper(*args, **kwargs):
		self = args[0]
		app = get_app_from_parent(self)
		override = app.appOverrides.get(func.func_name, {})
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