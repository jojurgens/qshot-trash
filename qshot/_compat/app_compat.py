import time
import warnings
import qshot

class Preferences(object):
	"""Save user settings to database. Qshot mostly uses QSettings, but we will
	be changing to saving preferences to db, so that user settings remain the
	same on all machines"""
	def __init__(self, app_id_2018, preference_defaults):
		if isinstance(app_id_2018, basestring):
			warnings.warn('App has no version number - settings will not be saved')
		self._app_id_2018 = app_id_2018
		if self._app_id_2018 is None:
			return
		name, version = self._app_id_2018 = app_id_2018
		self._user_settings = qshot.LoggedInUser.user.settings
		if not self._user_settings:
			# no data exists yet - first time this is run
			self._user_settings = {}
		self._user_settings.setdefault(name, {})
		self._user_settings[name].setdefault(version, {})

		# The following are changed once we replace `self.__dict__` with
		# `self._user_settings` - we just have it here to get syntax completion
		self.widgets = {}
		self.mediaviewer = {}

		# Apply `self._user_settings` to `self` or use defaults
		self.__dict__.update(self._user_settings[name][version])
		self._qshot_version = qshot.__version__

		# debug hack
		self._widget_registry = {}
		if preference_defaults:
			for code, data in preference_defaults.items():
				if not self.__dict__.get(code):
					self.__dict__[code] = data.copy()

	def keys(self):
		return self.__dict__.keys()

	def __getitem__(self, key, value):
		return self.__dict__[key]

	def __setitem__(self, key, value):
		self.__dict__[key] = value

	def save(self):
		if isinstance(self._app_id_2018, basestring):
			return
		data = self.__dict__.copy()
		[data.pop(k) for k in data.keys() if k.startswith('_')]

		widget_values = {}
		for k,v in self.widgets.items():
			if v != {}:
				widget_values[k] = v
		data['widgets'] = widget_values

		name, version = self._app_id_2018

		saved_settings = qshot.LoggedInUser.user.settings
		if not saved_settings:
			# no data exists yet - first time this is run
			saved_settings = {}
		saved_settings.setdefault(name, {})
		saved_settings[name][version] = data

		qshot.LoggedInUser.user.settings = saved_settings
		qshot.LoggedInUser.user.commit()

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
	elif not hasattr(self, '_app_id_2018'):
		warnings.warn("Missing 'app_id_2018'. User settings will not be saved for this application")
		self._app_id_2018 = None
	if self._parent_app:
		self.preferences2018 = None
	else:
		defaults = getattr(self, '_preference_defaults', {})
		self.preferences2018 = Preferences(self._app_id_2018, defaults)

	if application_id:
		raise Exception('application_id')
	if application_name:
		raise Exception('application_name')


	if save_settings_on_close:
		# notebranch
		def widgetCloseEvent(app, event):
			app.saveSettings(window=True)
		widget.closeEvent = lambda ev: widgetCloseEvent(self, ev)

def App_save_preferences(self):
	tm = time.time()
	self.preferences2018.save()
	if hasattr(self, '_child_apps'):
		for app in self._child_apps:
			if app.preferences2018:
				app.preferences2018.save()
##	print 'SAVED USER PREFS {0:.2f}'.format(time.time()-tm)


# @093 Signals to App experiment
def App_send_note_mail(data):
	print 'APP SLOT: send_note_email'

def App_connect_signals(app, signals):
	for name, signal in signals:
		if name == 'sign2018_send_note_mail':
			signal.connect(App_send_note_mail)
			return
	raise NotImplementedError('app signals')