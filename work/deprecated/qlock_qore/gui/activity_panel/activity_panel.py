# Mostly duplicate of qclock.app, but trying out a few things here. Will merge when done
# pyright: reportGeneralTypeIssues=false

from  __future__ import absolute_import
from qshot.qsix import basestring

import time
import datetime as dt
import qshot
from qshot import loggers
from qshot import icons2 as qicons
from qshot.qt import qtawesome
from qshot.apps.qproject.qore_sync.qcock
 import qshot_readers
from qshot.qsix import basestring

def qshot_schema(entity_type):
    from qshot.sql.schema import SCHEMA
    schema = SCHEMA[entity_type.capitalize()]
    for col, entry in schema.copy().items():
        if col=='_thumbnail2':
            continue
        if entry is None:
            schema.pop(col)
        if entry.get('relationship'):
            entry['relationship'].pop('primaryjoin')
            entry['relationship'].pop('_primaryjoin')
            for k, v in entry['relationship'].copy().items():
                if v is None:
                    entry['relationship'].pop(k)
        return schema
qshot_schema('Shot')

try:
    from ...config import constants as const
    from ... import config as qclock_config
except ValueError:
    # This error usually occurs when running app directly, rather than from QClock
    from qshot.apps.qclock_qore.config import constants as const # type: ignore
    import qshot.apps.qclock_qore.config as qclock_config

from qshot.api import execute_query
from qshot.sql.model import Task, Asset
from qshot.sql.helpers import replace_sessions
from qshot.apps.qclock_qore.api.filemaker import execute_fm_query
import qshot.lib.qdebug as qdebug
_LOGNAME = __name__.replace('activity_panel.activity_panel', 'activity_panel')

class App(object):
    # Maybe the name Controller is more fitting than App here. But it's so
    # much quicker to type self.app than self.controller!
    _log = loggers.getLogger(_LOGNAME + '.App')

    def __init__(self,
                     attach_errorlogger = 'dev' not in __file__.lower(),
                                 parent_app = None,
                                 **swallow):
        if swallow:
            qshot.RAISE_HELL('I swallowed')
        self._id = (self._name, self._version)
        self._version_str = '%s %s-beta%s' % (self._name, self._version,
                                                      self._minor_version)

        # One app may be connected to another app. In this case, the ActivityApp
        # is usually connected to the QClock app - though it will work fine in
        # standalone mode. Parent apps do not currently serve any purpose, but
        # may be used for having the top level app managing preference saving on
        # shutdown. Really haven't decidced
        self._parent_app = parent_app # type: qshot.apps.qclock_qore.app.QClock

        if attach_errorlogger:
            # Setup logging to RollBar
            env = '%s-b%s' % (self._version, self._minor_version)
            self.reporter = qdebug.Reporter(project = 'qclock',
                                                        environment = env)
            self.reporter.attach_rollbar(raise_exceptions=True)
            self.reporter.report_message('Started app', extra_data={'file': __file__})
        else:
            self.reporter = None

        self.api = Api()
        self.logged_in_user = qshot.startup.LoggedInUser.user
        self.report_message('Started {} {}'.format(*self._id))

        self.context = None # type: Context
        self.window = None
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
        Each time context changes, we iter through all child objects/widgets that
        have registered themselves with the app by calling ``app.connect()``.
        Any object that has a method named either ``contextChanged`` or
        ``context_changed`` are called with the context. It is then up to each
        individual child object to update itself with the relevant data.

        We then look for child objects that have registered interest in specific
        context data, and push it to them if the data in question has changed.

        Note that whereas connected children receive all context changes, and
        need to decide on their own what to do with it, objects that subscribe
        to specific data, only receive it if the value has changed.
        """
        self._log.debug('Push context `%s`' % self.context)
        for child in self._children:
            func = getattr(child, 'contextChanged', getattr(child, 'context_changed', None))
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
                func(self.context)

                if blocked is not None:
                    # Restore signals where applicable
                    child.blockSignals(blocked)
        self._push_to_subscribers()

    def _push_to_subscribers(self):
        for child, properties in self._subscribers:
            if not properties:
                continue
            data = {}
            blocked = None
            for prop in properties:
                if (not self._previous_context
                                    or self.context[prop] != self._previous_context[prop]):
                    data[prop] = self.context[prop]
            if data:
                if hasattr(child, 'blockSignals'):
                    blocked = child.signalsBlocked()
                    child.blockSignals(True)

                data['_pushed'] = dt.datetime.now()
                child.propsChanged(data)

                if blocked is not None:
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
    _app_connect = lambda slf, *x: slf.connect(*x)

    def subscribe(self, widget, keys):
        if isinstance(keys, basestring):
            keys = [keys]
        self._subscribers.append((widget, keys))

    def message_from_child(self, what_did, *args, **kwargs):
        """
        Lazy ass alternative to passing signals from an widget all the way
        up to the app, so that we don't have to chain a million QSignals.
        Haven't decided yet how to do this properly - or if something like this
        ought to be supported in the first place. This method name is just temp.
        """
        raise Exception('Must be implemented on child class')

    def report_message(self, msg, extra_data=None, payload_data=None,
                           level='info', prefix=''):
        """Send data to RollBar - or any other service we may support in the future."""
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
            qdebug.report_message(**args)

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


class ActivityApp(App):
    _name = 'ActivityApp'
    _version = 0.1
    _minor_version = 'a'
    _log = loggers.getLogger(_LOGNAME + '.ActivityApp')

    def set_context(self):
        tm = time.time()
        projects = self.api.get_projects()
        self.context = Context(projects, [], None)
        msg = (u'Set Context `{}` in {:.1f} seconds'
                       .format(self.context, time.time()-tm))
        self._log.info(msg)
        self.push_context()

    def refresh_context(self, refresh_projects=False, refresh_activities=False,
                            refresh_tasks=False, projects=None, activities=None,
                                                tasks=None, active_project=None, active_activity=None,
                                                active_tasks=None, clear_tasks=False):
        """Update or refetch data for an existing context. """
        self._log.debug('App refreshing context...')
        self._previous_context = self.context
        curr_ctx = self.context.copy()

        if refresh_projects:
            self._log.debug('Context: Refresh projects')
            active_project = curr_ctx.active_project
            projects = self.api.get_projects()

        if active_project and active_project != curr_ctx.active_project:
            # Project has changed, so clear the data that belonged to
            # previously selected project
            self._log.debug('Context: active_project has changed - clear context data for previous project')
            curr_ctx.activities, curr_ctx.tasks = [], []
            curr_ctx.active_activity, curr_ctx.active_tasks = None, None

        if refresh_activities:
            # When the user clicks a project in the ProjectList widget in the gui,
            # it calls `app.message_from_child()` with the selected project.
            # That method calls `refresh_context()` with `active_project` set to
            # the project that was selected in gui, and `refresh_activities=True`.
            # We then fetch the activities that belong to that project

            # FixMe: Try to preserve Activity selection when jumping between
            # projects. If project1 and project2 both have an activity named 'foo',
            # it should remain selected in the ActivityList. Makes life easier for
            # the user
            self._log.debug('context: Refresh activities')
            curr_ctx.activities, curr_ctx.tasks = [], []
            curr_ctx.active_tasks, curr_ctx.active_activity = None, None
            assert active_project
            activities = self.api.get_activities(project = active_project,
                                                             week = self._parent_app.context.week,
                                                                                                 user = self._parent_app.context.user)
            self._log.debug('context: Fetched %i activities' % len(activities))

        if refresh_tasks:
            # FixMe: When switching between activities, maybe we should try to
            # preserve which asset/seq is selected in the task panel, so that if
            # we're on the `char:model `activity and the `bobby_model` task is
            # selected, when we then jump to `char:rig`, the corresponding `bobby_rig`
            # task is selected if available
            self._log.debug('context: Refresh tasks')
            curr_ctx.tasks = []
            tasks = self.api.get_tasks(active_project  or curr_ctx.active_project,
                                                   active_activity or curr_ctx.active_activity)
            self._log.debug('context: Fetched %i tasks' % len(tasks))

        args = {}
        for key, passed, previous in (
                    ('projects',        projects       , curr_ctx.projects),
                        ('activities',      activities     , curr_ctx.activities),
                        ('tasks',           tasks          , curr_ctx.tasks),
                        ('active_project',  active_project , curr_ctx.active_project),
                        ('active_activity', active_activity, curr_ctx.active_activity),
                        ('active_tasks',     active_tasks    , curr_ctx.active_tasks)):
            if passed is None:
                args[key] = previous
            else:
                args[key] = passed
        if clear_tasks:
            args['tasks'] = []

        self.context = Context(**args)
        self.push_context()
        return self.context

    def message_from_child(self, what, args):
        """
        Lazy ass alternative to passing signals from an widget all the way
        up to the app, so that we don't have to chain a million QSignals.
        Haven't decided yet how to do this properly - or if something like this
        ought to be supported in the first place.
        """
        msg = ("App received message: '%s'" % what)
        if what==const.ITEM_CLICKED:
            self._log.debug(msg + ' - call refresh_context() to refresh %s' % args['what'])
            if args['what'] == 'projects':
                self.refresh_context(active_project=args['value'],
                                                     refresh_activities=True)
            elif args['what'] == 'activities':
                activity = args['value']
                #if isinstance(activity, list):
                #	# hack
                #	self.refresh_context(activities = [],
                #						 clear_tasks = True)
                #	return
                if isinstance(activity, dict):
                    refresh_tasks = activity['_is_qshot']
                else:
                    refresh_tasks = False

                self.refresh_context(active_activity = activity,
                                                     refresh_tasks = refresh_tasks,
                                                                         clear_tasks = not refresh_tasks)
            elif args['what'] == 'tasks':
                self.refresh_context(active_tasks=args['value'])
            else:
                raise RuntimeError('You must have done something silly')

        elif what==const.REFRESH_PROJECTLIST:
            self._log.debug(msg + ' - call refresh_context()')
            self.refresh_context(refresh_projects=True)

        elif what==const.ADD_ACTIVITY:
            self._log.debug(msg + ' - pass up to parent')
            # kick message upstairs to parent app
            args = {
                            'activity': self.context.active_activity,
                                'task': self.context.active_tasks}

            activity = self.context.active_activity or {}
            if not self.context.active_project:
                self.show_warning('Nothing selected',
                                                  'Please select a project and an activity')
            elif activity.get('_is_qshot') and not self.context.active_tasks:
                self.show_warning('Nothing selected',
                                                  'Please select a Qshot task')
            elif not activity:
                self.show_warning('Nothing selected',
                                                  'Please select an activity')
            else:
                if self._parent_app:
                    self._parent_app.message_from_child(
                                            const.ADD_WEEKVIEW_ACTIVITY,
                                                             {'activity': activity,
                                                              'fm_project': self.context.active_project,
                                                              'tasks': self.context.active_tasks})
                else:
                    raise NotImplementedError('add_activity')

                # FixMe: Not sure there's any point in refreshing activity list
                # after activities have been added and parent QClock gui has
                # updated list of TaskWork entries. Disabling it for now, since
                # it would clear the tasklist.

                # FixMe 2: Some kind of indication in tasklist that task has already been added
                ##self.refresh_context(
                ##	active_project = self.context.active_project,
                ##	refresh_activities = True)

        elif what in (const.ADD_RECENT_TASK,
                              const.ADD_USER_TASK):
            self._log.debug(msg + ' - pass up to parent')
            self._parent_app.message_from_child(what, tasks=args['tasks'])

        elif what==const.COPY_PREVIOUS_WEEK:
            self._log.debug(msg + ' - pass up to parent')
            self._parent_app.message_from_child(what)

        else:
            raise RuntimeError('No idea what to do about this')

    def show_warning(self, title, message):
        if not self.window:
            raise RuntimeError('%s - %s' % (title, message))
        from qshot.qt import QtGui
        QtGui.QMessageBox.warning(self.window, title, message,
                                          QtGui.QMessageBox.Ok)


class Api(object):
    _log = loggers.getLogger(_LOGNAME + '.Api')

    def get_qshot_projects(self):
        qshot_projects = execute_query('SELECT id, fm, code, name, project_type'
                                               ' FROM Project'
                                                                           ' WHERE fm IS NOT NULL '
                                                                           '   AND retired = 0')
        return qshot_projects

    def get_projects(self, state='active'):
        querystr = "SELECT * FROM qa_projects"
        if state:
            querystr += " WHERE state='%s'" % state
        querystr += ' ORDER BY name'
        fm_projects = execute_fm_query(querystr)
        qs_projects = self.get_qshot_projects()
        qs_projects = {x['fm']: x for x in qs_projects}

        # Do some hacky updates
        for fmpr in fm_projects:
            qs_project = qs_projects.get(fmpr['id'])
            if qs_project:
                fmpr['_is_qshot'] = True
                fmpr['_qshot_project'] = qs_project
            else:
                fmpr['_is_qshot'] = False
                fmpr['_qshot_project'] = None
            fmpr['_is_active'] = fmpr['state'] = 'Active'
            fmpr['icon'] = self._get_project_icon(fmpr)
        return fm_projects

    def _get_project_icon(self, project):
        if project['_qshot_project']:
            return qshot.api.project.guess_project_icon(project['_qshot_project'])
        else:
            return qshot.api.project.guess_project_icon(project['name'])

    def get_activities(self, project, active_only=False, week=None, user=None):
        self._log.debug('Fetch activities for project {code} ({id})'.format(**project))
        activities = execute_fm_query('SELECT * from qa_activities'
                                              ' WHERE project_id=%i'
                                                                          ' ORDER BY name'
                                                                          % project['id'])

        if user:
            # Figuring out which week/month needs more work
            # Bug: it's considering the whole month, not just current week
            now = dt.datetime.now()
            existing_activities_on_qa_hours = \
                            execute_fm_query('SELECT sheet_activity_id from qa_hours'
                                         ' WHERE sheet_year={year} AND sheet_month={month}'
                                                         '   AND sheet_employee_id={user_fm}'
                                                         .format(year = now.year,
                                                                 month = now.month,
                                                                         user_fm = user['fm']))
            existing_activities_on_qa_hours = [x['sheet_activity_id']
                                                           for x in existing_activities_on_qa_hours]
        else:
            existing_activities_on_qa_hours = []

        # Do some hacky updates - add icons and take care of sorting Qshot steps
        from qshot.config.tasks.step import STEPS3
        activity_dict = {}
        ##print('\n'.join([u'{qs_entity_type}/{qs_step}/{qs_asset_type} - {label}'.format(**ac) for ac in activities]))
        for ac in activities:
            update = {}
            update['_is_qshot']  = all([ac['qs_entity_type'], ac['qs_step']])
            update['_is_active'] = not ac['ended_task'] # fixme: also use starting_date?
            update['_is_added'] = ac['id'] in existing_activities_on_qa_hours

            if update['_is_qshot']:
                if ac['qs_entity_type'].lower()=='sequence':
                    update['listwidget_group'] = 'sequence'
                else:
                    update['listwidget_group'] = 'asset'
                step = STEPS3._all.get(ac['qs_step'])
                if step:
                    key = (ac['qs_entity_type'],
                                               (ac['qs_asset_type'] or ''),
                                                   step.weight, step.code)
                else:
                    key = ('zzz', ac['qs_step'])
            else:
                key = ('zzz', ac['label'])
                update['listwidget_group'] = 'qore'

            update['icon'] = self._get_activity_type_icon(ac)
            ac.update(update)
            activity_dict[key] = ac

        activities_sorted = [activity_dict[key] for key in sorted(activity_dict)]
        return activities_sorted

    def _get_activity_type_icon(self, ac):
        qshot_entity_type = (ac['qs_entity_type'] or '').lower()
        if qshot_entity_type.lower()=='asset':
            asset_type = (ac['qs_asset_type'] or '').lower()
            if asset_type == 'char':
                return qicons.qshot.action_pose
            elif asset_type=='set':
                return qtawesome.icon('ph.house', color='white', opacity=0.7)
            return qicons.shotgun.Asset
        elif qshot_entity_type.lower()=='sequence':
            return qicons.shotgun.Shot
        else:
            return qicons.shotgun.Task

    def get_tasks(self, project, activity):
        # ToDo:
        #  Optimize this query
        #  Filter by assigned user, status etc
        #  Maybe cache results.
        #  Throw away SqlAlchemy objects, and only use the required data
        tm  = time.time()
        replace_sessions()
        link_type = activity['qs_entity_type']
        query = Task.query(joined_load = [link_type.lower()])\
                    .filter(Task.project_id == project['_qshot_project']['id'],
                                                Task.link_type == link_type,
                                                        Task.status != 'omt',
                                                        Task.step == activity['qs_step'])\
                                        .order_by(Task.code)

        assert qclock_config.REPLACE_UNKNOWN_ASSET_TYPE
        if str(activity['qs_asset_type']).lower()=='prop':
            # Painful hack that has cost so much pain: All other asset types
            # (vehicles, setdress, etc) count as props
            query = query.join(Task.asset)\
                            .filter(Asset.type.notin_(('char', 'set')))
        elif activity['qs_asset_type']:
            query = query.join(Task.asset)\
                            .filter(Asset.type==activity['qs_asset_type'])

        tasks = query.all()
        data = [t.extract() for t in tasks]
        self._log.debug('taskquery: %i tasks in %s sec' % (len(tasks), time.time()-tm))
        return data

    def get_recent_tasks(self, user_id):
        #self._log.debug(str(user_id))
        return qshot_readers.recent_tasks(user_id,
                                                  query_name='App.api.get_recent_tasks')

    def get_user_tasks(self, user_id):
        #self._log.debug(str(user_id))
        return qshot_readers.user_tasks(user_id, query_name='App.api.get_user_tasks')

class Context(qshot.sdict):
    _log = loggers.getLogger(_LOGNAME + '.Context')

    def __init__(self, projects, activities, tasks,
                     active_project=None, active_activity=None, active_tasks=None):
        #self._context_created = dt.datetime.now()
        self.projects        = projects or []
        self.activities      = activities or []
        self.tasks           = tasks or []
        self.active_project  = active_project
        self.active_activity = active_activity
        self.active_tasks    = active_tasks or []
        assert isinstance(self.active_tasks, list)
        self._log.debug(str(self))

    def __str__(self):
        text = (u'Context (%i projects, %i activities, %i tasks)'
                        % (len(self.projects), len(self.activities), len(self.tasks)))
        return text

    def __repr__(self):
        return u'<%s at %s>' % (self.__str__(), hex(int(id(self))))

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
    app = None # type: ActivityApp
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

def make_dialog(parent, parent_app, dont_close=False):
    from .gui import ActivityDialog

    app = ActivityApp(parent_app=parent_app)
    dialog = ActivityDialog(parent, app, dont_close=dont_close)
    dialog.resize(650, 500)
    app.window = dialog

    app.set_context()
    dialog._restoreListSelections()
    return dialog