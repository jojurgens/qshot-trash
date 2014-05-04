import datetime as dt
try:
	from jinja2 import Template
except:
	import sys
	sys.path.append(r'S:\pipeline\external\python\site-packages')
	from jinja2 import Template
	sys.path.pop(-1)

from qshot.lib.qpath import Path
from qshot.lib.dicts import odict
import qshot.apps.qcut.projectpaths.projectpaths_config as CONFIG

#from qbrain.core.project import Project
#project = Project('tp')
##shots = project.shots()
##shot = project.shot(1,1)

DRIVE = 'N:'

class JinPaths(object):
	def __init__(self, template=None, **kwargs):
		for k in ('self', 'swallow'): # why?
			kwargs.pop(k, None)

		self._args = self.fix_slash(kwargs)

		template = self.get_template()
		self.set_template(template)

		self.__dict__.update(self.get_all())

	def __getitem__(self, key):
		return getattr(self, key)

	def __setitem__(self, key, value):
		setattr(self, key, value)

	def get_template(self):
		raise Exception('get_template method must be implemented by subclass')
##		self._template_default = dict(
##			projectdir   = "drive + '/' + shot.projectname + '/'",
##			seqdir       = "{{projectdir}}/footage/{{shot.seq_name}}",
##			shotdir      = "seqdir + 'shots/' + shot.code + '/'",
##			animdir      = "shotdir + 'anim/'",
##			compdir      = "shotdir + 'comp/'",
##			renderdir    = "shotdir + 'output_render/'",
##			blastdir     = "shotdir + 'output_anim/'"
##		)
##		return self._template_default

	def fix_slash(self, values):
		for k, v in values.items():
			if isinstance(v, Path):
				values[k] = unicode(v)
			if isinstance(v, basestring):
				values[k] = values[k].replace('\\', '/')
		return values

	def set_template(self, template=None):
		self.config = {}
		if template:
			self._template = template
		else:
			template = self._template_default

		for k in self._template_default['paths'].keys():
			if k not in self._template_default['paths']:
				raise KeyError("'%s' missing from template definition" % k)

	def get_headers(self, which=None):
		text = []
		tpl_vars = self._template['variables']
		for k, v in tpl_vars:
			text.append("{%% set %s = '%s' %%}" % (k,v))
		text = '\t\t'+'\n\t\t'.join(text)
		return text

	def get(self, what):
		headers = self.get_headers()
		txt = headers + '\n\t\t%s' % self._template['paths'][what]

		jinja_tpl = Template(txt)
		render = jinja_tpl.render()
		render =  render.replace('\n', '').strip()

		return Path(render)

	def print_all(self):
		prints = ['Variables:']
		for k, v in self._template['variables']:
			prints.append(k.ljust(20, '.')+v)
		prints = ['\nPaths:']
		for k in sorted(self._template['paths']):
			f = self.get(k)
			exists = str(f.exists())
			prints.append(k.ljust(20, '.') + exists.ljust(7) + self.get(k))
		print '\n'.join(prints)

	def guess_type(self, pth):
		'''When trying to deduce whether a path is a file or a dir, we assume that
		any path that ends with an extension is a file, *unless* the extension is
		digits only. This may vary a lot depending on what file structure is used, so override this if you wanna.
		'''
		#if self._args['guess_file_or_dir']) is False:
		#	pass
		pth = Path(pth)
		ext = pth.ext

		if ext:
			if all([x.isdigit() for x in ext]):
				return 'dir'
			else:
				return 'file'
		else:
			return 'dir'

	def create(self, dirs=True, files=True):
		created = {}
		for k in sorted(self._template['paths']):
			f = self.get(k)
			if '.' in f.name:
				if self.guess_type(f) == 'dir':
					if dirs:
						f.mkdir()
						created[f] = 'dir'
				else:
					if files:
						if not f.exists():
							f.mkfile()
						created[f] = 'file'
					else:
						f = f.parent
						f.mkdir()
						created[f] = 'dir'
			else:
				f.mkdir()
				created[f] = 'dir'
		return created


	def get_all(self):
		kuken = odict()
		for k in sorted(self._template['paths']):
			kuken[k] = self.get(k)
		return kuken

class ProjectPaths(JinPaths):
	def __init__(self,
	             projectname,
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

		args = locals().copy()
		for k in ('self', 'projectname'): # why?
			del(args[k])

		super(ProjectPaths, self).__init__(**args)

	def get_template(self):
		today = dt.datetime.now().strftime('%Y-%m-%d')

		templates = {
		    'default':{
		        'variables': [('projectdir', self._args['projectdir'])],
		        'paths':dict(
		            projectdir     = '{{projectdir}}',
		            config         = '{{projectdir}}/.config',
		            asset          = '{{projectdir}}/asset',
		            animatic       = '{{projectdir}}/animatic',
		            documents      = '{{projectdir}}/documents',
		            dailies        = '{{projectdir}}/dailies',
		            dailies_default= '{{projectdir}}/dailies/%s' % today,
		            edit           = '{{projectdir}}/edit',
		            element        = '{{projectdir}}/element',
		            footage        = '{{projectdir}}/footage',
		            online         = '{{projectdir}}/online',
		            preproduction  = '{{projectdir}}/preproduction',
		            promotion      = '{{projectdir}}/promotion_presentation',
		            storyboard     = '{{projectdir}}/animatic/storyboard',
		            transfer       = '{{projectdir}}/transfer',
		        ),
		        'svn': ['asset', 'footage']
		    }
		}
		self._template_default = templates.get(self._args['project_type'], templates['default'])

		if self._args['technique']=='2d':
			self._template_default['scan'] = "projectdir + 'scan/'"

		return self._template_default



class EditPaths(JinPaths):
	def __init__(self,
	             projectname,
	             project_type,
	             step = '',

	             projectdir = '',

	             seqname = '',
	             shotname = '',
	             shot_shortname = '',
	             shotnum = '',
	             cut_in = 0,
	             #reel_name = '',
	             template = None,
	             imseq_separator = '_',

	             imseq_format = 'jpg',
	             thumbnail_format = 'jpg',
	             movie_format = 'mov', # avi, mp4

	             edit_software = 'premiere',

	             **swallow):

		args = locals().copy()
		del(args['self'])

		super(EditPaths, self).__init__(**args)

	template_overrides = {}

	def get_template(self, **kwargs):
		args = self._args.copy()
		args.update(kwargs)

		edit_sw_exts = {
		    'premiere': 'prproj',
		    'finalcut': 'fcp',
		    'avid': 'who_cares',
		    'vegas': 'dunno'
		}
		args['editproject_ext'] = edit_sw_exts[self._args['edit_software']]

		if args.get('cut_in') in (None,  '#'):
			args['framenum'] = '#'
			args.pop('cut_in')
		else:
			args['framenum'] = str(args['cut_in']).zfill(4)

		templates = CONFIG.editpaths(**args)

		for k, v in templates['default']['paths'].items():
			while '  ' in v:
				v = v.replace('  ', ' ')
			templates['default']['paths'][k] = v.replace(' / ', '/')

		templates.update(self.template_overrides)
		self._template_default = templates.get(self._args['project_type'], templates['default'])

		return self._template_default

	def replace(self, values, return_dict=False):
		'''This needs refactoring, more methods: set_seqname, set_shotname, set_projectname'''
		paths = dict(self.__dict__.copy())
		for k, v in paths.items():
			if isinstance(v, basestring):
				if len(values)>2:
					# avoid recasting Path object too many times as we do the replace operation
					v = unicode(v)
				for from_, to in values:
					v = v.replace(from_, to) # multiple replace on Path object!
				if len(values)>2:
					# cast back to Path
					paths[k] = Path(v)
				else:
					paths[k] = v
			elif return_dict:
				# when returning dict only, we only wantthe paths, not the config
				# stuff belonging to the class itself
				del(paths[k])

		if return_dict:
			return paths
		else:
			cls = self.__class__('','')
			cls.__dict__ = paths
			return cls


##		for k, p in paths.items():
##			if not k[-1].isdigit():
##				print k.ljust(20), str(p.exists()).ljust(8), p
		return paths


if __name__=='__main__':
	pth1 = ProjectPaths(
		projectname = 'dobbel_storplate',
		project_type = 'commercial',
		projectdir = 'P:/stratos/dobbel_storplate')
	pth1.print_all()
	#print pth1.create()
	#pth1.projectdir.startfile()
	print '-'*80

	for i in (22,24):
		seq = 'q%s.0' % str(i).zfill(3)
		pth2 = EditPaths(
			projectname = 'pelle',
			project_type = 'feature',
			step = 'animatic',
			seq_based = True,
			projectdir = 'N:/pelleTest',
			seqname = seq,
			#shotnum = 1,
			shotname = seq+'_s001.0',
			cut_in = 1001
		)
		pth2.print_all()
		create = pth2.create(True, True)
		#print '\n'.join(sorted(create.keys()))
	#pth2.root.startfile()

	1