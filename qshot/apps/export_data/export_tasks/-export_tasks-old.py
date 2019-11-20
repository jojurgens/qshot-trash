# -*- coding: cp1252-*-
# (cp1252 works better with Excel/MsProject)

# Observe PEP-8 - mostly. All the ususal stuff applies, except...
#
# * Tabs, not spaces - UNLESS spaces are already in use in that particular
#   python script (try to avoid chaning between the two, it messes up Git Blame)
# * Turn on `strip trailing white space` in Wing preferences
# * Be careful not to accidentally change existing files between LF and CRLF -
#   it messes up Git Blame.
# * lower_case function_names - UNLESS working with apis that use camelCase
#   (Qt, Maya, Nuke, etc)
# * Single hashes for comments
##  Double hashes when commenting out the code.
# Feel free to swear a lot

if __name__=='__main__':
	# Add current qshot folder to sys.path
	import os, sys, imp; x = os.path.dirname(__file__)
	while os.path.basename(x) != 'qshot': x = os.path.dirname(x)
	imp.load_module('startup', *imp.find_module('startup', [x])).startup()
	del(x, os, sys, imp)

import sqlalchemy
import sqlalchemy.orm as orm
from qshot.sql.model import Task
from qshot.sql.helpers import print_query
from qshot.sql.schema import SCHEMA
import writers

# -----------------------------------------------------------------------------
# Setup logging
import qshot.loggers2 as loggers
loggers.QSHOT_LOGGER.setLevel(loggers.NAG2)
_LOGNAME = loggers.getLogName(__file__)
MAIN_LOGGER = loggers.getLogger(loggers.getLogName(__file__))
LOG = loggers.getLogger(_LOGNAME)

# Enable logging over TCP socket. To see the funky Qt logging gui, run
# C:\qvisten_pipeline\qshit-dev\external\logview\MAIN.pyw
loggers.addSocketHandler(loggers.QSHOT_LOGGER)
# -----------------------------------------------------------------------------

IGNORE_STEPS = ('mockup', 'sculpt', 'editorial', 'animatic')

class QshotDumpTasks(object):
	# The following list provides mapping between database column names,
	# gui friendly names and the specific names currently used in Microsoft Project.
	# When exporting to Google Sheets/Excel, the `Pretty` names should probably be fine
	_columns = [
	    # qshot              Pretty             Ms Project
	    ('code',             'Name',           'Name'             ),
	    ('id',               'Task id',        'qs Task id'       ),
	    ('link_type',        'Entity type',    'qs Entity type'   ),
	    ('asset_type',       'Asset type',     'qs Asset type'    ),
	    ('link_id',          'Entity id',      'qs Entity id'     ),
	    ('link_name',        'Entity',         'qs Entity'        ),
	    ('step',             'Step',           'qs Step'          ),
	    ('status',           'Status',         'qs Status'        ),
	    ('assignees',        'Assignees',      'ResourceNames'    ),
	    ('assignee_ids',     'Assignee ids',   'qs User id'       ),
	    ('bid_days',         'Bid Days',       'qs Bid Days'      ),
	    ('days_adjust',      'Days Adjust',    'qs Days Adjust'   ),
	    ('worked',           'Days Worked',    'qs Days Worked'   ),
	    ('remaining',        'Days Remaining', 'qs Days Remaining')]

	def __init__(self, link_type, projectname, entity_ids=None, use_sqalchemy=True):
		LOG.info("QshotDumpTasks('%s', '%s'" % (link_type, projectname))
		if link_type != 'Asset':
			# Arrrgggh, figuring out how to push shot and sequence data to
			# Google is a bit more complex than assets.
			raise NotImplementedError(link_type)

		self.link_type, self.projectname, self.entity_ids \
		    = (link_type, projectname, entity_ids)

		if self.link_type=='Asset':
			self.columns = self._columns
		else:
			# Columns for shot tasks are the same, except for the asset_type column
			self.columns = self._columns[:]
			self.columns.pop(self.columns.index(('asset_type', 'Asset type', 'qs Asset type')))

		self.writers = {}
		self.rows = None
		self.tasks = None
		self._use_sqalchemy = use_sqalchemy

	def fetch(self, limit=None, offset=None, **filters):
		if self._use_sqalchemy:
			self.tasks = self._fetch_sqlalchemy(limit, offset, **filters)
		else:
			self.tasks = self._fetch_api(**filters)
		return self.tasks

	def _fetch_sqlalchemy(self, limit=None, offset=None, **filters):
		# Construct the SqlAlchemy query. `Task.query` is a helper method that
		# does the same as calling `Task.session.query(Task)`. It takes several
		# arguments - order_by, limit, offset, joinedload, etc. For more advanced
		# operations, use the methods available on the `sqlalchemy.orm.Query` object
		# that is returned. (https://docs.sqlalchemy.org/en/latest/orm/query.html#the-query-object)
		#
		# By default, retired records are excluded, but we neeed them as well in
		# case we want to get rid of entries in Google/Excel for tasks that have
		# been retired in Qshot
		LOG.debug('')
		query = Task.query(order_by='code', include_retired=True)

		# Add filters to the query. Make sure you cast the result to a new object
		# (or replace the existing query instance) - the original one remains unchanged
		query = query.filter_by(projectname = self.projectname,
		                        link_type = self.link_type,
		                        **filters)
		if self.entity_ids:
			# Note the difference between `filter_by()` above, which takes normal
			# keyword arguments, and `filter()` here, which takes SqlAlchemy
			# expressions as positional arguments. We need to use the latter when
			# we want to construct more complex causes, such as `foo IN [1, 2, 3]`
			column = getattr(Task, self.link_type+'_id')
			query = query.filter(table.id.in_(self.entity_ids))

		if IGNORE_STEPS:
			# We have a few task steps that the production managers arent't
			# interested in. Should probably make a config for that somewhere
			query.filter(Task.step.notin_(IGNORE_STEPS))

		# Fetch tasks, since we need to eagerload linked users. Maybe that can be done
		# when eagerloading tasks on Shot/Asset?
		# Node.children.property.strategy.join_depth or something like that

		# Eager-load linked users - and assets or shots (depending on what
		# `Task.link_type` is set to). This will construct a single big query
		# that fetches everything in one go. Doing this *may* be quite slow, but
		# it's the easiest way of getting everything we need.
		# Maybe it can be done when eagerloading tasks on Shot/Asset?
		# Node.children.property.strategy.join_depth or something like that
		##taskquery = Task.query(joinedload=['users', link_type.lower()], precommit=False)\
        ##                .filter(Task.link_type==link_type,
        ##                        Task.projectname==self.projectname)

		query = query.options(orm.joinedload(Task.asset))
		query = query.options(orm.joinedload(Task.users))

		# Apply limit and offset to the query if it's been specified.
		if limit:
			query = query.limit(limit)
		if offset:
			query = query.offset(offset)

		# Way to go, Idaho! Now fetch the tasks from the db
		tasks = query.all()
		return tasks

	def _fetch_api(self, **kwargs):
		"""
		Pretty much the same as ``fetch()``, but uses Qshot's api rather than
		SqlAlchemy. ``limit`` and ``offset`` arguments not supported.
		"""
		raise NotImplementedError('This only works in entity-refactor branch')
		LOG.debug('')
		from qshot.api import find
		filters = [['projectname', 'is', self.projectname],
		           ['link_type', 'is', self.link_type]]

		for k, v in kwargs.items():
			filters.append([k, 'is', v])

		if self.entity_ids:
			filters.append(['asset_id', 'is_not', self.entity_ids])

		if IGNORE_STEPS:
			filters.append(['step', 'is_not', IGNORE_STEPS])

		tasks = find('Task', filters, include_retired=True)

		# `joinedload` argument not implemented yet, but this achieves the same:
		tasks.users
		tasks.assets
		return tasks

	def extract_data(self, tasks=None, **filters):
		LOG.debug('')
		if tasks is None:
			if self.tasks:
				tasks = self.tasks
			else:
				tasks = self.fetch(**filters)

		rows = []
		column_names = [x[0] for x in self.columns]

		for t in sorted(tasks, key=lambda t: t.code.lower()):
			if t.status=='omt':
				# Not quite sure how to handle omitted tasks. An omitted task is
				# not meant to be worked on, and by default, the production
				# managers prefer to leave them out of any Google/Excel sheets -
				# so if the task doesn't exist in the sheet, don't create it.
				# However, there are lots of cases where the task does exist in
				# the sheet with a different status, as it has just been set to
				# Omit in Qshot. In those cases the task needs to be changed in
				# the sheet as well, so we do need to include them
				pass

			data = {}
			schema = SCHEMA['Task']
			for col in ['id', 'step', 'status', 'code', 'bid_days', 'days_adjust',
			            'worked', 'remaining']:
				v = t[col]
				if v is None:
					# Set default values on columns that are NULL in the database.
					# Perhaps we should set int/float columns to empty strings
					# in the sheet to '' as well - empty columns are easier on
					# the eye than lots and lots of cells with value 10
					if schema[col]['type'] in ('Integer', 'Float'):
						v = 0
					else:
						v = ''
				elif schema[col]['type']=='Float':
					# Eehhrrm, MsProject at least needs floats to have ',' as
					# decimal points when parsing a csv. Probably Excel as
					# well - no idea about how this works with Google apis.
					# Leave a comment in this spot when you've figured it out!
					# Benjamin says: Google requires ".", but we do it in export_gspread.
					# Refactor required for a sane fix (putting formatting into the writers)
					v = str(v).replace('.',',')
				data[col] = v

			if t.users:
				# There's quite a bunch of ways that names are stored in the
				# database. `shortname` is what the users see in Qshot, but
				# usually the most correct one is `ms_project_name`, which matches
				# the full user name in Active Directory. I don't really remember,
				# so feel free to ask
				#
				# While Task.users <-> User.tasks is an m2m relationship, we only
				# support one user assigned to each task on shots and assets,
				# so using the first member of the list is completely safe
				data['assignees'] = (t.users[0].ms_project_name or t.users[0].shortname)
				data['assignee_ids'] = t.users[0].id
			else:
				data['assignees'] = ''
				data['assignee_ids'] = ''

			if self.link_type=='Asset':
				data['asset_type'] = t.asset.type
			else:
				# shots/sequences not implemented here yet
				LKGLIGKHGKHGLHGKHGKHGKHGKHG(KKJKJKJKJKJKKJK='(*(*(*(*(*')

			data['link_id'] = t.asset_id  # shots/seqs not implemented here yet
			data['link_name'] = t.asset.code
			data['link_type'] = t.link_type
			rows.append(data)
		return rows

	def print_(self):
		self.table().print_()

	def table(self):
		if 'table' not in self.writers:
			rows = self.rows or self.extract_data()
			w = writers.TableWriter(self.projectname, self.link_type,
			                        self.columns, rows)
			self.writers['table'] = w
		else:
			w = self.writers['table']
		isinstance(w, writers.TableWriter) # Wing Ide helper
		return w

	def save_csv(self, folderpath='', filename='', append_date=False, msproject=False):
		if 'csv' not in self.writers:
			rows = self.rows or self.extract_data()
			w = writers.CsvWriter(self.projectname, self.link_type,
			                      self.columns, rows, msproject=msproject)
			self.writers['csv'] = w
		else:
			w = self.writers['csv']
		isinstance(w, writers.CsvWriter) # Wing Ide helper
		w.save(folderpath, filename, append_date)
		return w

	def save_excel(self, path=''):
		"""Saves data as an Excel file"""
		if 'excel' not in self.writers:
			rows = self.rows or self.extract_data()
			w = writers.ExcelWriter(self.projectname, self.link_type, self.columns, rows)
			self.writers['table'] = w
		else:
			w = self.writers['table']
		isinstance(w, writers.ExcelWriter) # Wing Ide helper
		w.save()
		return w

	def sync_to_google(self):
		print('Benjamin gonna work his magic here')

if __name__=="__main__":
	dump = QshotDumpTasks('Asset', 'sabeltann')
	dump.print_()
	dump.save_excel()
	dump.save_csv()
	dump.sync_to_google()