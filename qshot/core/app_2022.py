import datetime as dt

import _qshot_bootstrap
import qshot
import qshot.startup
from qshot.lib import qdebug
from qshot.qsix import basestring

try:
	from qshot.qt.qthelpers import simpleRepr
except:
	simpleRepr = repr

if qshot.TYPE_CHECKING:
	from typing import Optional, Callable
	from .app import Context # type: ignore
	from .app import QClock # type: ignore
	from qshot.qt.window import FunkyWindow # type: ignore


	# Classes that inherit from this...
	from qload.application import QloadApp, QloadGuiApp # type: ignore
	from qshot.apps.qclock.app import QClock
	from qshot.apps.qclock.gui.create_activity_panel.create_activity_panel import CreateActivityApp # type: ignore
	from qshot.apps.qclock.gui.activity_panel.activity_panel import ActivityApp # type: ignore
	from qshot.entities.project.form.create_project_form import CreateProjectApp # type: ignore


class CoreApp(object):
	_name = ''
	_version = 0
	_minor_version = 0
	_log = None # type: qshot.loggers.QshotLogger # type: ignore

	@property
	def _id(self):
		qshot.RAISE_HELL('appi_id')
		return self.app_id_2024

	def __init__(
		    self,
		    attach_errorlogger = _qshot_bootstrap.ERRORLOGGER,
		    report_exceptions = _qshot_bootstrap.ERRORLOGGER,
		    parent_app = None,
		    running_gui = False,
		    **swallow
		):
		"""
		`attach_errorlogger`: Whether to attach the error logger to sys.stderr.
		`report_exceptions`: Whether to report exceptions.
		`parent_app`: Parent app - usually None, but may be the main QShot app.
		"""
		if swallow:
			qshot.RAISE_HELL('I swallowed')
		self.app_id_2024 = (self._name, self._version)
		self._version_str = (
			'{_name} {_version}-beta{_minor_version}'.format(
				_name = self._name, _version = self._version,
				_minor_version = self._minor_version
			)
		)
		self._running_gui = running_gui

		if self._log is None:
			from qshot.loggers import getLogger
			self._log = getLogger('%s.App (%s)' % (__name__ , self.__class__.__name__))

		# One app may be connected to another app. In this case, the ActivityApp
		# is usually connected to the QClock app - though it will work fine in
		# standalone mode. Parent apps do not currently serve any purpose, but
		# may be used for having the top level app managing preference saving on
		# shutdown. Really haven't decidced
		self._parent_app = parent_app # type: QClock # type: ignore

		self.reporter = None
		if self._parent_app and attach_errorlogger:
			self.reporter = self._parent_app.reporter # type: ignore

		# Setup logging to RollBar
		# FixMe> Make child apps inherit from main app (QClock > ActivityApp)
		if attach_errorlogger:
			from qshot.lib.qdebug import Reporter
			self.reporter = Reporter(
				project = self._name.lower(),
				environment = '%s-b%s' % (self._version, self._minor_version),
			)
			if report_exceptions:
				self.reporter.attach_rollbar(raise_exceptions=True)

		self.logged_in_user = qshot.startup.LoggedInUser.user
		## self.report_message('Started {} {}'.format(*self._id))

		self.context = None # type: Context # type: ignore
		self.window = None # type: FunkyWindow | None
		self._children = []
		self._subscribers = []
		self._previous_context = self.context

	def set_context(self, context):
		"""Sets the current context for the app and pushes the context to all child objects."""
		self.context = context
		self.push_context()

	def refresh_context(self, *x, **xx):
		"""Refreshes the context. Must be implemented in the child class."""
		raise Exception('Must be implemented on child class')

	def push_context(self):
		"""
		Each time context changes, we loop through all child objects (usually
		Qt widgets) that have registered themselves with the app by calling
		``app.connect()``.

		Any object that has a method named either ``contextChanged`` or
		``context_changed`` are called with the context. It is then up to each
		individual child object to update itself with the relevant data.

		We then look for child objects that have registered interest in specific
		context data, and push it to them if the data in question has changed.

		Connected children receive the complete context when ever it is changed -
		and, must decide on their own what to do with the context data.
		Objects that subscribe to specific data, on the other hand, only receive
		when that particular value has changed in the context.
		"""
		self._log.debug('[context] Push context `%s`' % self.context)
		for child in self._children:
			func = getattr(
				child, 'contextChanged', getattr(child, 'context_changed', None)
			)
			if func:
				blocked = None
				if hasattr(child, 'blockSignals'):
					# For Qt widgets, we need to avoid infinite signal loops
					# by blocking signals on it before calling ``contextChanged``.
					# In cases where we do want the child's signals to be emitted,
					# that needs to be handled in the child's method.
					# Actually, having the app doing this rather than doing it
					# on every single widget may be ugly, but life's too short...
					blocked = child.signalsBlocked()
					child.blockSignals(True)

				# Call the contextChanged/context_changed method
				self._log.nag(
					'Call {}.{}()'.format(
						str(func).split('of <')[-1].split(' ()')[0], func.__name__
					)
				)
				if 'dev' in __file__:
					func(self.context)
				else:
					try:
						func(self.context)
					except Exception as err:
						if 'dev' in __file__.lower():
							# Set a breakpoint here if you wanna try again on fails.
							# It will still fail, but at least you can try to figure
							# stuff out, if you're the breakpoint kind'a guy
							qshot._BREAKPOINT
							func(self.context)
						# fixme: handle errors better here
						print('CONTEXT FAIL: ' + repr(err))

				if blocked is not None:
					# Restore signals where applicable
					child.blockSignals(blocked)
		self._push_to_subscribers()

	def _push_to_subscribers(self):
		"""
		Push relevant context data to subscribed child objects.
		Subscribers receive updates only if the value has changed.
		"""
		for child, properties in self._subscribers:
			if not properties:
				continue
			if isinstance(properties, basestring):
				properties = [properties]
			data = {}

			for prop in properties:
				if (not self._previous_context
					or self.context[prop]!=self._previous_context[prop]):
					data[prop] = self.context[prop]

			if data:
				if hasattr(child, 'blockSignals'):
					blocked = child.signalsBlocked()
					child.blockSignals(True)
				else:
					blocked = None

				self._log.debug('[context] Push data {} to {}'.format(
					list(data.keys()), simpleRepr(child)
				))
				data['_pushed'] = dt.datetime.now()
				child.propsChanged(data)

				if blocked is not None:
					child.blockSignals(blocked)

			#if (not data
			#	and 'TaskList' in str(child)
			#	and child.listWidget.topLevelItemCount()):
			#	# Temp hack to ensure we actually clear the stupid list
			#	child.propsChanged([])

	_connect_child = lambda slf, *x: slf.connect(secret='kdjdjd', *x)
	_app_connect = lambda slf, *x: slf.connect(secret='kdjdjd', *x)

	def connect(self, child, secret = ''):
		"""
		Connects a child object to the app so that it can receive updates on
		context changes. In order for this to happen, the child neds to have a
		method named `context_changed` or `contextChanged`. This is similar to
		children that are subscribing to specific context property changes -
		the difference being that it will get called on *all* context changes,
		rather than only when the subscribed property is changed.
		"""
		if not secret:
			qshot.RAISE_HELL('Use _connect_child()')
		if child not in self._children:
			self._log.debug('Connected child %s to app' % simpleRepr(child))
			self._children.append(child)
		return self

	def register_widget(self, objectName, widget, *x, **xx):
		"""
		Same as ``App.connect()``. Provided for backwards compatibility with
		widgets that also need to work with the Qshot version of this class
		"""
		if qshot.__version__.startswith('4'):
			qshot.RAISE_HELL('Use _connect_child()')
		self._connect_child(widget)

	def subscribe(self, widget, keys):
		"""
		Makes a child object subscribe to changes to specific properties on the context.
		Subscribes a child object, so that it receives updates for specific properties
		in the context. The child must have a method named propsChanged that will be
		called automatically with the updated values.
		"""
		if isinstance(keys, basestring):
			keys = [keys]
		self._subscribers.append((widget, keys))

	def message_from_child(self, what_did, *args, **kwargs):
		"""
		Lazy ass alternative to passing signals from a widget all the
		way up to the app, so that we don't have to chain a million QSignals.
		Haven't decided yet how to do this properly - or if something like this
		ought to be supported in the first place.
		"""
		raise Exception('Must be implemented on child class')

	def report_message(
		    self,
		    msg, # type: str
		    extra_data = None, # type: dict | None
		    payload_data = None, # type: dict | None
		    level = 'info',
		    prefix=''
		):
		"""Send data to RollBar - or any other service we may support in the future."""
		assert msg
		payload_data = payload_data or {}
		payload_data.update({
			'app-version': self._version_str,
			'user':        qshot.startup.LoggedInUser.shortname
		})
		if prefix:
			msg = prefix + msg

		args = {
			'message':  msg, 'level': level,
			'extra_data': extra_data,
			'payload_data': payload_data
		}
		if self.reporter:
			self.reporter.report_message(**args)
		else:
			qdebug.report_message(**args)

	def show_message(self, text='', timeout=2000):
		"""
		Shows given text in a popup box when running in gui (not a QmessageBox!),
		or just prints the message text if running commandline.
		"""
		if self._running_gui:
			parent = getattr(self.window, 'header', self.window)
			self.window.showPopup(text, timeout=timeout, parent=parent)
		else:
			print(text)

	def show_error(self, text, dialog_title=''):
		if self._running_gui:
			self.window.showError(title=dialog_title, message=text)
		else:
			raise Exception(text)

	def show_warning(self, text='', dialog_title='', none_gui='warn'):
		if self._running_gui:
			self.window.showWarning(title=dialog_title, message=text)
			print('WARNING: ' + text)
		else:
			if none_gui=='raise':
				raise RuntimeError(text)
			else:
				self._log.warn(text)
				print('WARNING: ' + text)

	def save_settings(self):
		"""
		Need to figure out the best way to do this...

		Qshot uses QSettings, but that sucks in multiple ways. So should we use
		json, yaml, .ini files, database?

		Database is probably the best, since user settings won't be bound to the
		machine it is saved on. But maybe we should have a fallback to some kind
		of local storage for offline use.

		Should each widget save it's own state or should the top gui do it?

		How to identify each widget in the saved settings. Qshot uses objectName(),
		but that requires making sure that every objectName is unique
		"""
		raise NotImplementedError('save_settings')
