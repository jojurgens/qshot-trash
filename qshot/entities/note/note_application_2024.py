
import _qshot_bootstrap
from qshot.core.app_2022 import CoreApp

class Preferences(object):
	def get(self, key, foo=None):
		return foo

	def _fix_string_bools(self, foo):
		return foo


class BaseApp(CoreApp):
	# Hacks for compatibility between old and new app
	_name = 'qshot-3.0'
	_version = 3
	_minor_version = 15

	def __init__(self, parent_app, parent_widget, id_2018):
		super(BaseApp, self).__init__(
			parent_app=parent_app, running_gui=True, attach_errorlogger=False
		)

		if _qshot_bootstrap._IS_MAYA and not parent_widget:
			from qshot.qt import getWindowParent
			self._parent_widget = getWindowParent()
		else:
			self._parent_widget = parent_widget

##		self.app_id = id_2018
##		self.app_id = id_2018
##		self.__id__ = id_2018
		self.preferences2018 = Preferences()