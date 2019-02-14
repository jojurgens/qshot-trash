import sys
import qshot
from qshot import Path
TEMPLATE_FILE = Path(__file__).parent / 'template_2018.yaml'

class Template(object):
	_strings_optional = ['extra']

	def __init__(self, pairs):
		self._keys = [x[0] for x in pairs]
		#self._dict = dict(self._data)

		for k, v in pairs:
			self.__dict__[k] = v

		if 'template' in self._keys:
			self._keys.insert(0, 'path')
			self.path = ''

	def __repr__(self):
		address = str(hex(id(self)).upper().replace('X', 'x'))[0:-1]
		if 'template' in self._keys:
			return ("<Template '%s' (%s) at %s>" % (self.KEY, self.template, address))
		else:
			return "<Template '%s' at %s>" % (self.KEY, address)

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
		for k in self._strings_optional:
			if k not in args:
				args[k] = '$'
		if isinstance(args['version'], (int,long)):
			args['version'] = 'v%03d' % args['version']
		##if isinstance(args['frame'], (int,long)):
		##	args['frame'] = '%05d' % args['frame']
		parse1 = self.template.format(**args)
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
							tokens[i] =  data[tok[1:]]['template']
					entry.template_raw = entry.template
					entry.template = '/'.join(tokens)
		return data
	#def to_dict(data):
	#	if isinstance(data, OrderedDict):
	#		data = dict(data)
	#		for k, v in data.items():
	#			if isinstance(v, OrderedDict):
	#				data[k] = to_dict(v)
	with open(filepath, 'r') as f:
		template = ordered_load(f)
	return resolve_hack(template)

# -----------------------------------------------------------------------------

def resolve_all(template, echo=False, **args):
	resolved = {}
	space=' '*25
	for k, tpl in template.items():
		if isinstance(tpl, Template) and 'template' in tpl.keys():
			tpl.format(**args)
			resolved[k] = tpl.path
			if echo:
				if 'steps' in tpl._keys:
					print('\n{k:.<25}{tpl.template}'
						  '\n{space}{tpl.path}'
						  '\n{space}{tpl.steps}').format(**locals())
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

	ARGS = {
		'projectdir': 'N:/kutoppen',
		'seqname': 'q001.0',
		'shotname': 'q001.0_s001.0',
		'layer': 'vagina',
		'rpass': 'beauty',
		'version': 1,
		'frame': 1001,
		'ext': 'exr'
	}
	resolve_all(template, echo=True, step='render', **ARGS)
	resolve_all
	print '-'*100

	def make_args(**kwargs):
		for k, default in ARGS.items():
			if k not in kwargs:
				kwargs[k] = default
		return kwargs

	print 'audiofile    ', get('audio_file', **ARGS)
	print 'audiofile    ', get('audio_file', extra='VoMuFx', **ARGS)
	print 'animfile     ', get('anim_file', **ARGS)
	print 'lightfile    ', get('light_file', **ARGS)
	print 'lightfile    ', get('light_file', extra='s001-002', **ARGS)
	print 'output-anim  ', get('output', 'anim', **ARGS)
	print 'output-vfx   ', get('output', 'vfx', **ARGS)
	print 'output-render', get('output', 'render', **ARGS)
	print 'output-comp  ', get('output', 'comp', **ARGS)
	print 'output-comp  ', get('output', 'comp', **ARGS)

