from application import *
from preferences import *
from support import *
from base_application import BaseApplication
from _qshot_bootstrap import QT_VERSION, _IS_MAYA, _IS_NUKE, _IS_RV


def override(func):
	def wrapper(*args, **kwargs):
		self = args[0]
		appi = get_app_from_parent(self)
		override = appi.overrides.get(func.func_name, {})

		if override:
			override_func = override['func']
			if override['execute'] == 'replace':
				result = override_func(*args, **kwargs)
			elif override['execute'] == 'before':
				override_result = override_func(*args, **kwargs)
				if not isinstance(override_result, dict):
					raise TypeError('Override before functions must return a dict')
				kwargs.update(override_result)
				result = func(*args, **kwargs)
			elif override['execute'] == 'after':
				original_result = func(*args, **kwargs)
				result = override_func(original_result=original_result,
				                       *args, **kwargs)
		return result
	return wrapper