# Mostly duplicate of qclock.app, but trying out a few things here. Will merge when done
import time
import datetime as dt
import qshot
from qshot import loggers

class App(object):
	_log = loggers.getLogger(__name__ + '.QClock')

	def __init__(self, attach_errorlogger='dev' not in __file__, **swallow):
		self._id = (self._name, self._version)
		self._version_str = '%s %s-beta%s' % (self._name, self._version,
											  self._minor_version)

		if attach_errorlogger:
			# Setup logging to RollBar
			from qshot.lib.qdebug import Reporter
			self.reporter = Reporter(project = 'qclock',
									 environment = '%s-b%s' % (self._version, self._minor_version))
			self.reporter.attach_rollbar(raise_exceptions=True)
			self.reporter.report_message('Started app', extra_data={'file': __file__})
		else:
			self.reporter = None

		self.api = Api()
		self.logged_in_user = qshot.startup.LoggedInUser.user
		self.report_message('Started {} {}'.format(*self._id))

		self.context = None
		self._children = []
		self._subscribers = []
		self._previous_context = self.context

	def set_context(self):
		raise Exception('Must be implemented on child class')

	def refresh_context(self, activities=False, tasks=False, qclock_entries=False,
						user_tasks=False, recent_tasks=False):
		raise Exception('Must be implemented on child class')

	def push_context(self):
		"""
		Each time context changes, we iter through all child objects that have
		registered themselves with the app by calling app.connect().
		Any object that has a method named either ``contextChanged`` or
		``context_changed`` are called with the context. It is then up to each
		individual widget to update itself with the relevant data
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
					blocked = child.signalsBlocked()
					child.blockSignals(True)

				# Call the contextChanged/context_changed method
				#try:
				#	func(self.context)
				#except Exception as err:
				#	print('CONTEXT FUCKFAIL: ' + repr(err))
				func(self.context)

				if blocked is not None:
					# Restore signals where applicable
					child.blockSignals(blocked)

		for widget, properties in self._subscribers:
			data = {}
			for prop in properties:
				if (not self._previous_context
					or self.context[prop] is not self._previous_context[prop]):
					data[prop] = self.context[prop]
			if data:
				data['_updated'] = dt.datetime.now()
				widget.propsChanged(data)

	def connect(self, child):
		if child not in self._children:
			self._log.debug('Connected child %s to app' % child)
			self._children.append(child)
		return self

	def subscribe(self, widget, keys):
		if isinstance(keys, basestring):
			keys = [keys]
		self._subscribers.append((widget, keys))

	def message_from_child(self, what_did, *args, **kwargs):
		"""
		Lazy ass alternative to passing signals up from an widget all the
		way up to the app, so that we don't have to chain a million QSignals.
		Haven't decided yet how to do this properly - or if something like this
		ought to be supported in the first place.
		"""
		raise Exception('Must be implemented on child class')

	def report_message(self, msg, extra_data=None, payload_data=None, level='info', prefix=''):
		payload_data = payload_data or {}
		payload_data.update({
			'qclock-version': self._version_str,
			'user': qshot.startup.LoggedInUser.shortname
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
			import qshot.lib.qdebug as qdebug
			qdebug.report_message(**args)


class ActivityApp(App):
	_name = 'ActivityApp'
	_version = 0.1
	_minor_version = 'a'

	def set_context(self):
		tm = time.time()
		projects = self.api.get_projects()
		self.context = Context(projects, [], None)
		msg = (u'Set Context `{}` in {:.1f} seconds'
			   .format(self.context, time.time()-tm))
		self._log.info(msg)
		print(msg)
		self.push_context()

	def refresh_context(self, refresh_projects=False, refresh_activities=False,
						projects = None, activities = None,
						active_project=None, active_activity=None):
		self._previous_context = self.context
		if refresh_activities:
			assert active_project
			activities = self.api.get_activities(project_id=active_project['id'])
		if refresh_projects:
			projects = self.api.get_projects()

		self._previous_context = self.context
		current_context = self.context
		self.context = Context(
			projects        = projects        or current_context.projects,
			activities      = activities      or current_context.activities,
			active_project  = active_project  or current_context.active_project,
			active_activity = active_activity or current_context.active_activity
		)
		self.push_context()
		return self.context

	def message_from_child(self, what_did, args):
		if what_did=='item_clicked' and args['what'] == 'projects':
			self.refresh_context(active_project=args['value'],
								 refresh_activities=True)

		elif what_did=='item_clicked' and args['what'] == 'activities':
			self.refresh_context(active_activity=args['value'])

		elif what_did=='refresh_projectlist':
			self.refresh_context(refresh_projects=True)

		elif what_did=='add_activity':
			self.add_activity(data['activity'])

		else:
			raise RuntimeError('No idea what to do about this')

	def add_activity(self, activity):
		"""Create row for given activity in qa_hours table on current user/month

		TODO:

		* Assert that current user is allowed to add use given activity.
		  I don't think this supported in Qore, so we'll need to roll our own.
		* Assert that activity isn't locked
		"""
		raise NotImplementedError('add_activity')




class Api(object):
	def fm_query(self, querystr):
		from qshot.apps.qclock.api.filemaker import execute_fm_query
		return execute_fm_query(querystr)

	def get_projects(self, state='active'):
		from qshot.apps.qclock.api.filemaker import execute_fm_query
		querystr = "SELECT * FROM qa_projects"
		if state:
			querystr += " WHERE state='%s'" % state
		return execute_fm_query(querystr)

	def get_activities(self, project_id, active_only=False):
		activities = self.fm_query('SELECT * from qa_activities'
								   ' WHERE project_id=%i'
								   ' ORDER BY name'
								   % project_id)
		return activities


class Context(qshot.sdict):
	def __init__(self, projects, activities, active_project=None, active_activity=None):
		#self._context_created = dt.datetime.now()
		self.projects = projects or []
		self.activities = activities or []
		self.active_project = active_project
		self.active_activity = active_activity

	def __str__(self):
		text = u'Context (%i projects, %i activities)' % (len(self.projects),
		                                                  len(self.activities))
		return text

	def __repr__(self):
		return u'<%s at %s>' % (self.__str__(), hex(int(id(self))))



def get_app(widget, require_app=True):
	i = 0
	while 1:
		i += 1
		app = getattr(widget, 'app', None)
		if app:
			break
		widget = widget.parent()
		if widget is None:
			break
		if i==100:
			break
	if not app and require_app:
		raise RuntimeError('Could not get app from parent')
	isinstance(app, App)
	return app