"""
The `CoreApp` class is a common starting point for QShot applications
- both gui and commandline. It manages essential functionalities such as
context changes, logging, error reporting, and communication between
parent and child apps or widgets.

The main purpose of CoreApp is to manage application/gui state,
and to effeciently push state changes to all child widgets.


The class includes methods to:
- Connect widgets or child objects to the core application, allowing them to receive
  updates on context changes.
- Subscribe widgets to specific data changes in the context.
- Report messages, errors, and logs through external services such as RollBar.
- Handle gui-specific behaviors like showing pop-up messages, warnings, or errors.
- Handle child-parent relationships between apps, allowing for more structured application behavior.
"""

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

class Context(object):
	"""
	The context represents the current state of the application.
	It is usually used to store data that needs to be shared across
	different parts of the app.

	CoreApp allows child widgets to depend on the context in two ways:

	 - **Connected Widgets** receive the entire context evey time it changes.
	 - **Subscribed widgets** only recieves data when specific 'subscribed to'
	    properties on the context change.
	"""
	# The Context class is simply a container for data, so it will have to be
	# implemented from scratch in each app. This is just a bare bones implementation
	# for demonstration purposes, but we may implement more stuff here later.


class CoreApp(object):
	_name = ''
	_version = 0
	_minor_version = 0
	_log = None # type: qshot.loggers.QshotLogger # type: ignore

	def __init__(
		    self,
		    attach_errorlogger = _qshot_bootstrap.ERRORLOGGER,
		    report_exceptions = _qshot_bootstrap.ERRORLOGGER,
		    parent_app = None,
		    running_gui = False,
		    **swallow
		):
		"""
		Base class for apps. This won't do much on its own, as it is designed to be
		subclassed by more specific app classes.

        Initializes core properties like app id, versioning, logging, error reporting,
        whether it's running in a gui, and context management.

       If a parent application is provided, it inherits error
	   reporting and logging handlers from the parent.

        Args:
            attach_errorlogger (bool):
                Whether to attach the error logger to sys.stderr.
            report_exceptions (bool):
                Whether to report exceptions.
            parent_app (CoreApp, optional):
                The parent application, typically None or the main QShot app.
            running_gui (bool):
                Indicates if the app is running in a GUI environment.

        Raises `Exception` if any unexpected keyword arguments are provided.
		"""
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

		# One app may be connected to another app. For example, the ActivityApp
		# is usually connected to the QClock app - though it will work fine in
		# standalone mode. Parent apps do not currently serve any purpose, but
		# may be used for having the top level app managing preference saving on
		# shutdown. Really haven't decidced
		self._parent_app = parent_app # type: App # type: ignore

		self.reporter = None
		if attach_errorlogger:
			if self._parent_app and hasattr(self._parent_app, 'attach_errorlogger'):
				self.reporter = self._parent_app.reporter # type: ignore
		else:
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
		"""Sets a new context for the app and pushes the context to all child objects."""
		self.context = context
		self.push_context()

	def refresh_context(self, *x, **xx):
		"""
		Refreshes the current context. This method must be implemented by subclasses,
		otherwise an exception will be raised every time `refresh_context` is called.
		"""
		raise Exception('Must be implemented on child class')

	def push_context(self):
		"""
		Pushes the current context to all connected child widgets or objects (usually
		Qt widgets). Calls their `contextChanged` or `context_changed` methods with the updated
		context - and updates subscribed child objects with specific context
		data changes.

		Any object that has a method named either ``contextChanged`` or
		``context_changed`` are called with the context. It is then up to each
		individual child object to update itself with the relevant data.

		We then look for child objects that have registered interest in specific
		context data, and push it to them if the data in question has changed.

		Connected children receive the complete context when ever it is changed -
		and, must decide on their own what to do with the context data.
		Objects that subscribe to specific data, on the other hand, only receive
		update calls when that particular value has changed in the context.
		"""
		self._log.debug('[context] Push context `%s`' % self.context)
		for child in self._children:
			func = getattr(
				child, 'contextChanged', getattr(child, 'context_changed', None)
			) # type: Callable # type: ignore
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
		Pushes relevant context data to subscribed child objects.
		Child objects that subscribe to specific properties in the context only receive updates
		when the subscribed properties change, as opposed to connected children, who receive all updates.
		"""
		for child, properties in self._subscribers:
			if not properties:
				continue
			if isinstance(properties, basestring):
				properties = [properties]
			data = {}

			# Only update the child if the property has changed since the last context update.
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
		Connects a child widget or object to the app, enabling it to receive context updates.
		The child object must implement a `contextChanged` or `context_changed` method to
		handle these updates.

		This is similar to children that are subscribing to specific context property changes -
		the difference being that it will get called on *all* context changes,
		rather than only when the subscribed property is changed.
		"""
		if not secret:
			qshot.RAISE_HELL('Use _connect_child()')
		if child not in self._children:
			self._log.debug('Connected child %s to app' % simpleRepr(child))
			self._children.append(child)
		return self

	#def _app_connect2(self, child, setter=None):
	#	# 2024 refactor
	#	# Setter: The method on the child that should be called with context changes.
	#	# If None, we will look for a method named either context_changed or contextChanged
	#	# on the child and use that
	#	if child not in self._children2:
	#		self._log.debug('Connected child %s to app' % simpleRepr(child))
	#		self._children2.append((child, self.message_))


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
		Subscribes a child object to specific properties within the app's context.
		When those properties change, the widget's `propsChanged` method is called with the updated values.

		Parameters:
		- widget: The widget that subscribes to context property changes.
		- keys: A list of properties the widget is interested in.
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
		"""
		Sends a message to an external logging service (like RollBar, or any other service we may support in the future).

		Parameters:
            msg (str): The message to log.
            extra_data (dict, optional): Additional metadata.
            payload_data (dict, optional): Environment or app state data.
            level (str): Log level (e.g., 'info', 'error').
            prefix (str): Optional message prefix.
		"""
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
		Shows given text in a popup label widget when running in gui (not a QmessageBox!),
		or just prints the message text if running commandline.
		"""
		if self._running_gui:
			parent = getattr(self.window, 'header', self.window)
			self.window.showPopup(text, timeout=timeout, parent=parent)
		else:
			print(text)

	def show_error(self, text, dialog_title=''):
		"""
		Shows an error message to the user.  If running in a gui, it will show an error dialog.
		Otherwise, it raises an Exception.
        Args:
            text (str): The error message.
            dialog_title (str): Title for the error dialog.
		"""
		if self._running_gui:
			self.window.showError(title=dialog_title, message=text)
		else:
			raise Exception(text)

	def show_warning(self, text='', dialog_title='', none_gui='warn'):
		"""
		Displays a warning message. Depending on the environment, it will either show
		a Qt warning dialog, print the warning, or raise a RuntimeError.
        Args:
            text (str):
                The warning message.
            dialog_title (str):
                Title for the warning dialog when running in a Qt gui.
            none_gui (str):
                Handling method for non-GUI environments ('warn' to log,
                'raise' to raise an error).
		"""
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
        Save application settings.

        Implementation pending. Consider using JSON, YAML, INI files, or a database
        for storing settings. Evaluate whether each widget should save its own state
        or if the top-level GUI should manage it. Ensure unique identification for each
        widget in the saved settings.

        Raises:
            NotImplementedError:
                Always raised to indicate the method should be implemented.
        """
		raise NotImplementedError('Havent figured this out yet')


