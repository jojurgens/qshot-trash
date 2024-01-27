from __future__ import print_function
import datetime as dt

import _qshot_bootstrap
default_user = _qshot_bootstrap.setup_test_environment()
import qshot
if qshot.__version__.startswith('3'):
	import qshot.sql.model_sqlite as m
else:
	import qshot.sql
	qshot.sql.use_sqlite()
	import qshot.sql.model as m

from qshot import api
from qshot.config.tasks.status import STATUS_WAITING, STATUS_WAITING, STATUS_WORKING
from qshot import loggers
loggers.setLevel('qshot', loggers.NAG2)

class ProcessEvent(object):
	entity_type = ''
	attribute_name = ''
	include_projects = []
	exclude_projects = []

	def __init__(self, event):
		self.log = loggers.getLogger(__name__+'.'+self.__class__.__name__)
		self.log.info('Running %s on event %i' % (self.__class__.__name__, event['id']))
		self.event = event

		entities = api._fnd(self.entity_type, id=int(self.event['entity_id']))
		self.entity = entities[0] if entities else None
		if self.entity:
			self.log.debug('Found entity %s' % self._repr_entity(self.entity))
		else:
			self.log.warn('Could not find entity %s/%s'
			              % (self.event['entity_type'], self.event['entity_id']))

		self.ignore = self._exclude(self.entity)
		if self.ignore:
			self.log.info('Ignoring entity %s' % self._repr_entity(self.entity))

	def _exclude(self, entity):
		if (entity.project_id in self.exclude_projects
		    or entity.projectname in self.exclude_projects):
			return False
		elif (self.include_projects
		      and (entity.project_id in self.exclude_projects
		           or entity.projectname in self.exclude_projects)):
			return False
		return True

	def setattr(self, entity, column, value):
		entity.setattr(column=value)
		activity = 123
		task.commit()
	"""
	def create_logentry(self, text, entity, attribute_name, old_value, new_value, data):
		args = {
		    'entity_type': entity.entity_type,
		    'entity_id': entity.entity_type,
		    'project_id': getattr(entity, 'project_id', None),
		    'event_type': 'auto_update',
		    'old_value': old_value,
		    'new_value': new_value,
		    'meta': unicode(data)
		    }
		entry.add_to_session(commit)"""

	def create_logentry(self, action, reason, entity, data):
		data = {
		    'code': '%s - %s/%s' % (self.__class__.__name__, self.entity,
		                            self.attribute_name),
		    'entity_type': entity.entity_type,
		    'entity_id': entity.entity_type,
		    'project_id': getattr(entity, 'project_id', None),
		    'action': action,
		    'reason': reason,
		    'meta': unicode(data)
		    }
		entry = m.ProcessedEvent(**data)
		entry.add_to_session(commit=True)

	def _repr_entity(self, entity):
		try:
			return "%s('%s', %s)" % (entity['entity_type'], entity['code'], entity['id'])
		except Exception as err:
			self.log.warn(repr(err))
			return "%s(%s)" % (entity['entity_type'], entity['id'])


class VersionNewestFrame(ProcessEvent):
	"""
	Run when the `newest` attr is changed on Versions.
	"""
	entity_type = 'Version'
	attribute_name = 'newest'
	include_projects = ['sabeltann', 'knutsen2']

	def execute(self):
		if self.ignore:
			self.log.warn('Current Version will be ignored')
		if not self.entity:
			self.log.warn('Found no Version with id %s' % self.event['entity_id'])
		elif self.entity.step=='assetsim':
			self.assetsim_updated()

	def assetsim_updated(self):
		"""
		Whenever assetsim version has been updated, we usually want to
		set the cloth task's status to View - as long as the current status
		isn't Omit, Approved or Final
		"""
		self.log.debug('Handling assetsim version %s' % self.entity)

		# Find clothsim task on same shot
		tasks = api._fnd('Task',
		                 shot_id = self.entity['shot_id'],
		                 step='clothsim')
		if tasks:
			task = tasks[0]
			self.log.debug("Found clothsim task: %s\n %s, %s"
			               % (task, task.usernames, task.status))

			if task.status not in ('omt', 'apr', 'fin'):
				# If the current cloth task's status isn't Omit, Approved or Final...
				self.log.info('Set cloth status to View')
				current_status = task.status

				task.setattr(status='view')
				task.commit()

				self.create_logentry(
				    action = "Set status to 'View' on %s" % self._repr_entity(task),
				    reason = ("Newest on %s was updated to %s"
				              % (self._repr_entity(task), self.entity['newest']),
				    data = {'task': task['id'], 'version': self.entity['id']})
		else:
			self.log.warn("Found no clothsim task")




PLUGINS = {
        (VersionNewestFrame.entity_type, VersionNewestFrame.attribute_name): VersionNewestFrame
    }


def test(projectname):
	def _setup_testdata(projectname):
		project = m.Project(code=projectname)

		shots, versions, tasks, events = [], [], [], []
		for i, (date, status) in enumerate([(dt.date(2019, 1, 1), 'fin'),
			                                (dt.date(2019, 1, 2), 'apr'),
			                                (dt.date(2019, 1, 3), 'wtg'),
			                                (dt.date(2019, 1, 4), 'ip')]):
			shots.append(
				m.Shot('s00%i' % i, project=project))
			tasks.append(
				m.Task('s00%i_clothsim',
				       step='clothsim',
				       shot=shots[i],
				       users=[default_user]))
			versions.append(
				m.Version('s00%i_assetsim',
				          step='assetsim', shot=shots[i]))

			versions[-1].add_to_session(commit=True)
			events.append({
			    'id': i,
				'entity_type': 'Version',
				'entity_id': versions[i].id,
				'attribute_name': 'newest'
			})

			versions[i].newest = date
			tasks[i].status = status

		project.add_to_session(True)

	def _do_it(events):
		results = []
		for i, event in enumerate(events):
			ent, attr = event['entity_type'], event['attribute_name']
			if (ent, attr) in PLUGINS:
				# Look for plugin classes that match current activity's
				# entity_type and attribute_name - in this case VersionNewestFrame
				cls = PLUGINS[ent, attr]
				if project.id not in cls.include_projects:
					# Make sure we can run plugin on current SqLite test project
					cls.include_projects.append(project.id)
				processor = cls(event) # instance the plugin
				processor.execute() # run the main method on it
				results.append(processor)
		return results
	#if expext_result[i]['event']:
		#shibang = m.ProcessedEvent.query().all()[-1]
		#shibang

	events = _setup_testdata('MyMovie')
	results = _do_it(events)
	expext_result = [
        {'task_status': 'fin', 'event': None},
        {'task_status': 'apr', 'event': None},
        {'task_status': 'view', 'event': 1},
        {'task_status': 'view', 'event': 1}]
	results



test()

#if __name__=='__main__':
	##EVENTS = """"
	##id"    "created_at"    "user"    "description"    "event_type"    "entity_type"    "entity_name"    "attribute_name"    "old_value"    "new_value"    "created_by"    "meta"    "entity_id"    "projectname"    "from_shotgun"    "attribute_id"    "project_id"    "table_id"
	##"18635388"    "2019-02-08 12:36:42"    "Carl"    "Carl changed 'newest' on Version 's001_clothsim' from None to 2019-02-08 12:36:20.000004"    "update"    "Version"    "q144.0_s005.0-animatic3.5-v002"    "newest"    ""    "2019-02-08 12:36:20"    ""    "{'new_value': datetime.datetime(2019, 2, 8, 12, 36, 20, 4), 'old_value': None}"    "108764"    "sabeltann"    ""    ""    "1003"    "21"
	##"18635330"    "2019-02-08 12:36:42"    "Carl"    "Carl changed 'newest' on Version 'q144.0_s001.0-animatic3.5-v002' from None to 2019-02-08 12:36:20.000004"    "update"    "Version"    "q144.0_s001.0-animatic3.5-v002"    "newest"    ""    "2019-02-08 12:36:20"    ""    "{'new_value': datetime.datetime(2019, 2, 8, 12, 36, 20, 4), 'old_value': None}"    "108761"    "sabeltann"    ""    ""    "1003"    "21"
	##"17779094"    "2018-12-10 14:17:06"    "kristian.karijord"    "kristian.karijord changed 'newest' on Version 'sabeltann/q063.0_s013.0-assetsim-hair-v001' from None to 2018-12-10 00:03:32"    "update"    "Version"    "q063.0_s013.0-assetsim-hair-v001"    "newest"    ""    "2018-12-10 00:03:32"    ""    "{'new_value': datetime.datetime(2018, 12, 10, 0, 3, 32), 'old_value': None}"    "101523"    "sabeltann"    ""    ""    "1003"    "21"
	##"17839286"    "2018-12-15 21:54:37"    "raymond"    "raymond changed 'newest' on Version 'sabeltann/q078.0_s002.0-assetsim-main-v001' from None to 2018-12-15 15:19:32.000005"    "update"    "Version"    "q078.0_s002.0-assetsim-main-v001"    "newest"    ""    "2018-12-15 15:19:32"    ""    "{'new_value': datetime.datetime(2018, 12, 15, 15, 19, 32, 5), 'old_value': None}"    "102019"    "sabeltann"    ""    ""    "1003"    "21"
	##"18009324"    "2019-01-04 15:40:54"    "raymond"    "raymond changed 'newest' on Version 'sabeltann/q100.0_s001.0-assetsim-main-v001' from None to 2019-01-04 15:31:14.000004"    "update"    "Version"    "q100.0_s001.0-assetsim-main-v001"    "newest"    ""    "2019-01-04 15:31:14"    ""    "{'new_value': datetime.datetime(2019, 1, 4, 15, 31, 14, 4), 'old_value': None}"    "102931"    "sabeltann"    ""    ""    "1003"    "21"
	##"18188614"    "2019-01-16 09:13:33"    "kristian.karijord"    "kristian.karijord changed 'newest' on Version 'sabeltann/q100.0_s001.0-assetsim-main-v001' from 2019-01-04 15:31:14 to 2019-01-16 01:38:50.000002"    "update"    "Version"    "q100.0_s001.0-assetsim-main-v001"    "newest"    "2019-01-04 15:31:14"    "2019-01-16 01:38:50"    ""    "{'new_value': datetime.datetime(2019, 1, 16, 1, 38, 50, 2), 'old_value': datetime.datetime(2019, 1, 4, 15, 31, 14)}"    "102931"    "sabeltann"    ""    ""    "1003"    "21"
	##"18210108"    "2019-01-17 08:50:13"    "kristian.karijord"    "kristian.karijord changed 'newest' on Version 'sabeltann/q100.0_s001.0-assetsim-main-v001' from 2019-01-16 01:38:50 to 2019-01-16 18:11:59.000002"    "update"    "Version"    "q100.0_s001.0-assetsim-main-v001"    "newest"    "2019-01-16 01:38:50"    "2019-01-16 18:11:59"    ""    "{'new_value': datetime.datetime(2019, 1, 16, 18, 11, 59, 2), 'old_value': datetime.datetime(2019, 1, 16, 1, 38, 50)}"    "102931"    "sabeltann"    ""    ""    "1003"    "21"

	##"""
	##f = StringIO(EVENTS.strip())
	##reader = csv.reader(f, dialect='BOLS')
	##rows = [row for row in reader]
	##rows = [dict(zip(rows[0], row)) for row in rows[1:]]


	#for row in rows:
		#try:
			#row['meta'] = ev al(row['meta'])
		#except:
			#row['meta'] = None
		#print('\t'.join(row))


	#for row in rows:
		#ent, attr = row['entity_type'], row['attribute_name']
		#if (ent, attr) in PLUGINS:
			#cls = PLUGINS[ent, attr]
			#processor = cls(row)
			#processor.execute()
