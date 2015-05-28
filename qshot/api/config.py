import os, time
import qshot
import qshot.api.db as db
import qshot.api._base as api_base
import qshot.sql.model as m


class Config(object):
	def __init__(self, ids=None):
		self.projects = {}
		self.all = {}
		self.config = {}
		tm = time.time()
		result = db.execute("SELECT * FROM config WHERE retired=0",
		                    print_timing=True,
		                    caller='Config')
		#print 'Config Query', round(time.time()-tm, 3)
		for res in result:
			self._do_ding_dong(res)
		self.all = result

		for k, v in self.config.items():
			setattr(self, k, v)

	def __getitem__(self, code):
		return getattr(self, code)

	def keys(self):
		return sorted(self.config.keys())

	def gui(self):
		print (qshot.ROOT+'/entities/config/page/config_page.pyw')
		os.startfile(qshot.ROOT+'/entities/config/page/config_page.pyw')

	def add(self, code, value, datatype='str', category='', projectname=''):
		args = locals().copy()
		del(args['self'])
		import qshot.sql.model as m
		conf = m.Config(**args)
		conf.add_to_session()
		conf.commit()
		return conf.extract()

	def update(self, entry, **values):
		entry

	#@classmethod
	def get(self, projectname_or_code, code=None, default=qshot.NO_VALUE):
		if projectname_or_code and not code:
			code = projectname_or_code
			projectname = code
		else:
			projectname = projectname_or_code
		if code is None:
			value = self.config[code]
		elif not projectname:
			value = self.config[code]
			#if 	not value:
			#	value = self.projects.get('default').get(code)
		else:
			value = self.projects.get(projectname, {}).get(code)
		if not value:
			if default != qshot.NO_VALUE:
				return default
			return self.config[code]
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

	def get_userprefs(self, username=''):
		import os
		import qshot
		username = username or qshot.LoggedInUser._USERNAME
		if username=='joju':
			username = 'jo'
		prefs = {}
		for x in self.all:
			if x['projectname'] == 'UserPrefs' and x['category']=='default':
				prefs[x['code']] = x['value']
		for x in self.all:
			if x['projectname'] == 'UserPrefs' and x['category']==username:
				prefs[x['code']] = x['value']
		return prefs



	def _do_ding_dong(self, res):
		if 1:
			if res['datatype'] == 'int':
				res['value'] = int(res['value'])
			if res['datatype'] == 'bool':
				res['value'] = res['value'] == '1'
			if res['datatype'] == 'list':
				res['value'] = res['value'].split('#')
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
			self.projects[pname][res['code']] = res['value']
		else:
			self.config[res['code']] = res['value']



if __name__=='__main__':
	pcache = Config()
	pcache['rv_play_quicktime_in_rv']
	pcache.get_all('take_tail')
	pcache.get_userprefs('jo')
	print pcache.get(None, 'project_types')
	print pcache.get('project_techniques')
##	get_active_projects            = pcache.get_active_projects()
##	get_active_projects2           = pcache.get_active_projects2()
##	get_active_projects_with_tasks = pcache.get_active_projects_with_tasks()
##	solan2a = pcache.get_project('solan2')
##	solan2b  = pcache.get_project(879)
##	solan2c  = pcache.get_project('big_buck_bunny')
##	solan2a