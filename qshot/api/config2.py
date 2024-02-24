from __future__ import print_function, absolute_import
__all__ = ['Config2', 'Configs']

import os, time
import qshot
import qshot.sql.model as m
import qshot.config as CONFIG
from . import db

# General and project specific conigs are implemented in a number of ways.
# This is an attempt at refactoring configs that are stored in the database
# Still thinking about this, so it's pretty rough and not production ready

if qshot._NAVIGATION_HELPER:
	# here are most of the config modules spread out trough qshot:
	from qshot.api.config import Config2            # type: ignore # noqa
	from qshot.api.project import ProjectConfig     # type: ignore # noqa  # Uses old db Config table
	from qshot.api.project import ProjectProperties # type: ignore # noqa  # Just parses text column in Project table
	import qshot.config.dbconfig                    # type: ignore # noqa
	import qshot.config.projects                    # type: ignore # noqa

class DbConfigs(object):
	def __init__(self, ids=None):
		self.all = {}
		self.projects = {}
		self.config = {}
		self.qshot = {}

		tm = time.time()
		result = db.execute_query("SELECT * FROM Config2 WHERE retired=0",
		                          query_name = 'q::api.config.Config #98788')
		for res in result:
			self._cast_datatype(res)
		self.all = result

	def __getitem__(self, code):
		return getattr(self, code)

	def keys(self):
		return sorted(self.config.keys())

	def add(self, code, value, datatype='str', category='', project=None):
		args = locals().copy()
		del(args['self'])
		import qshot.sql.model as m
		conf = m.Config(**args)
		conf.add_to_session()
		conf.commit()
		return conf.extract()

	#@classmethod
	def get(self, *args, **kwargs):
		"""
		The first argument can be either projectname or the config code.
		If projectname is given, then the second argument must be the code.
		The remaining arguments must be passed as keyword arguments for this to work. """
		default = kwargs.pop('default', qshot.NULL)
		value_only = kwargs.pop('value_only', True)
		if kwargs:
			raise qshot.ArgumentError('Unknown args: %s' % kwargs)

		if not args:
			raise qshot.ArgumentError('Whaddaya want')
		if len(args)>2:
			raise qshot.ArgumentError('Only the first two arguments can be passed'
										  ' as positional arguments. Use keyword'
										  ' arguments for the rest')

		# When user only passes ONE positional argument, we assume that is the code.
		# When passing TWO, we assume first is project, and seconds is code
		if len(args)==1:
			code = args[0]
			projectname = None
		else:
			projectname = args[0]
			code = args[1]

			from qshot.config import projects
			if code == 'project_statuses':
				return [x['code'] for x in projects.project_statuses()]
			if code == 'project_types':
				return [x['code'] for x in projects.project_types()]

			if code == 'project_techniques':
				return [x['code'] for x in projects.techniques()]
			if code == 'asset_types':
				return ('Char,Prop,Set').split(',')

		value = qshot.NULL
		#defaults = self.projects.get('-default', {})
		if projectname:
			"""
			# Really not sure how to handle this yet
			# Do we have none-project and project specific completely separate?
			# Blablabla
			if projectname not in self.projects:
				if default:
					value = default
				else:
					raise KeyError("No config entries for project '%s'" % projectname)
			else:
				value = self.projects[projectname].get(code, default)
			"""
			value = self.projects.get(projectname, {}).get(code, qshot.NULL)
			#if value is qshot.NULL:
			#	value = self.config.get(code, default)
		if value is qshot.NULL:
			value = self.config.get(code, qshot.NULL)
		#elif code in defaults:
		#	value = self.projects['-default'].get(code)
		#else:
		#	if default is not qshot.NULL:
		#		return default

		if value==qshot.NULL:
			if default != qshot.NULL:
				value = default
			else:
				raise KeyError(code)

		if value_only:
			if value == default:
				return value
			else:
				return value['value']
		return value

	#@classmethod
	def get_all(self, code, value_only=True):
		entries = {}
		for entry in self.all:
			if code==entry['code']:
				if entry['projectname']:
					entries[entry['projectname']] = [entry, entry['value']][value_only]
				else:
					entries['default'] = [entry, entry['value']][value_only]
		return entries

	def get_projects_with(self, code, value=qshot.NULL):
		found = []
		for projectname, configs in self.projects.items():
			if code in configs.keys():
				if value is qshot.NULL:
					found.append(projectname)
				elif configs[code]['value'] == value:
					found.append(projectname)
		return found

	##def get_userprefs(self, username='', values_only=False):
	##	import os
	##	import qshot
	##	username = username or qshot.LoggedInUser._USERNAME
	##	if username=='joju':
	##		username = 'jo'
    ##
	##	# first fill defaults
	##	prefs = dict((x['code'],x) for x in self.all
	##	             if x['type']=='user' and not x['username'])
    ##
	##	# add user specific settings
	##	prefs.update((x['code'],x) for x in self.all
	##	             if x['type']=='user' and x['username']==username)
    ##
	##	if values_only:
	##		return map(self._cast_datatype, [x['code'] for x in prefs])

	def _cast_datatype(self, res):
		if res['datatype'] == 'int':
			res['value'] = int(res['value'])
		if res['datatype'] == 'bool':
			res['value'] = res['value'] == '1'
		if res['datatype'] == 'list':
			res['value'] = res['value'].split(',')
			for i, v in enumerate(res['value']):
				if all([x.isdigit() for x in v]):
					res['value'][i] = int(v)
				elif all([x in ('0','1','2','3','4','5','6','7','8','9','0','.') for x in v]):
					res['value'][i] = float(v)
				elif v=='True':
					res['value'][i] = True
				elif v=='False':
					res['value'][i] = False
				elif v=='None':
					res['value'][i] = None

		pname = res['projectname']# or 'no_project'
		if pname:
			self.projects.setdefault(pname, {})
			self.projects[pname][res['code']] = res
		else:
			self.config[res['code']] = res