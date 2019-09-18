import sys
import qshot
from qshot import Path
TEMPLATE_FILE = Path(__file__).parent / 'template_2018.yaml'

class Template(object):
	_strings_optional = ['extra']

	def __init__(self, pairs):
		self._keys = [x[0] for x in pairs]
		
		if 'template' in self._keys:
			self._keys.insert(0, 'path')
			self.path = None
			self.template = None
			self.template_raw = None
			self.parent = None
			self.PARENT = None

		for k, v in pairs:
  			self.__dict__[k] = v

	def __repr__(self):
		address = str(hex(id(self)).upper().replace('X', 'x'))[0:-1]
		if self.__dict__.get('path'):
			return ("<Template '%s' (%s) at %s>" % (self.KEY, self.path, address))		
		#elif 'template' in self._keys:
		#	return ("<Template '%s' at %s>" % (self.KEY, self.template, address))
		else:
			return "<Template NOPATHCOCK '%s' at %s>" % (self.KEY, address)

	def __getitem__(self, key):
		return self.__dict__[key]

	def get(self, key, default=''):
		if key in self._keys:
			return self.__dict__[key]
		else:
			if default=='':
				return ''
			return default

	def keys(self):
		return self._keys

	def items(self):
		return [(k, self.__dict__[k]) for k in self._keys]

	def format(self, **args):
		#try:
		#	for k in self._strings_optional:
		#		if k not in args:
		#			args[k] = '$'
		args = args.copy()
		template = self.template
		
		# Stupid hacks
		if 'projectdir' in args and 'project_dir' not in args:
			args['project_dir'] = args['projectdir']		
		if '{ext}' in template and 'ext' not in args:
			args['ext'] = '%s'
		if '{extra}' in self.template and 'extra' not in args:
			template = self.template.replace('-{extra}', '')
		if ('{version}' in template or '{version:' in template) and 'version' not in args:
			args['version'] = 1
		if ('{frame}' in template or '{frame:' in template)  and 'frame' not in args:
			args['frame'] = 1
			
		parse1 = template.format(**args)
		parse2 = parse1.replace('-$','')
		self.path = Path(parse2)
		return self.path
	
	def filter(self, key):
		found = []
		for k, entry in self.items():
			if hasattr(entry, 'key'):
				found.append(entry)
		return found

# -----------------------------------------------------------------------------

def load(filepath):
	try:
		from yaml import safe_dump, safe_load
	except ImportError:
		sys.path.append(qshot.ROOT_EXTERNAL)
		try:
			from yaml import safe_dump, safe_load
		except ImportError:
			safe_dump = None
		sys.path.pop(-1)

	import yaml
	from collections import OrderedDict

	def ordered_load(stream, Loader=yaml.SafeLoader, object_pairs_hook=Template):
		# https://stackoverflow.com/a/21912744
		class OrderedLoader(Loader):
			pass
		def construct_mapping(loader, node):
			loader.flatten_mapping(node)
			pairs = loader.construct_pairs(node)
			for key, template in pairs:
				if isinstance(template, object_pairs_hook):
					template.KEY = key
			return object_pairs_hook(pairs)
		OrderedLoader.add_constructor(
			yaml.resolver.BaseResolver.DEFAULT_MAPPING_TAG,
			construct_mapping)
		result = yaml.load(stream, OrderedLoader)
		return result

	def resolve_hack(data):
		"""
		For a yaml file with formatting like this: ::

		   a:
			 template: 'foo/bar'
		   b:
			 template: '@a/xyz'

		Replace @ links with the corresponding template value.
		There might be a way to do this with proper yaml, but couldnt find it and
		need to get this working.
		"""
		for key, entry in data.items():
			if isinstance(entry, Template):
				if 'template' in entry.keys() and '@' in entry['template']:					
					tokens = entry['template'].split('/')
					for i, tok in enumerate(tokens):
						if tok.startswith('@'):
							#if len(entry['template'].split('@')) > 2:
							#	raise Exception('Only one @link allowed in template')
							tokens[i] =  data[tok[1:]]['template']
							entry.PARENT = data[tok[1:]]
					entry.template_raw = entry.template
					entry.template = '/'.join(tokens)
		return data
	with open(filepath, 'r') as f:
		template = ordered_load(f)
	return resolve_hack(template)

# -----------------------------------------------------------------------------

def resolve_all(entity_type, template, echo=False, **args):
	if isinstance(entity_type, basestring):
		entity_type = [entity_type]
	resolved = {}
	space=' '*25
	for k, tpl in template.items():
		if not hasattr(tpl, 'entity_type'):
			print('No entity_type: %s' % tpl)
		elif isinstance(tpl, Template) and tpl.template and tpl.entity_type in entity_type:
			try:
				tpl.format(**args)
			except KeyError:
				print('Resolve error: %s' % tpl)
			resolved[k] = tpl.path
			if echo:
				if 'steps' in tpl._keys:
					print('\n{k:.<25}{tpl.template}'
					      '\n{space}{tpl.template_raw}'
					      '\n{space}{tpl.path}'
						  '\n{space}{tpl.steps}'
						  '\n{space}parent: {tpl.parent}'
						  '\n{space}        {tpl.PARENT}').format(**locals())
				else:
					print('\n{k:.<25}{tpl.template}\n{space}{tpl.path}').format(**locals())
	return resolved

def get(key, step='', template=None, path_only=True, **args):
	if not template:
		template = load(TEMPLATE_FILE)
	args['step'] = step

	if key in template._keys:
		result = template[key]
	else:
		entries = template.filter(key=key)
		entry = [x for x in template.filter(key=key) if step in x.steps]
		assert len(entry)==1
		result = entry[0]
	if path_only:
		return result.format(**args)
	else:
		return result

if __name__=='__main__':
	template = load(TEMPLATE_FILE)

	SHOT_ARGS = {
		'projectdir': 'XXX',
		'sequence': 'q001.0',
		'shot': 'q001.0_s001.0',
		'version': 1,
	    
		
	    'template': template
	}
	resolve_all(['Sequence', 'Shot', 'Version'], echo=True, step='render', **SHOT_ARGS)
	resolve_all
	print '-'*100

	def make_args(**kwargs):
		for k, default in SHOT_ARGS.items():
			if k not in kwargs:
				kwargs[k] = default
		return kwargs

	import time
	print 'animfile     ', get('anim_file', **SHOT_ARGS)
	print 'audiofile    ', get('audio_file', **SHOT_ARGS)
	print 'audiofile    ', get('audio_file', extra='VoMuFx', **SHOT_ARGS)
	print 'lightfile    ', get('light_file', **SHOT_ARGS)
	print 'lightfile    ', get('light_file', extra='s001-002', **SHOT_ARGS)
	
	SHOT_ARGS.update({'layer': 'vagina',
	            'rpass': 'beauty',
	            'frame': 1001,
	            'ext': 'exr',})
	print 'output-anim  ', get('output', 'anim', **SHOT_ARGS)
	print 'output-vfx   ', get('output', 'vfx', **SHOT_ARGS)
	print 'output-render', get('output', 'render', **SHOT_ARGS)
	print 'output-comp  ', get('output', 'comp', **SHOT_ARGS)
	print 'output-comp  ', get('output', 'comp', **SHOT_ARGS)

	ASSET_ARGS = {
	    'projectdir': 'xXx',
	    'asset_type': 'char',
	    'asset': 'billy_bob',
	    'limb': 'head',
	    'layer': 'layer'
	}
	
	print 'asset_dir             ', get('asset_dir', **ASSET_ARGS)
	print 'asset_work_master     ', get('asset_work_master', **ASSET_ARGS)
	print 'asset_published_master', get('asset_published_master', **ASSET_ARGS)
	print 'asset_turnaround      ', get('asset_turnaround', **ASSET_ARGS)
	print 'asset_image_sequence  ', get('asset_image_sequence', **ASSET_ARGS)
	print 'asset_still           ', get('asset_still', **ASSET_ARGS)