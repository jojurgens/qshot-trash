#!/usr/bin/python
# -*- coding: utf-8-*-
import os, pprint, time
from qshot.lib.qpath import Path
from qshot.lib.dicts import sdict
import qshot.lib.helpers as h
import gui.projectManager.settings as settings

DEFAULT_TECHNIQUE = '3d'
DEFAULT_TYPE = 'Commercial'

TPL = os.path.dirname(__file__)+'/projectmanager_templates'

'''
    MAINPROJECT
    	ASSETS
    		CHARACTERS
    			CHARACTER_NAME
    				MODEL
    				RIG
    				TEXTURE
    		ENVIRONMENT
    			ENVIRONMENT_NAME
    				MODEL
    				TEXTURE
    		PROP
    			PROP_NAME
    				MODEL
    				RIG
    				TEXTURE
    	ANIMATION
    		SCENE_NUMBER
    			SHOT_NUMBER
    	RENDER
    		SCENE_NUMBER
    			SHOT_NUMBER
    				PASS_TYPE
#-------------------------------------------------------------------------------
ASSETS_WIP
..CHARACTERS
....CHAR_NAME
......MODEL
........{SCENE, IMAGES, RENDERDATA, ETC.}
........SCENE / wip_chr_mod_charName_v001.ma
......RIG
........{SCENE, IMAGES, RENDERDATA, ETC.}
........SCENE / wip_chr_rig_charName_v001.ma
......TEXTURE
........{SCENE, IMAGES, RENDERDATA, ETC.}
........SCENE / wip_chr_tex_charName_v001.ma
......REFERENCE_MATERIAL
........IMAGES
........VIDEO
........etc.
..ENVIRONMENTS
....ENV_NAME
......MODEL
........{SCENE, IMAGES, RENDERDATA, ETC.}
........SCENE / wip_env_mod_envName_v001.ma
......TEXTURE
........{SCENE, IMAGES, RENDERDATA, ETC.}
........SCENE / wip_env_tex_envName_v001.ma
......REFERENCE_MATERIAL
........IMAGES
........VIDEO
........etc.
..PROPS
....PROP_NAME
......MODEL
........{SCENE, IMAGES, RENDERDATA, ETC.}
........SCENE / wip_prp_mod_propName_v001.ma
......RIG
........{SCENE, IMAGES, RENDERDATA, ETC.}
........SCENE / wip_prp_rig_propName_v001.ma
......TEXTURE
........{SCENE, IMAGES, RENDERDATA, ETC.}
........SCENE / wip_prp_tex_propName_v001.ma
......REFERENCE_MATERIAL
........IMAGES
........VIDEO
........etc.
ASSETS_COMPLETED
..CHARACTERS
....CHAR_NAME
......{SCENE, IMAGES, RENDERDATA, ETC.}
......SCENE / pub_chr_charName_v001.ma
..ENVIRONMENTS
....ENV_NAME
......{SCENE, IMAGES, RENDERDATA, ETC.}
......SCENE / pub_env_envName_v001.ma
..PROPS
....PROP_NAME
......{SCENE, IMAGES, RENDERDATA, ETC.}
......SCENE / pub_prp_propName_v001.ma
ANIMATION
..SCENE_#
....SHOT_#
......{SCENE, IMAGES, RENDERDATA, ETC.}
......SCENE / wip_sc001_sh001_v001.ma
LIGHTING
..SCENE_#
....SHOT_#
......{SCENE, IMAGES, RENDERDATA, ETC.}
......SCENE / wip_sc001_sh001_v001.ma
RENDER
..SCENE_#
....SHOT_#
......{SCENE, IMAGES, RENDERDATA, ETC.}
......SCENE / pub_sc001_sh001_v001_master.ma
......SCENE / pub_sc001_sh001_v001_beauty.ma
......SCENE / pub_sc001_sh001_v001_spec.ma
......SCENE / pub_sc001_sh001_v001_shadow.ma
......etc.

'''

class ParseTemplates(object):

	def __init__(self, projectType='film', technique=DEFAULT_TECHNIQUE, projectName='PROJECT',
	             client='CLIENT', product='PRODUCT', agency='AGENCY', year=0, **kwargs):
		tm = time.time()
		self.config = locals()#j.__make_kwargs(locals())
		del(self.config['self'])
		self.templates_defaults = self.getTemplate()
		#self.templates = self.main()

		import qbrain.projectpaths.jinpath as jin
		self.templates_defaults = jin.ProjectPaths(
		    project_name = 'PollyZipLock',
		    project_type = 'commercial',
		    projectdir = 'N:/polly/PollyZipLock')


		print 'init templates', round(time.time()-tm, 5), 'seconds'

	def getProjectType(self, typ): # move to ParseTemplates?
		'''Converts projectType to lower case; merges certain categories
		(feature, short and series to film, for example).'''
		# todo: override if we do have a separate template ; eg feature is different than short
		if not typ:
			#raise TypeError, "Required field 'Project Type' has no value"
			print "Required field 'Project Type' has no value"
			typ = DEFAULT_TYPE
		typ = typ.lower().replace(' ', '_').split('(')[0].split('/')[0]
		if typ in ['feature', 'short', 'tv', 'series', 'feature_film', 'short_film', 'tv_series']:
			return 'film'
		elif typ in ['design', 'illustration']: # ???
			return 'design'
		return typ

	def getTechnique(self, tech): # move to ParseTemplates?
		if not tech:
			#raise TypeError, "Required field 'Project Type' has no value"
			print "Required field 'Technique' has no value"
			tech = DEFAULT_TECHNIQUE
		tech = tech.lower().replace(' ', '_').split('(')[0].split('/')[0]
		if tech == '2d':
			raise TypeError, "'2d' is not a valid argument. Use '2d_cel' or '2d_digital'."
		return tech


	def getTemplate(self):
		tpl = {}
		default = False
		projectSpecific = False
		for typ in settings.PROJECT_TYPES:
			typ = self.getProjectType(typ)

			tpl[typ] = {
				'default': False,
				'projectSpecific': False
			}

			# first see if a project specific template exists
			projectSpecificTemplate = Path(TPL, self.config['product'],
			                               'projectPaths_template.txt')
			if projectSpecificTemplate.exists():
				# Okay, use that template instead of the default one
				# Todo: search for path templates in multiple locations
				f = projectSpecificTemplate
				tpl[typ]['projectSpecific'] = True
				tpl[typ]['template'] = f
			elif Path(TPL, 'projectType;%s.txt' % typ).exists():
				# Nothing project specific; use the standard one (if it exists at all)
				f = Path(TPL, 'projectType;%s.txt' % typ)
			else:
				# no template exists at all for this particular
				# project type/technique, so use the default one.
				# Todo: Defaults per projectType as well (ie not technique specific)
				f = Path(TPL, 'default.txt')
				tpl[typ]['default'] = False

			text = f.read()

			tpl[typ].update({
			    'text': text,
		        'folders': self.parse(text),
		        'file': f.str # don't use Path object; cant do deepcopy
		    })
		return tpl


	def main(self):
		templates = dict()
		default = Path(TPL, 'projectType;default.txt').lines()[1:]

		for typ in settings.PROJECT_TYPES:
			typ = self.getProjectType(typ)
			templates.setdefault(typ, {})
			for tech in settings.TECHNIQUES:
				tech = tech.strip()
				tech = tech.lower().replace(' ', '_').split('/')[0]
				templates[typ].setdefault(tech, {})

				#if tech in ['not decided', 'pin screen', 'stop motion']:
				#	continue
				f = Path(TPL, 'projectType;%s--technique;%s.txt' % (typ, tech))

				if f.exists():
					text = f.read()
					templates[typ][tech]['file'] = f.str # don't use Path object; cant do deepcopy
					templates[typ][tech]['custom'] = True
					templates[typ][tech]['folders'] = self.parse(text)
					templates[typ][tech]['text'] = text
				else:
					# No specific template found. Use default template for given
					# projectType if it exists, or use default for all types
					templates[typ][tech] = self.templates_defaults[typ]

		return templates

	def parse(self, text):
		'''Parses a template; returns list of tuples containing (folderType, path, svn).'''
		templ = []
		text = text.split('#\n')[-1]
		lines = text.split('\n')

		for i, x in enumerate(lines):
			if not x:
				continue
			# Ensure space before asterisk. Split each line by space. Strip empty from resulting list
			x = x.replace('*', ' *')
			x = x.strip().split(' ')
			x = [w for w in x if w]

			if len(x)==1:
				# path only
				templ.append([None, x[0], False])
			elif len(x)==2:
				if x[1]=='*':
					# path, svn
					templ.append([None, x[1], True])
				else:
					# type, path
					templ.append([x[0], x[1], False])
			elif len(x)==3:
				# ty[e, path, svn
				templ.append([x[0], x[1], True])
			else:
				raise Exception, 'Unable to parse project template %s. Error in line %s (%s)' % (f.name, i, x)
		return templ


	def get(self, dct=True, **kw):
		'''Returns PathTemplate object containing the folder paths for current project.

		Takes the same arguments as the defaults that are passed to the constructor
		(``projectType``, ``technique``, etc). When ever something isn't passed to
		this method, we'll use the defaults.'''
		tm = time.time()
		for k in self.config.keys():
			if not kw.get(k):
				kw[k] = self.config[k]

		#for k in ['projectType', 'technique', 'projectName']:
		#	if not kw[k]:
		#		raise TypeError, "Required field '%s' has no value" % k

		projectType = self.getProjectType(kw['projectType'])
		technique = self.getTechnique(kw['technique'])

		# Get template and pass to PathTemplate class. We will change contents
		# of template['folders'], so do a deep copy
		import copy
		template = self.templates[projectType][technique].copy()
		template = copy.deepcopy(template)

		template['folders'] = template['folders'][:]
		result = PathTemplate(template, self, **kw)
		print 'got', round(time.time()-tm, 5), 'seconds'
		return result


	def pprint(self):
		tpl = {}
		for typ, types in self.templates.iteritems():
			tpl.setdefault(typ, {})
			for tech, techs in types.iteritems():
				tpl[typ][tech] = {'folders': [str(val) for val in techs['folders']],
				                  'custom':techs['custom'],
				                  'file':techs['file']}
		formatted = pprint.pformat(tpl)
		print formatted.replace('"', '')


	@property
	def asset(self):
		return self._toDict('type', 'film', '3d')['asset'][1]

class PathTemplate(sdict):
	_lowercase = False
	_lowercaseFirst = True

	def __init__(self, data, parent, **kw):
		self.__dict__ = {None:[]}
		self.__raw__ = data, self._resolve(data['folders'], **kw)
		self.__parent__ = parent

		for t in self.list():
			item = {'type': t[0], 'path': t[1], 'svn': t[2]}
			if t[0] is None:
				self.__dict__[None].append(item)
			else:
				self.__dict__[t[0]] = item


		# now add the extra shit (VERY temp hack)
		# gonna extract and clean this up bigtime
		addshit = [['sequence', 'footage'],['shot', 'footage'],
		           ['render', 'footage'], ['playblast', 'footage']]
		for typ, default in addshit:
			if typ not in self.__dict__.keys():
				self.__dict__[typ] = self.__dict__[default]


	def iterkeys(self):
		'''An iterator over sorted keys.'''
		keys = [k for k in self.__dict__.keys() if k not in ['__raw__', '__parent__']]#, None
		return iter(sorted(keys))


	def drive(self, projectType):
		'''Defines the Windows drive letter for different project types.

		You will need to modify this for your server setup. TODO: posix.'''
		projectType = projectType.lower().replace(' ', '_')
		if projectType in ('feature_film', 'feature', 'film'):
			return Path('N:')
		elif projectType in ('tv_series', 'tv', 'web_series', 'series'):
			return Path('Q:')
		else:
			return Path('P:')


	def _resolve(self, data, **kw):
		'''Replaces CLIENT, AGENCY, YEAR and PROJECT with the correct strings.

		Takes the same arguments as this class' constructor (``projectType``, ``technique``,
		etc). Method uses default settings (if they were passed to constructor) for
		any argument that isn't passed.
		'''
		drive = kw.get('drive', self.drive(kw['projectType']))
		paths = []
		root = data[0][1].split('PROJECT')[0]
		data = data[:]
		#keys = []
		for d in data:
			#keys.append(
			d[1] = drive / d[1].replace('CLIENT',  kw['client'] and kw['client'] or '')\
			                   .replace('AGENCY',  kw['agency'] and kw['agency'] or '')\
			                   .replace('PRODUCT', kw['product'] and kw['product'] or '')\
			                   .replace('PROJECT', kw['projectName'])
		data.append(('root', Path(drive, root, kw['projectName']), None))

		return data

	#@property
	def raw(self):
		return self.__raw__[0]

	#@property
	def list(self):
		return self.__raw__[1]

	#@property
	def paths(self):
		'''paths = []
		for item in self.values():
			if isinstance(item, list):
				paths += [it['path'] for
				for it in item:
					dct[it['path']] = it
			else:
				dct[item['path']] = item
		return dct

		return [p['path'] for p in self.values()]
		'''
		return self.byPath().keys()

	def _toDict(self, key):
		dct = {}
		idx = 0
		if key=='path': idx = 1
		for entry in self.list()['folders']:
			dct[entry[idx]] = entry
		return dct

	def byPath(self):
		dct = sdict()
		for item in self.values():
			if isinstance(item, list):
				for it in item:
					dct[it['path']] = it
			else:
				dct[item['path']] = item
		return dct

	def bySvn(self):
		tpl = {True:[], False:[]}
		for item in self.values():
			if isinstance(item, list):
				for it in item:
					tpl[it['svn']].append(it)
			else:
				tpl[item['svn']].append(item)
		return tpl

	def prnt(self):
		for typ, path in self.iteritems():
			if typ==None:
				print '\n'.join(['%s  %s' % (''.rjust(13), p['path']) for p in path])
			else:
				print '%s: %s' % (str(typ).rjust(13), path['path'])

	def prntPaths(self):
		print '\n'.join(self.paths)


if __name__=='__main__':
	tpls = ParseTemplates()
	prj = 'evil_tomato'
	t_film_3d = tpls.get(projectType='film', technique='3d', projectName=prj)
	t_film_2d = tpls.get(projectType='film', technique='2d_digital', projectName=prj)
	t_cmrs_3d = tpls.get(projectType='commercial', technique='3d', product='acme', projectName=prj)
	t_cmrs_2d = tpls.get(projectType='commercial', technique='2d_cel', product='acme', projectName=prj)

	print '\nFILM:         \n',t_film_3d.prnt()
	print '\nFILM 2D:      \n',t_film_2d.prnt()
	print '\nCOMMERCIAL 3D \n',t_cmrs_3d.prnt()
	print '\nCOMMERCIAL 2D \n',t_cmrs_2d.prnt()

	values = t_film_3d.values()
	keys = t_film_3d.keys()
	paths = t_film_3d.paths()
	assert len(values) == 12
	assert len(keys) == 12
	assert len(paths) == 14
	assert "N:/evil_tomato/documents" in paths
	assert "N:/evil_tomato/documents" not in values

	t_film_3d_dict = tpls.get(projectType='film', technique='3d', projectName=prj)

	#feature_3d_byType = t_film_3d.byType()
	feature_3d_byPath = t_film_3d.byPath()
	feature_3d_bySvn = t_film_3d.bySvn()


	assert len(feature_3d_bySvn)==2
	assert len(feature_3d_bySvn[False])==12
	assert len(feature_3d_bySvn[True])==2
	assert feature_3d_bySvn[True][0]['type']=='asset'
	assert feature_3d_bySvn[True][1]['type']=='footage'



	tpls.pprint()