from __future__ import print_function, absolute_import, division
from qshot.qsix import basestring
import six

import os, sys, time
import datetime as dt
import imp

_total_time = time.time()

import qshot
import qshot.lib.helpers as h
try:
	from qshot.qt import QtGui, QtCore, Qt
	import qshot.lib.helpers as h
except ImportError:
	try:
		from PySide2 import QtWidgets as QtGui
	except:
		QtGui = None
from . import config
from .config import constants as const


qshot._RUNNING_QCLOCK = True
qshot._QCLOCK_VERSION = 2

from qshot import loggers
LOG = loggers.getLogger(__name__)


_LOGNAME = __name__.replace('activity_panel.activity_panel', 'activity_panel')

class App(object):
	#_name = 'QClock'
	#_version = __version__
	#_minor_version = __minor_version__
	_log = loggers.getLogger(__name__ + '.App')

	def __init__(self,
				 user = None,
				 report_exceptions = 'dev' not in __file__,
				 parent_app = None,
				 running_gui = False,
				 **swallow):
		self._id = (self._name, self._version)
		self._version_str = '%s %s-beta%s' % (self._name, self._version,
											  self._minor_version)
		self._running_gui = running_gui

		# One app may be connected to another app. In QClock's case, the ActivityApp
		# is usually connected to the QClock app - though it will work fine in
		# standalone mode. Parent apps do not currently serve any purpose, but
		# may be used for having the top level app managing preference saving on
		# shutdown. Really haven't decided
		self._parent_app = parent_app

		self._children = []
		self.context = None
		self._previous_context = None

		if config.SUBSCRIBE:
			self._subscribers = []

		# Set the user. This is most likely the first time we hit the database in this session
		self._set_user(user)

		# Qshot compatibility hacks
		self.app_id = self._id
		self.preferences2018 = None
		self.global_config = qshot.sdict(app_id=self._id,
										 preferences2018 = None,
										 savedQsettings = {'qgrid': {}})

		self._setup_reporter(report_exceptions)
		self.report_message('Started QClock %s-%s' % (self._version, self._minor_version),
							level = 'debug',
							payload_data={'file': __file__})


	def _setup_reporter(self, report_exceptions):
		# Setup logging to RollBar
		if self._parent_app and getattr(self._parent_app, 'reporter', False):
			# Reuse parent app's reporter instance. Should maybe pass this as
			# an argument from parent app, but I'm lazy
			self.reporter = self._parent_app.reporter
		else:
			try:
				from qshot.lib.qdebug import Reporter
				self.reporter = Reporter(project = self._name.lower(),
										 environment = '%s-b%s' % (self._version,
																   self._minor_version))
				if report_exceptions:
					self.reporter.attach_rollbar(raise_exceptions=True)
			except:
				# deal with this later
				self.reporter = None

	def _set_user(self, user):
		# FixMe: Difference between user and logged_in_user is confusing
		if user:
			user_record = qshot.api.resolve_user(user)
		else:
			try:
				user_record = qshot.LoggedInUser.data
			except:
				user_record = {}

		self.user = qshot._entity_hash(user_record)
		self.logged_in_user = qshot.startup.LoggedInUser.user._HASH

	def set_context(self):
		raise Exception('Must be implemented on child class')

	def refresh_context(self, activities=False, tasks=False, qclock_entries=False,
						user_tasks=False, recent_tasks=False):
		raise Exception('Must be implemented on child class')

	def push_context(self):
		"""
		Each time context changes, we iter through all child objects/widgets that
		have registered themselves with the app by calling ``app.connect()``.
		Any object that has a method named either ``contextChanged`` or
		``context_changed`` are called with the context. It is then up to each
		individual child object to update itself with the relevant data.

		We then look for child objects that have registered interest in specific
		context data, and push it to them if the data in question has changed.

		Note that whereas connected children receive all context changes, and
		need to decide on their own what to do with it, objects that subscribe
		to specific data, only receive it when that specific value has changed.
		"""
		self._log.info('Push context `%s`' % self.context)
		for child in self._children:
			func = getattr(child, 'contextChanged', getattr(child, 'context_changed', None))
			if func:
				blocked = None
				if hasattr(child, 'blockSignals'):
					# For Qt widgets, we need to avoid infinite signal loops
					# by blocking signals on it before calling ``contextChanged``.
					# In cases where we do want the child's signals to be emitted,
					# that needs to be handled in the child's method.
					# Actually, having the app do this rather than doing it
					# on every single widget may be ugly, but life's too short...
					blocked = child.signalsBlocked()
					child.blockSignals(True)

				# Call the contextChanged/context_changed method
				try:
					func(self.context)
				except Exception as err:
					if 'dev' in __file__:
						func(self.context)
					print('CONTEXT FAIL: ' + repr(err))

				if blocked is not None:
					# Restore signals where applicable
					child.blockSignals(blocked)
		if config.SUBSCRIBE:
			self._push_to_subscribers()

	if config.SUBSCRIBE:
		def _push_to_subscribers(self):
			for child, properties in self._subscribers:
				if not properties:
					continue
				if isinstance(properties, basestring):
					properties = [properties]
				data = {}

				for prop in properties:
					if (not self._previous_context
						or self.context[prop] != self._previous_context[prop]):
						data[prop] = self.context[prop]
				if data:
					if hasattr(child, 'blockSignals'):
						blocked = child.signalsBlocked()
						child.blockSignals(True)
					else:
						blocked = None

					data['_pushed'] = dt.datetime.now()

					props_changed = getattr(child, 'props_changed',
											getattr(child, 'propsChanged', None))
					props_changed(data)

					if blocked:
						child.blockSignals(blocked)

	def connect(self, child):
		"""
		Children may connect themselves to the app, in order to recieve the
		context each time it is changed.
		"""
		if child not in self._children:
			self._log.debug('Connected child %s to app' % child)
			self._children.append(child)
		return self
	_app_connect = lambda slf, *x: slf.connect(*x) # easier to locate methods with none-standard names, so we're using this internally

	def register_widget(self, objectName, widget, *x, **xx):
		"""
		Same as ``App.connect()``. Provided for backwards compatibility with
		widgets that also need to work with the Qshot version of this class"""
		self._app_connect(widget)

	if config.SUBSCRIBE:
		def subscribe(self, widget, keys):
			assert hasattr(widget, 'propsChanged') or hasattr(widget, 'props_changed')
			if isinstance(keys, basestring):
				keys = [keys]
			self._subscribers.append((widget, keys))

	def message_from_child(self, what_did, *args, **kwargs):
		"""
		Lazy ass alternative to passing signals from a widget all the
		way up to the app, so that we don't have to chain a million QSignals.
		Haven't decided yet how to do this properly - or if something like this
		ought to be supported in the first place. Also need to figure out a
		better name for the method.
		"""
		raise Exception('Must be implemented on child class')

	def report_message(self, msg, extra_data=None, payload_data=None,
					   level='info', prefix=''):
		"""Send data to RollBar - or any other service we may support in the future."""
		payload_data = payload_data or {}
		payload_data.update({
			'app-version': self._version_str,
			'app-user': self.user.get('shortname'),
			'logged_in_user': qshot.startup.LoggedInUser.shortname
		})
		if prefix:
			msg = prefix + msg

		args = {
			'message': msg, 'level': level,
			'extra_data': extra_data,
			'payload_data': payload_data
		}
		if self.reporter:
			self.reporter.report_message(**args)
		else:
			from qshot.lib import qdebug
			qdebug.report_message(**args)

	def show_message(self, text, timeout=2000):
		if self._running_gui:
			self.window.showPopup(text, timeout=timeout,
								  parent=self.window.header)
		else:
			print(text)

	def show_error(self, text, title=''):
		if self._running_gui:
			self.window.showError(text, title)
		else:
			raise Exception(text)

	def show_warning(self, text, title='Warning', none_gui='raise'):
		if self._running_gui:
			self.window.showWarning(text, title)
		else:
			if none_gui=='raise':
				raise RuntimeError(text)
			else:
				self._log.warn(text)
				print(text)

	@property
	def window(self):
		if _is_running_gui(self):
			return self._window

	def save_settings(self):
		"""
		Need to figure out the best way to do this...

		Qshot uses QSettings, but that sucks in multiple ways. So should we use
		json, yaml, .ini files, database?

		Database is probably the best, since user settings won't be boind to the
		machine it is saved on. But maybe we should have a fallback to some kind
		of local storage for offline use.

		Should each widget save it's own state or should the top gui do it?

		How to identify each widget in the saved settings. Qshot uses objectName(),
		but that requires making sure that every objectName is unique
		"""
		raise NotImplementedError('save_settings')


class Context(object):
	def __str__(self):
		return 'foo'

	def __repr__(self):
		try:
			return u'<Context %s at %s>' % (self.__str__(), hex(int(id(self))))
		except UnicodeEncodeError:
			return u'<Context at %s>' % hex(int(id(self)))

	def __getitem__(self, key):
		return self.__dict__[key]

	def __setitem__(self, key, value):
		self.__dict__[key] = value

	def copy(self):
		data = self.__dict__.copy()
		return self.__class__(**data)

	def __deepcopy__(self, memo):
		from copy import deepcopy
		return self.__class__(**deepcopy(self.__dict__))

	def __equals__(self, other):
		# just leaving this as a reminder
		raise NotImplemented('Context.__equals__')


def get_app(widget, require_app=True):
	i = 0
	while 1:
		i += 1
		app = getattr(widget, damn_mess, None)
		if app: # and isinstance(app, QClock):
			return app
		widget = widget.parent()
		if widget is None:
			if require_app:
				raise RuntimeError('Could not get app from parent')
			return None

		i += 1
		if i==100:
			if require_app:
				raise RuntimeError('Could not get app from parent')
			else:
				return None


def _is_running_gui(app):
	if not app._running_gui:
		raise RuntimeError('Not running in gui')
	return True