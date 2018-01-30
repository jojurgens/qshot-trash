import qshot

class AppPrefs(object):
	_defaults = {
	    'widgets':{}
	}
	def __init__(self, app_id_2018):
		self._app_id_2018 = app_id_2018
		saved_settings = self.qsettings().value(self._app_id_2018, {})

		# The following are changed once we replace `self.__dict__` with
		# `saved_settings` - we just have it here to get suyntax completion
		self.widgets = {}

		# Apply `saved_settings` to `self` or use defaults
		if saved_settings:
			self.__dict__.update(saved_settings)
		else:
			import copy
			self.__dict__.update(copy.deepcopy(self._defaults))

		# debug hack
		self._widget_registry = {}

	def keys(self):
		return self.__dict__.keys()

	def __getitem__(self, key, value):
		return self.__dict__[key]

	def __setitem__(self, key, value):
		self.__dict__[key] = value

	def qsettings(self):
		from  qshot.qt import QtCore
		qsettings = QtCore.QSettings(*qshot.__id__)
		return qsettings

	def save(self):
		qsettings = self.qsettings()
		values = dict((k,v) for k,v in self.__dict__.items() if not k.startswith('_'))

		widget_values = {}
		for k,v in self.widgets.items():
			if v != {}:
				widget_values[k] = v
		values['widgets'] = widget_values

		qsettings.setValue(self._app_id_2018, values)
		return values

	def get_widget_pref(self, widget):
		if hasattr(widget, '_WIDGETNAMEX'):
			assert widget._WIDGETNAMEX == widget.objectName()
		assert hasattr(widget, 'applySettings2018')
		assert hasattr(widget, 'app2018')

		name = widget.objectName()
		if name in self._widget_registry and self._widget_registry[name] is not widget:
			print('DUPE WIDGET NAME 2018')

		self._widget_registry[name] = widget
		self.widgets.setdefault(name, {})
		return self.widgets[name]

def App__init__(self, app=None,
                save_settings_on_close=False,
                application_id = None,
                application_name = None,
                app_id_2018 = None,
                **swallow):
	if app_id_2018:
		if not hasattr(self, '_app_id_2018') or app_id_2018 != self._app_id_2018:
			self._app_id_2018 = app_id_2018
	elif not self._app_id_2018:
		raise qshot.ArgumentError('app_id_2018')

	self.preferences2018 = AppPrefs(self._app_id_2018)

	if application_id:
		raise Exception('application_id')
	if application_name:
		raise Exception('application_name')
##			self.__id__ = application_id
##		elif not self.__id__:
##			raise Exception('Application.__id__ not set')


	if save_settings_on_close:
		# notebranch
		def widgetCloseEvent(app, event):
			app.saveSettings(window=True)
		widget.closeEvent = lambda ev: widgetCloseEvent(self, ev)

def App_save_preferences(self):
	self.preferences2018.save()
	if hasattr(self, '_child_apps'):
		for app in self._child_apps:
			app.preferences2018.save()


# @093 Signals to App experiment
def App_send_note_mail(data):
	print 'APP SLOT: send_note_email'

def App_connect_signals(app, signals):
	for name, signal in signals:
		if name == 'sign2018_send_note_mail':
			signal.connect(App_send_note_mail)
			return
	raise NotImplementedError('app signals')