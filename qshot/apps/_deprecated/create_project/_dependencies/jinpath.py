import datetime as dt
from qshot.lib.qpath import Path
from qshot.lib.dicts import odict
#from qbrain.core.project import Project
#project = Project('tp')
##shots = project.shots()
##shot = project.shot(1,1)

try:
	import jinja2
except:
	import sys
	sys.path.append(r'S:\pipeline\external\python\site-packages')
from jinja2 import Template

DRIVE = 'N:'

class JinPaths(object):
	def __init__(self, template=None, **kwargs):
		self.args = self.fix_slash(kwargs)
		self.template_default = dict(
			projectdir   = "drive + '/' + shot.project_name + '/'",
			#projectdir   = "drive + '/' + shot.project_name + '/'",
			seqdir       = "projectdir + 'footage/' + shot.seq_name + '/'",
			shotdir      = "seqdir + 'shots/' + shot.code + '/'",
			animdir      = "shotdir + 'anim/'",
			compdir      = "shotdir + 'comp/'",
			renderdir    = "shotdir + 'output_render/'",
			blastdir     = "shotdir + 'output_anim/'"
		)
		#self.set_template(template)

	def fix_slash(self, values):
		for k, v in values.items():
			if isinstance(v, Path):
				values[k] = unicode(v)
			values[k] = values[k].replace('\\', '/')
			if v and not v[-1] in '/\\':
				values[k] = values[k] + '/'
		return values

	def set_template(self, template=None):
		self.config = {}
		if template:
			self.template = template
		else:
			template = self.template_default

		for k in self.template_default['paths'].keys():
			if k not in self.template_default['paths']:
				raise KeyError("'%s' missing from template definition" % k)
			if self.args.get(k):
				self.config[k] = "'%s'" % self.args[k]
			else:
				self.config[k] = template['paths'][k]

	def headers(self, which=None):
		text = []
		which = which or self.fields
		for k in self.fields:
			text.append('{% set ' + k + ' = ' + self.config[k] + ' %}')
		text = '\t\t'+'\n\t\t'.join(text)
		return text

	def get(self, what):
		txt = self.headers() + '\n\t\t{{ %s }}' % what
		jinja_tpl = Template(txt)
		if 1:
			render = jinja_tpl.render()
		#except:
		#	return Path('FAIL')
		render =  render.replace('\n', '').strip()
		return Path(render)

##	def render(self, what):
##		jinja_tpl = Template(txt)
##		render = jinja_tpl.render()#drive=self.drive, shot=self.shot
##		return render

class JinShotPaths(JinPaths):
	def __init__(self,
	             shot = '',
	             drive = '',
	             projectdir = '',
	             seqdir = '',
	             shotdir = '',
	             animdir = '',
	             compdir = '',
	             renderdir = '',
	             blastdir = '',

	             template = None
	             ):

		self.shot = shot
		args = locals().copy()
		self.drive = drive
		self.fields = ('projectdir', 'seqdir', 'shotdir', 'animdir', 'renderdir', 'blastdir')
		del(args['self'], args['shot'], args['template'])
		super(JinShotPaths, self).__init__(**args)

	@property
	def projectdir(self):
		return self.get('projectdir')
	@property
	def seqdir(self):
		return self.get('seqdir')
	@property
	def shotdir(self):
		return self.get('shotdir')
	@property
	def animdir(self):
		return self.get('animdir')
	@property
	def compdir(self):
		return self.get('compdir')
	@property
	def blastdir(self):
		return self.get('blastdir')
	@property
	def comp_renderdir(self):
		return self.get('comp_renderdir')
	@property
	def renderdir(self):
		return self.get('renderdir')

	def render(self):
		return 'YEAH'
	def anim(self):
		return 'YEAH'
	def comp(self):
		return 'YEAH'
	def blast(self):
		return 'YEAH'

##	def shotpath(shot):
##		shot.__dict__['renders'] = ['happy_testREnder', 'fuckmonkey', 'background_cv012', 'snuppa']
##		return parse('''
##             {% set projectdir = PROJECTDIR %}
##             {% set seqdir = seqdir %}
##             {% set shotdir = shotdir %}
##             {{shotdir}}
##             {{shotdir + '/anim' }}
##             {% for rend in shot.renders %}
##                 {{$RENDER + rend }}
##             {% endfor %}
##

class ProjectPaths(JinPaths):
	def __init__(self,
	             project_name,
	             project_type,
	             product = '',
	             technique = '3d',

	             projectdir = '',
	             asset = '',
	             animatic = '',
	             documents = '',
	             element = '',
	             footage = '',
	             online = '',
	             preproduction = '',
	             promotion = '',
	             storyboard = '',
	             transfer = '',

	             template = None,
	             **swallow):
		del(swallow)
		args = locals().copy()
		for k in ('self', 'project_name', 'project_type'):
			del(args[k])

		super(ProjectPaths, self).__init__(**args)
		del(k, args)

		today = dt.datetime.now().strftime('%Y-%m-%d')

		templates = {
		    'default':{
		        'paths':dict(
		            projectdir    = self.args['projectdir'],
		            config        = "projectdir + '.config/'",
		            project_root  = "projectdir + '_projectRoot/'",
		            asset         = "projectdir + 'asset/'",
		            animatic      = "projectdir + 'animatic/'",
		            documents     = "projectdir + 'documents/'",
		            dailies       = "projectdir + 'dailies/'",
		            dailies_default="projectdir + 'dailies/%s'" % today,
		            edit          = "projectdir + 'editorial/'",
		            element       = "projectdir + 'element/'",
		            footage       = "projectdir + 'footage/'",
		            online        = "projectdir + 'online/'",
		            preproduction = "projectdir + 'preproduction/'",
		            promotion     = "projectdir + 'promotion_presentation/'",
		            storyboard    = "animatic + 'storyboard/'",
		            transfer      = "projectdir + 'transfer/'"
		        ),
		        'svn': ['asset', 'footage']
		    }
		}
		self.template_default = templates.get(project_type, templates['default'])

		if technique=='2d':
			self.template_default['scan'] = "projectdir + 'scan/'"

		#self.fields = self.template_default.keys()
		self.fields = ('projectdir config project_root asset animatic dailies '
		               'documents dailies dailies_default edit element footage '
		               'online preproduction promotion storyboard transfer').split(' ')

		self.set_template(template)

	def print_all(self):
		for k in self.fields:
			print k.ljust(20, '.')+self.get(k)

	def get_all(self):
		kuken = odict()
		for k in self.fields:
			kuken[k] = self.get(k)
		return kuken

##pth = ProjectPaths(
##    project_name = 'PollyZipLock',
##    project_type = 'commercial',
##    projectdir = 'N:/polly/PollyZipLock')
##pth.print_all()

def test__test_project():
	shot = {
		'project_name': 'test_project',
		'seq_name': 'q004',
		'code': 'q004_s001'
	}
	template = JinShotPaths(shot, drive='N:')
	shitFuckers = {
		'projectdir': template.projectdir,
		'seqdir':     template.seqdir,
		'shotdir':    template.shotdir,
		'animdir':    template.animdir,
		'compdir':    template.compdir,
		'renderdir':  template.renderdir,
		'blastdir':   template.blastdir
		}
	for k in template.fields:
		print '%s%s%s' % (k.ljust(18,'.'), shitFuckers[k].ljust(60), shitFuckers[k].exists())

def test__big_buck_bunny():
	shot = {
		'project_name': 'big_buck_bunny',
		'seq_name': '08_a-team',
		'code': '07',
	    #'blast_version'
	}
	template = JinShotPaths(
	    shot,
	    drive='N:',
	    template = dict(
			projectdir   = "drive + '/' + shot.project_name + '/'", ##
			seqdir       = "projectdir + 'scenes/' + shot.seq_name + '/'",
			shotdir      = "seqdir + '/'",
			animdir      = "seqdir + '/'",
			compdir      = 'False',
			#render_rootdir = "projectdir + 'output/' + {{ pad(shot.seq_name, 3}} + '/' + shot.code + '/'",
			blastdir       = "projectdir + 'output/' + shot.seq_name + '/' + shot.code + '/ANIM/'",
			renderdir      = "projectdir + 'output/' + shot.seq_name + '/' + shot.code + '/TD/'",
			comp_renderdir = "projectdir + 'output/' + shot.seq_name + '/' + shot.code + '/COMP/'",
		))
	shitFuckers = {
		'projectdir': template.projectdir,
		'seqdir':     template.seqdir,
		'shotdir':    template.shotdir,
		'animdir':    template.animdir,
		'compdir':    template.compdir,
		'renderdir':  template.renderdir,
		'comp_renderdir':template.renderdir,
		'blastdir':   template.blastdir
		}
	for k in template.fields:
		print '%s%s%s' % (k.ljust(18,'.'), shitFuckers[k].ljust(60), shitFuckers[k].exists())

##test__test_project()
##prinxt
##test__big_buck_bunny()


##prinxt shot, '\n', shotpath(shot)
##
##
##TPL = ('''
##{% for shot in shots.values() %}
##    {% set projectdir = PROJECTDIR %}
##    {% set seqdir = seqdir %}
##    {% set shotdir = shotdir %}
##    {{projectdir}}
##    {{seqdir}}
##    {{seqdir}}
##    {{shotdir}}
##{% endfor %}
##''').replace('PROJECTDIR', projectdir).\
##    replace('seqdir', seqdir).\
##    replace('shotdir', shotdir)
##
##template = Template(TPL)
##
###prinxt template.render(shots=shots)
###for shot in shots.values():
###	prinxt shot.code
###shotdata = [s.data.__dict__ for s in shots.values()]
##text = template.render(drive=DRIVE, shots=shots)
##prinxt '\n'.join([t.strip() for t in text.split('\n') if t.strip()!=''])
##
##
##
####for s in shots:
####    print s
####shots.shots()
##'''
##{% for seq in project.sequences %}}
##            {% set seqdir = 'SEQUENCES/' + {{seq.code}} %}
##            {{seqdir}}/Edit
##            {{seqdir}}/Edit/AnimaticStoryboard
##            {{seqdir}}/Edit/Export
##            {{seqdir}}/Storyboard
##
##            {% for shot in seq.shots %}
##                {% set shotdir = seqdir + '/SHOTS/' + shot.code %}
##                {{shotdir}}
##
##                {% for task in shot.tasks %}
##                    {% set task_root = shotdir + '/' + task.code %}
##                    {{task_root}}'''
##
##
##drive = 'N:'
##projectdir = '%(drive)s/%(project.name)s'
##seqdir = '%(projectdir)s/footage/%(seqname)s'
##shotdir = '%(seqdir)s/'
##
####templates = dict(
####    projectdir = '%(drive)s/%(project.name)s',
####    seqdir = '%(projectdir)s/footage/%(seqname)s',
####    shotdir = '%(seqdir)s/')
####
####for s in shots:
####    projectdir = '%(drive)s/%(project.name)s' % shot
####    seqdir = '%(projectdir)s/footage/%(seqname)s' % shot
######prinxt shotdir
##
##"""
##
##    {% set seqdir = {projectdir} + '/footage/' + {shot.seqname} %}
##    {% set shotdir = {seqdir} + _ + shot.code + _ %}
##
##    {%{ shotdir + '/anim' }%}
##    {%{ shotdir + '/comp' }%}
##    {%{ shotdir + '/output_render' }%}
##    {%{ shotdir + '/output _comp' }%}
##"""
##
##1

class Structure(object):
	"""A structure object is the place to hold data about how the physical files
	are arranged in the `Repository`.

	Structures are generally owned by `Project` objects. Whenever a `Project`
	is physicaly created, project folders are created by looking at
	:attr:`~stalker.core.models.Structure.custom_template` of the `Structure`,
	the `Project` object is generally given to the `Structure`. So it is
	possible to use a variable like "{{project}}" or derived variables like::

	  {% for seq in project.sequences %}
	      {{do something here}}

	:param templates: A list of `FilenameTemplate`\ s which
	  defines a specific template for the given
	  :attr:`~stalker.core.models.FilenameTemplate.target_entity_type`\ s.

	:type templates: list of `FilenameTemplate`\ s

	:param str custom_template: A string containing several lines of folder
	  names. The folders are relative to the `Project` root. It can also contain a Jinja2
	  Template code. Which will be rendered to show the list of folders to be
	  created with the project. The Jinja2 Template is going to have the
	  {{project}} variable. The important point to be careful about is to list
	  all the custom folders of the project in a new line in this string. For
	  example a `Structure` for a `Project` can have the following
	  :attr:`~stalker.core.models.Structure.custom_template`::

	    ASSETS
	    {% for asset in project.assets %}
	        {% set asset_root = 'ASSETS/' + asset.code %}
	        {{asset_root}}

	        {% for task in asset.tasks %}
	            {% set task_root = asset_root + '/' + task.code %}
	            {{task_root}}

	    SEQUENCES
	    {% for seq in project.sequences %}}
	        {% set seqdir = 'SEQUENCES/' + {{seq.code}} %}
	        {{seqdir}}/Edit
	        {{seqdir}}/Edit/AnimaticStoryboard
	        {{seqdir}}/Edit/Export
	        {{seqdir}}/Storyboard

	        {% for shot in seq.shots %}
	            {% set shotdir = seqdir + '/SHOTS/' + shot.code %}
	            {{shotdir}}

	            {% for task in shot.tasks %}
	                {% set task_root = shotdir + '/' + task.code %}
	                {{task_root}}

	  The above example has gone far beyond deep than it is needed, where it
	  started to define paths for `Asset`\ s. Even
	  it is possible to create a `Project`
	  structure like that, in general it is unnecessary. Because the above
	  folders are going to be created but they are probably going to be empty
	  for a while, because the `Asset`\ s are not
	  created yet (or in fact no `Version`\ s are
	  created for the `Task`\ s). Anyway, it is
	  much suitable and desired to create this details by using
	  `FilenameTemplate` objects. Which are
	  spesific to certain
	  :attr:`~stalker.core.FilenameTemplate.target_entity_type`\ s. And by
	  using the :attr:`~stalker.core.models.Structure.custom_template`
	  attribute, Stalker can not place any source or output file of a
	  `Version` in the
	  `Repository` where as it can by using
	  `FilenameTemplate`\ s.

	  But for certain types of `Task`\ s it is may
	  be good to previously create the folder structure just because in certain
	  environments (programs) it is not possible to run a Python code that will
	  place the file in to the Repository like in Photoshop.

	  The ``custom_template`` parameter can be None or an empty string if it is
	  not needed. Be carefull not to pass a variable other than a string or
	  unicode because it will use the string representation of the given
	  variable.

	A `Structure` can not be created without a
	``type`` (__strictly_typed__ = True). By giving a ``type`` to the
	`Strucutre`, you can create one structure for
	**Commmercials** and another project structure for **Movies** and another
	one for **Print** projects etc. and can reuse them with new
	`Project`\ s.
	"""
	pass