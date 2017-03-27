#!/usr/bin/python
# -*- coding: utf-8-*-
'''
Qvisten qProject (beta 0.9)

The Qvisten Project Manager takes care of the entire process of setting up a
project. Once you fill in some data in the qProject gui, qProject does the
following:

 * Creates the project's root folders (asset, footage, documents, etc)
 * Sets up the default Maya workspace and adds default Maya scene files
 * Adds the project to Shotgun
 * Adds the project to Subversion and commits the default folders (confihg, asset, footage)

Note that this is still beta, so there may be bugs here and there.
At times, adding the project to Shotgun or setting up the Subversion repository
may fail. However, the other parts of the setup process will still run, so if for
example Shotgun fails, the default folder are still created and Subversioned.

Also, note that in order to use the qProject gui you must have an up to date
installation of Python on your machine. Talk to Jo if not.

The gui does not work on MacOS.

Once you're ready to create a project...

#. Start s:/pipeline/qscript_beta/tools/qProject.pyw
#. If you don't see any gui, there's probably something wrong with your Python
   installation.
#. Fill in the appropiate values.
#. Hit 'Create Project'
#. Wait. If it takes forever, the SlowGun servers are probably slower than usual.
#. Keep on truckin'

The main settings that must be filled are *Project Name* and *Product/Client*.
For commercials, the *Product/Client* field becomes the main folder on *P:/*,
while the project is created in a subfolder inside that one.

If you're going to make a commercial called *JuleBonanza2011* for Elkjop, for example,
add *Elkjop* as client and JuleBonanza2011 as project name. The default project
path will be P:/elkjop/JuleBonanza2011. You can override the default path by typing
or selecting a different folder in the *Production Root Folder* field.

Please be very careful when filling in the project name, product/client.
Once the project has been created, it is a *lot* of work to correct this.
'''


import sys, os, time
import threading
import pprint
from qshot.lib.qpath import Path
from qshot.lib.dicts import odict
from _dependencies.error_handling import ERROR, stacktrace
import qshot.lib.helpers as h
import _dependencies.jinpath as jin
import config as settings
#from qbrain.config.config import Config
import __init__ as _init_
#cnf = Config()
TRAIL = ''


def _import_qbrain_background():
	def do_import():
		print 'Importing qBrain'
		tm = time.time()
		from qbrain.core.persistent import PersistentProjects
		pers = PersistentProjects()
		projects = pers.get_project_names()
		print 'Loaded qbrain in the background in %s seconds' % round(time.time()-tm, 5)
		#time.sleep(3)
	print 'Starting qBrain import thread'
	threading.Thread(target=do_import).start()




class qProject(object):
	_project_types = settings.PROJECT_TYPES
	_techniques = settings.TECHNIQUES

	shotgun_config = {
	        'url': 'https://electricputty.shotgunstudio.com/',
	        'script':'python_projectManager',
	        'key':'0fbb92abef27911440c7e6583f0ad634226bdaa3'
	    }
	defaultValues = {
	    'project_type':    'commercial',
	    'product':         '',
	    'technique':       '',
	    'project_name':    '',
	    'year':            2013,
	    'project_number':  0,
	    'archive':         False,
	    'project_folders': True,
	    'add_to_db':       True,
	    'add_to_svn':      True,
	}
	lowercase = False
	lowercaseFirst = True

	def __init__(self, **kwargs):
		self.args = kwargs
		self.paths = self.get_paths(**kwargs)
		self._qbrain = None
		self.reset()

	def reset(self):
		self.success = {'folderstructure':None, 'shotgun': None, 'svn': None}
		self.errors = {'folderstructure':[],'shotgun': [],'svn': []}

	def clean_string(self, name='', ispath=False):
		'''Remove spaces, æøå, etc from names.'''
		if not name:
			return ''
		name = unicode(name)
		if name not in ('PROJECT_NAME', 'PRODUCT'):
			name = name[0].lower() + name[1:] # if lowercase
		allow = ispath and r'_.\/:' or r'_.' # only allow stuff that works on Windows
		name = h.str_safe(name, allow=allow)
		return name

	def get_projects(self):
		from qbrain.core.persistent import PersistentProjects
		pers = PersistentProjects()
		projects = pers.get_project_names()
		return projects

	def get_drive(self, project_type): # hackety hop
		"""
		if os.getenv('USERDOMAIN') != 'qvisten':
			if 'feature' in project_type.lower():
				return 'C:/qvisten/N'
			elif 'tv series' in project_type.lower():
				return 'C:/qvisten/Q'
			else:
				return 'C:/qvisten/P'
		"""

		if 'feature' in project_type.lower():
			return 'N:/'
		elif 'tv series' in project_type.lower():
			return 'Q:/'
		else:
			return 'P:/'

	def get_projectdir(self, project_name='', product='', projectdir='',
	                     agency='', client='', project_type='', technique=''):#>>+
		project_name = self.clean_string(project_name)
		product = self.clean_string(product)
		projectdir = self.clean_string(projectdir, ispath=True)
		drive = self.get_drive(project_type)
		if not projectdir:
			#values = self.getValues()[0]
			if project_type.lower() in ('short film', 'feature film', 'tv series'):
				chunks = [drive, project_name]
			else:
				chunks = [drive, product, project_name]

			chunks = [c for c in chunks if c]
			self.project_root = Path(*chunks) + TRAIL
		else:
			self.project_root = Path(str(projectdir))+ TRAIL
		return self.project_root


	def get_paths(self, project_name='', product='', projectdir='',
	              agency='', client='', project_type='', technique='', **swallow):
		args = locals().copy()
		del(args['self'], args['swallow'])
		tm = time.time()

		args['project_name'] = project_name and self.clean_string(project_name) or ''
		args['product'] = product and self.clean_string(product) or ''
		projectdir = projectdir or self.get_projectdir(**args)
		args['projectdir'] = self.clean_string(projectdir, ispath=True)

		self.jinja = jin.ProjectPaths(**args)
		self.paths = self.jinja.get_all()

		if project_type.lower() not in \
		   ('feature film', 'short film', 'commercial', 'tv series'):
			for k in ('animatic', 'storyboard', 'dailies', 'dailies_default',
			          'edit', 'footage', 'online'):
				if '3d' in technique and k=='footage':
					continue
				self.paths.pop(k, None)
		if '3d' not in technique.lower():
			self.paths.pop('project_root', None)

		return self.paths

##	# make first letter lower case
##	def _fields_lowerInitials(self, kw):
##		'''Make first letter of certain fields lowercase.'''
##		if self.lowercaseFirst:
##			for k in ('product', 'agency', 'project_name'):
##				# TODO: How to force upper, what if all is upper
##				if kw[k]:
##					kw[k] = kw[k][0].lower() + kw[k][1:]
##		return kw


##	def _fields_product(self, kw):
##		if not kw['product']:
##			return kw
##		text = kw['product'][0].lower()+kw['product'][1:]
##		kw['product'] = h.str_safe(text)
##		return kw

	def mkdirs(self, folders=None, settings=None):
		'''Creates the project folders on disk.'''
		if not folders:
			folders = self.getFolderList(settings)
		folders.sort()
		for p in folders:
			if '**' in p:
				continue
			p.mkdir()

	def _handle_errors(self, err, typ, message):
		print '-'*80
		try:
			ERROR(err, 'trace', mail=True)#, extra='qProject.create_project_on_disk: '+message)
			stack = stacktrace(err)
			self.errors[typ].append((message, stack))
		except:
			try:
				stack = stacktrace(err)
				print stack
			except:
				pass
		print err, typ, message
		print '-'*80

	def create_project_on_disk(self, prnt=True, archive=False, opendir=False,
	                           technique='', PROJECTDIR_SERIOUSLY='', **swallow):
		if swallow.get('projectdir') and PROJECTDIR_SERIOUSLY != swallow['projectdir']:
			1
		# prinxt '\n'.join([p[1] for p in self.paths.items()])
		try:
			for k, pth in self.paths.items():
				pth.mkdir()
				self.success['folderstructure'] = True
		except Exception as err:
			self._handle_errors(err, 'folderstructure',
			                    'Creating default folders structure failed')
			self.success['folderstructure'] = False


		if '3d' in technique.lower():
			resources = Path(__file__).parent / 'resources'
			p = self.paths
			try:
				Path(resources, 'workspace.mel').copy(p['projectdir']/'workspace.mel')
				Path(resources, 'default_maya_asset.ma').copy(p['project_root'] /'default_maya_asset.ma')
				Path(resources, 'default_maya_shot.ma').copy(p['project_root'] /'default_maya_shot.ma')
			except Exception as err:
				self._handle_errors(err, 'folderstructure',
					                'Copying default Maya project files failed')

		if opendir:
			self.paths['projectdir'].startfile()

	def create_project_db(self, progress_bar=None, progress_current=0,
	                      error_callback=None, archive=False, **data):
		args, sg_args = self.get_project_create_args(archive=archive, **data)

		progress_current = self._progressbar('Submit project to Shotgun', progress_bar, progress_current)

		# Create the project in Shotgun
		new_project = self._create_project__shotgun(sg_args)

		if new_project:
			self.success['shotgun'] = True
		else:
			# Oops, something went wrong upstairs. Exiting shamefully
			self.success['shotgun'] = False
			#return

		# Add rootdir, custom_data to project in Shotgun
		progress_current = self._progressbar('Add file structure data to Shotgun', progress_bar, progress_current)
		if new_project:
			new_project, custom_data = self._create_project__add_more(new_project)
		else:
			custom_data = None

		# write config file
		self._write_project_config(args, custom_data, new_project)

		return new_project and new_project['id'] or None

	def get_project_create_args(self, **data):
		args = {
		    'code':      data['project_name'],
		    #'name':      data['project_name'],
		    'type':      data['project_type'],
		    'product':   data['product'],   # SHOTGUN CUSTOM FIELD!
		    'technique': data['technique'], # SHOTGUN CUSTOM FIELD!
		    'agency':    data['agency'],    # SHOTGUN CUSTOM FIELD!
		    'year':      str(data['year']), # SHOTGUN CUSTOM FIELD!
		    'status':    data.get('status', data['archive'] and 'Archive' or 'Active'),
		    'description':data['description'],
		    'resolution':data['resolution'],# SHOTGUN CUSTOM FIELD!
		    #'root':      data['projectdir']
		}

		sg_args = args.copy()
		for k in ('technique', 'agency', 'year', 'status', 'type', 'description',
		          'resolution'):
			sg_args['sg_'+k] = sg_args.pop(k)
		sg_args['sg_client'] = sg_args.pop('product')
		sg_args['name'] = sg_args['code']

		return args, sg_args

	def _create_project__shotgun(self, sg_args):
		try:
			new_project = self.shotgun.create('Project', sg_args)
		except Exception as err:
			self._handle_errors(err, 'shotgun', 'Creating Shotgun project failed')
			new_project = None
		return new_project

	def _create_project__add(self, sg_args):
		new_project = self.shotgun.create('Project', sg_args)
		return new_project

	def _create_project__add_more(self, new_project):
		# Add some more stuff to Shotgun project's data
		custom_data = odict()
		custom_data['project_manager'] = _init_.__version__
		for k, v in self.paths.items():
			custom_data[k] = str(v)

		projectdir = str(self.paths['projectdir']).replace('/','\\')
		projectdir = projectdir[0].upper() + projectdir[1:]
		path_data = {
		    'sg_root': {
		        'local_path': projectdir,
		        'name': projectdir.split('\\')[-1]},
		     'sg_custom_data': str(custom_data)
		     }

		add_shit = self.shotgun.update('Project', new_project['id'], path_data)
		new_project['sg_root'] = add_shit['sg_root']

		return new_project, custom_data

	def _write_project_config(self, args, custom_data, new_project): # move out of Shotgun!
		try:
			write_config = args.copy()

			if custom_data:
				custom_data = custom_data.__dict__.copy()
			else:
				# Appearently, create Shotgun project failed
				custom_data = {}#self.paths.__dict__.copy()
				for k, v in self.paths.items():
					custom_data[k] = unicode(v)

			write_config['paths'] = custom_data
			write_config['paths'].pop('_keys', None)

			write_config['project_manager_version'] = write_config['paths'].pop('project_manager',None)
			write_config['shotgun'] = new_project

			Path(self.paths['config'], '__init__.py').write('')
			Path(self.paths['config'], 'project_config.py').write(pprint.pformat(write_config))
		except Exception as err:
			self._handle_errors(err, 'shotgun', 'Writing project_config.py')

	# --------------------------------------------------------------------------


	def _progressbar(self, message, progress_bar, progress_current):
		progress_current += 10
		if callable(progress_bar):
			progress_bar(progress_current, message)
		return progress_current


##class Svn(object):
##	def __init__

	def svn_required(self, settings):
		'''Returns True if current Project is supposed to use Subversion (mainly 3d projects).'''
		typ, tech = settings['project_type'], settings['technique']
		if '3d' in tech:
			return True
		else:
			return False

	def svn_create_repository(self, project_name='', project_type='', product='',
	                          projectdir='', **kwargs):
		'''Creates project's repository and adds default files to it.'''
		import qsvn.svn as svn
		self.success['svn']=False

		repository_dir, repository_name = \
		    self.svn_repository_name(product, project_name, project_type)

		projectdir = projectdir or self.paths['projectdir']

		#try:
		assert Path(projectdir).exists(), ('projectdir does not exist '+projectdir)
##		except Exception as err:
##			self._handle_errors(err, 'svn', 'projectdir does not exist '+projectdir)
##			return

		#try:
		repository = svn.create_repository(repository_dir, repository_name)
##		except Exception as err:
##			self._handle_errors(err, 'svn', 'Creating repository failed')
##			return

		#try:
		svn.Client().checkout(repository, projectdir, http=False)
##		except Exception as err:
##			self._handle_errors(err, 'svn', 'Checking out working copy failed')
##			return

		self.success['svn'] = True


	def svn_repository_name(self, product, project_name, project_type):
		'''Figures out name of repository.'''
		typ = project_type.lower()
		#repository_dir, repository_name = '',''

		if typ=='feature film':
			repository_dir = 'feature'
		else:
			repository_dir = typ.replace(' ', '_')

		# temp hack
		if repository_dir=='commercial':
			repository_dir += 's'

##		if typ not in ['feature film', 'tv series', 'short film']:
##			# include product with commercials, illustrations, etc, but not features, shorts, series
		repository_name = product + '-' + project_name

		# ugly temp hack!
		if 's:' not in repository_dir.lower():
			repository_dir  = 'S:/subversion/'+repository_dir

		return repository_dir, repository_name


	def svn_add_default_files(self, files=None, commit=True):
		import qsvn.svn as svn
		files = files or [
			    # dont add root: its  the svn root:
			    ## self.paths['projectdir'],
			    self.paths['projectdir'] + '/workspace.mel',
			    self.paths['project_root'],
			    self.paths['project_root'] + '/default_maya_asset.ma',
			    self.paths['project_root'] + '/default_maya_shot.ma',
			    self.paths['config'],
			    self.paths['config'] + '/__init__.py',
			    self.paths['config'] + '//project_config.py',
			    self.paths['asset'],
			    self.paths['footage']]
		files = [p for p in files if os.path.exists(p)]
		# add project root first
		# todo: avoid stepping up above here when nothing is added
		client  = svn.Client()
		add = client.add(files)
		#add.extend(client.add(files[1:]))
		comitt = svn.Client().commit(files, 'Initial commit by Qshot')
		print commit
		return commit

	def message(self):
		errors, success = self.errors, self.success
		messages = []

		for typ, descr in(('folderstructure', 'default folders'),
		                  ('shotgun', 'Shotgun project'),
		                  ('svn', 'Subversion repository')):
			if success[typ] is not False:
				if errors[typ]:
					messages.append('\nCreating %s succeeded, but errors occurred:' % descr)
					messages.extend(['    '+err[0] for err in errors[typ]])
				else:
					messages.append('\nCreating %s succeeded.' % descr)
			else:
				messages.append('\nCreating %s failed.' % descr)
		return messages


if __name__=='__main__':
	from random import randint
	prj = qProject()
	project_name = 'test_project_%s'%randint(1000,9999)
	#project_name = 'test_project'
	prj.get_paths(project_name, 'create_project_tests')#_%s'%randint(1000,9999))

	project_settings = {
		    'project_name': project_name,
		    'project_type': 'Commercial',
		    'product':   'create_project_tests',   # SHOTGUN CUSTOM FIELD!
		    'technique': '3d', # SHOTGUN CUSTOM FIELD!
		    'agency':    'The ShitHouse',    # SHOTGUN CUSTOM FIELD!
		    'year':      '1978', # SHOTGUN CUSTOM FIELD!
		    'status':    'Active',
		    'description':'hello, banana'}

	prj.create_project_on_disk(**project_settings)
	prj.create_project_db(**project_settings)
	prj.svn_create_repository()

	print '\n\n\n'+'\n'.join(prj.messsage())


	tm = time.time()
	pung = qProject()
	projects = pung.shotgun_getProjects()
	print 'shotgun',time.time()-tm

	tm = time.time()
	import qbrain.core.persistent as per
	perojects = per.PersistentProjects().get_project_names()
	print 'qbrain', time.time()-tm
##	from random import randint
##	rand = randint(0, 666)
##	args = {'add_to_db': 2,
##	        'product': u'Elkjøp_%s' % rand,
##	        'agency': u'Schiærven',
##	        'project_type': 'Commercial',
##	        'project_name': u'Støvsuger Bonanza_%s' % rand,
##	        'year': 2010,
##	        'project_number': 0,
##	        'project_folders': 2,
##	        'add_to_svn': 2,
##	        'technique': '3d',
##	        'archive': 0}
##	pass
##	#from qbrain.gui.projectManager.projectManager_gui import main
##	#main()
##	PM = qProject()
##	folders = PM.getFolderList(**args)
##	#prinxt folders[0]
##	#assert folders[0] == 'P:/elkjoep_%s/documents' % rand
##	assert 'Path' in str(type(folders[0]))
##
##	# Create Shotgun project
##	#PM.shotgun_createProject()
##
##
##
##	prinxt
