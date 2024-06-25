"""
Connect to Deadline's MongoDB database and perform various operations on it.

## Classes

- `SortedDict`: A subclass of `OrderedDict` that sorts its keys.
- `Job`: Represents a job in the Deadline system. Inherits from `SortedDict`.
- `Props`: Represents the properties of a Deadline job. Inherits from `SortedDict`.

## Functions

- `mongo_connect()`: Connects to the MongoDB database and initializes global variables.
- `deadline_connect()`: Connects to the Deadline server.
- `find_jobs()`: Queries the Deadline MongoDB database directly, bypassing the limitaions of Deadline's API.

## Usage

```python
jobs = find_jobs(user='jo.jurgens')
for j in jobs:
    jprops = j.Props
    if isinstance(jprops.Ex7, int):
        print(j._id, jprops.Name, jprops.Ex6, type(jprops.Ex6))
```

* The Job class has a save method that saves the job back to the Deadline API.
  This is necessary because injecting values directly into MongoDB can cause issues with Deadline.

* The find_jobs function supports all MongoDB filters and is equivalent to using pymongo's find method.

"""

__all__ = ['mongo_connect', 'find_jobs']

import sys
import datetime as dt
from collections import OrderedDict
import logging

if 'qshot' in __file__:
	from qshot.lib import qdead
else:
	import qdead

LOG = logging.getLogger(__name__)
DB = None

_VALIDATE_COLUMNS = False
if _VALIDATE_COLUMNS:
	JOB_COLUMNS = None
	PROPS_COLUMNS = None

def mongo_connect():
	import pymongo
	global DB
	client = pymongo.MongoClient('deadline.qvisten.no', 27100)
	DB = client.deadline10db

	if _VALIDATE_COLUMNS:
		global JOB_COLUMNS, PROPS_COLUMNS
		# Get a random job, so that we can populate JOB_COLUMNS and PROPS_COLUMNS
		if not PROPS_COLUMNS:
			some_job = DB.Jobs.find()[0]
			JOB_COLUMNS = list(some_job.keys())
			JOB_COLUMNS.pop(JOB_COLUMNS.index('Props'))
			PROPS_COLUMNS = list(some_job['Props'].keys())
	return DB

def deadline_connect():
	try:
		import Deadline.DeadlineConnect # type: ignore
	except ImportError:
		sys.path.append(r'\\qfile02\repository\api\python')

	from Deadline.DeadlineConnect import DeadlineCon as Connect # type: ignore
	return Connect('deadline.qvisten.no', 8082)


class SortedDict(OrderedDict):
	def __init__(self, data):
		super(SortedDict, self).__init__(data)
		for k in sorted(data):
			v = data[k]
			if isinstance(v, dict):
				setattr(self, k, SortedDict(v))
			else:
				setattr(self, k, v)

class Job(SortedDict):
	def __init__(self, data):
		super(Job, self).__init__(data)
		self.Props = Props(self.Props)

	def save(self, data, setLastWriteTime=True):
		"""
		We need to save the job back with Deadline API, as injecting values
		directly into MongoDb may completely destroy Deadline. For example,
		setting an int on a column that expects a string on ONE job is enough
		to make Monitor fail for ALL jobs.

		Unfortunately, the api is unable to take a job that has been fetched
		directly from MongoDb, since dates and other things can't be serialized.
		Reverse enginering the whole thing is just too much work, so here we're
		fetching the job AGAIN with Deadline api

		FixMe: Maybe using REST api is more efficient here?
		FixMe: Switch to OpenCue.
		"""
		dead = deadline_connect()
		deadline_api_job = dead.Jobs.GetJob(self._id)
		if 'Props' in data:
			deadline_api_job['Props'].update(data.pop('Props'))
		if data:
			deadline_api_job.update(data)

		result = dead.Jobs.SaveJob(deadline_api_job)

		if result != 'Success':
			# Deadline api doesn't raise exceptions - it just returns
			# the error as a string. Good grief...
			raise RuntimeError(result)
		return deadline_api_job
	_save_job = lambda slf, *x, **xx: slf.save(*x, **xx)

	def __repr__(self):
		address = str(hex(id(self)).upper().replace('X', 'x'))[0:-1]
		try:
			name = str(self.Props.Name)
		except:
			name = '...'
		return ("<Job '%s' (%s) at %s>" % (name, self._id, address))

	if _VALIDATE_COLUMNS:
		def __getattr__(self, key):
			if key.capitalize() in PROPS_COLUMNS:
				return self.Props[key.capitalize()]
			raise AttributeError(key)

	def __getitem__(self, key):
		if key.startswith('Props.'):
			return self.Props[key.replace('Props.', '')]
		else:
			return self.__dict__[key]

class Props(SortedDict):
	def __init__(self, data):
		super(Props, self).__init__(data)
		if 'Env' in data:
			self.env_dict = SortedDict([])
			for k, v in sorted(self.Env):
				self.env_dict[k] = v

_cursor_args = ['allow_disk_use', 'allow_partial_results', 'batch_size', 'collation', 'comment',
                'cursor_type', 'hint', 'limit', 'manipulate', 'max', 'max_scan', 'max_time_ms',
				'min', 'modifiers', 'no_cursor_timeout', 'oplog_replay', 'projection', 'return_key',
				'session', 'show_record_id', 'skip', 'snapshot', 'sort', 'return_key']

def find_jobs(filters=None, projection=None, skip=0, limit=0, sort=None,
              default_sort_by_date=True, as_dict=False, **kwargs):

	"""Query the Deadline MongoDb database directly instead of using
    Deadline's severly limited api. This supports all MongoDb filters, and is
    equivalent to using pymongo's find method - just a little more convenient.

    https://pymongo.readthedocs.io/en/stable/api/pymongo/collection.html#pymongo.collection.Collection.find

    The `filter` argument is a Json dict document that all results
    must match. For example:

        >>> find_jobs({"Props.Name": "My Render Test"})

    - ``projection`` (optional): A list of field names that should be
      returned, instead of returning the whole document. For example
      ``{ '_id': 1, 'Props.Name': 1}``

    - ``skip`` (optional): the number of documents to omit (from
      the start of the result set) when returning the results

    - ``limit`` (optional)`: the maximum number of results to
      return. A limit of 0 (the default) is equivalent to setting no
      limit.

    - ``sort`` (optional): a list of (key, direction) pairs
      specifying the sort order for this query.

    - ``max_time_ms`` (optional): Specifies a time limit for a query
      operation. If the specified time is exceeded, the operation will be
      aborted

   - ``simplify`` (optional): Leave out some data from the returned jobs that one rarely has any use for. Primarily MonTue Wed etc
    - ``kwargs``:  key/value pairs that are compiled to a filters dict.
       For example ``find_jobs(name='My Render Test')`` is equivalent to
      ``find_jobs({"Props.Name": "My Render Test"})``

    See https://pymongo.readthedocs.io/en/stable/api/pymongo/collection.html#pymongo.collection.Collection.find
    for more. Note that all arguments to ``find`` are supported here
    """

    #- ``kwargs``:  key/value pairs that are compiled to a filters dict.
    #   For example ``find_jobs(name='My Render Test')`` is equivalent to
    #  ``find_jobs({"Props.Name": "My Render Test"})``

	##    - ``simplify`` (optional): Leave out some data from the returned jobs
	##             that one rarely has any use for. Primarily MonTue Wed etc

	import pymongo
	if DB is None:
		mongo_connect()

	collection = DB.Jobs
	isinstance(collection, pymongo.collection.Collection)

	filters = filters or {}
	filters.update(kwargs)

	cursor_args = {}
	for k, v in kwargs.items():
		if k in _cursor_args:
			cursor_args[k] = v
		else:
			filters[k] = v

	if sort is None and default_sort_by_date and limit > 0:
		sort = [('Date', -1)]

	query = collection.find(filters, projection=projection,
                            skip=skip, limit=limit, sort=sort, **cursor_args)
	if as_dict:
		return [j for j in query]
	jobs = [Job(j) for j in query]
	return jobs

def _validate_filters(filters):
	# Maybe too much magic
	for k, v in filters.items():
		if k.startswith('$'):
			# MongoDb operator
			filters[k] = v
		else:
			# Allow passing filter keys as lower case, as it just looks so ugly
			# with capitalized arguments
			if k[0] in list('abcdefghijklmnopqrstuvwxyz'):
				k = '.'.join([x.capitalize() for x in k.split('.')])

			# Make sure key is a valid column name, and add Props where needed
			if k in PROPS_COLUMNS:
				parsed_filters['Props.'+k] = v
			elif k in JOB_COLUMNS:
				parsed_filters[k] = v
			elif k in _cursor_args:
				cursor_args[k] = v
			else:
				if k.startswith('Props'):
					parsed_filters[k] = v
				else:
					raise Exception("Unknown column '%s'" % k)


if __name__=='__main__':
	jobs = find_jobs({'Props.User': 'jo.jurgens'})
	for j in jobs:
		jprops = j.Props
		if isinstance(jprops.Ex7, int):
			#j.update({'$set': {'jprops.Ex6', str(jprops.Ex6)}})
			print(j._id, jprops.Name, jprops.Ex6, type(jprops.Ex6))
	jobs