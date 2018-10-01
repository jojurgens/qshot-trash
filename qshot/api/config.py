__all__ = ['Config2']

import os, time
import qshot
import db
import _base as api_base
import qshot.sql.model as m
import qshot._config as CONFIG


class Config(object):
	def __init__(self, ids=None):
		self.all = {}
		self.projects = {}
		self.config = {}
		self.qshot = {}

		tm = time.time()
		result = db.execute("SELECT * FROM config WHERE retired=0",
		                    query_name = 'q::api.config.Config #98788')
		#print 'Config Query', round(time.time()-tm, 3)
		for res in result:
			self._do_ding_dong(res)
		self.all = result

##	#self.projects['default'] = self.projects.get(CONFIG.default_projects['default']['code']
##	if not self.projects['default']:
##		self.projects['default'] = self.projects.get(default_project,
##		                                             self.projects.values()[0])

	def __getitem__(self, code):
		return getattr(self, code)

	def keys(self):
		return sorted(self.config.keys())

	def gui(self):
		print (qshot.ROOT+'/entities/config/page/config_page.pyw')
		os.startfile(qshot.ROOT+'/entities/config/page/config_page.pyw')

	def add(self, code, value, datatype='str', category='', project=None):
		args = locals().copy()
		del(args['self'])
		import qshot.sql.model as m
		conf = m.Config(**args)
		conf.add_to_session()
		conf.commit()
		return conf.extract()

	def update(self, entry, **values):
		entry

	def get_default_gonna_refactor(self, code, default=qshot.NULL, value_only=True):
		return self.get('', code, default, value_only)

	#@classmethod
	def get(self, projectname_or_code='', code=None, default=qshot.NULL, value_only=True):
		if projectname_or_code and not code:
			code = projectname_or_code
			projectname = None
		else:
			projectname = projectname_or_code

		if qshot.database_config.sqlite:
			if code == 'project_statuses':
				return 'Pitch,Active,On Hold,Done,Cleanup,Ready to Archive,Archive,Test'.split(',')
			if code == 'project_types':
				return ('Commercial,Design,Feature Film,Illustration,Misc,Music Video,'
				        'Short Film,Promotion,Reversioning,Stills,Tv Series,Web/App').split(',')
			if code == 'project_techniques':
				return '3d,2d Digital,2d hand Drawn,Editorial,Misc,Stop Motion'.split(',')


##		if not projectname \
##		   and code not in self.config \
##		   and code in self.projects['default']:
##			raise qshot.exc.ArgumentError("Must specify project, or 'default' as project name")

		value = qshot.NULL
		if projectname:
			value = self.projects[projectname].get(code, default)
		elif code in self.config:
			value = self.config.get(code)
		else:
			if default is not qshot.NULL:
				return default

		if value==qshot.NULL:
			raise KeyError(code)

		if value_only:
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

	def get_userprefs(self, username='', values_only=False):
		import os
		import qshot
		username = username or qshot.LoggedInUser._USERNAME
		if username=='joju':
			username = 'jo'

		# first fill defaults
		prefs = dict((x['code'],x) for x in self.all
		             if x['type']=='user' and not x['username'])

		# add user specific settings
		prefs.update((x['code'],x) for x in self.all
		             if x['type']=='user' and x['username']==username)

		if values_only:
			return map(self._do_ding_dong, [x['code'] for x in prefs])



	def _do_ding_dong(self, res):
		if 1:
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
##		except Exception as err:
##			print 'ERROR', res, repr(err)
##			res['description'] = 'GODAMN FUCKERROR'

		pname = res['projectname']# or 'no_project'
		if pname:
			self.projects.setdefault(pname, {})
			self.projects[pname][res['code']] = res
		else:
			self.config[res['code']] = res


class Config2(Config):

	def get_default_gonna_refactor(self, code, default=qshot.NULL, value_only=True):
		return self.get('', code, self.HACK, default, value_only)

	#@classmethod
	HACK = object()

	def get_projects_with(self, code, value=qshot.NULL):
		found = []
		# self.projects['elias']['sequence_has_tasks']['value']
		for projectname, configs in self.projects.items():
			if code in configs.keys():
				if value is qshot.NULL:
					found.append(projectname)
				elif configs[code]['value'] == value:
					found.append(projectname)
		return found

	def get(self, projectname_or_code='', code=None,
	        third_argument_hack = HACK,
	        default = qshot.NULL,
	        value_only = True):
		"""
		The first argument can be either projectname or the config code.
		If projectname is given, then the second argument must be the code.
		The remaining arguments must be passed as keyword arguments for this to work. """
		if third_argument_hack is not self.HACK:
			raise qshot.exc.ArgumentError('Only the first two arguments can be passed'
			                          ' as positional arguments. Use keyword'
			                          ' arguments for the rest')
		if projectname_or_code and not code:
			code = projectname_or_code
			projectname = None
		else:
			projectname = projectname_or_code

		if qshot.database_config.sqlite:
			if code == 'project_statuses':
				return 'Pitch,Active,On Hold,Done,Cleanup,Ready to Archive,Archive,Test'.split(',')
			if code == 'project_types':
				return ('Commercial,Design,Feature Film,Illustration,Misc,Music Video,'
				        'Short Film,Promotion,Reversioning,Stills,Tv Series,Web/App').split(',')
			if code == 'asset_types':
				return ('Char,Prop,Set').split(',')
			if code == 'project_techniques':
				return '3d,2d Digital,2d hand Drawn,Editorial,Misc,Stop Motion'.split(',')


##		if not projectname \
##		   and code not in self.config \
##		   and code in self.projects['default']:
##			raise qshot.exc.ArgumentError("Must specify project, or 'default' as project name")

		value = qshot.NULL
		if projectname:
			value = self.projects[projectname].get(code, default)
		elif code in self.config:
			value = self.config.get(code)
		elif code in self.projects['-default']:
			value = self.projects['-default'].get(code)
		else:
			if default is not qshot.NULL:
				return default

		if value==qshot.NULL:
			raise KeyError(code)

		if value_only:
			return value['value']
		return value

if __name__=='__main__':
	pcache = Config()
	pcache.get('rv_play_quicktime_in_rv')
	pcache.get_all('take_tail')
	pcache.get_userprefs('jo')
	print pcache.get(None, 'project_types')
	print pcache.get('project_types')
	print pcache.get('project_techniques')
	pass
##	get_active_projects            = pcache.get_active_projects()
##	get_active_projects2           = pcache.get_active_projects2()
##	get_active_projects_with_tasks = pcache.get_active_projects_with_tasks()
##	solan2a = pcache.get_project('solan2')
##	solan2b  = pcache.get_project(879)
##	solan2c  = pcache.get_project('big_buck_bunny')
##	solan2a