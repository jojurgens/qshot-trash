# pyright: reportGeneralTypeIssues=false

from __future__ import print_function
from __future__ import absolute_import
import os, sys
import yaml
from yaml import safe_dump, safe_load

if sys.version_info.major==3:
	basestring = str
	unicode = str

from . import config
from .template import Template, TemplateEntry

class TemplateLoader(object):
	def __init__(self, filepath='', template_text=''):
		"""
		Load a template from given ``filepath`` or by parsing given ``template_text``.
		"""
		if not filepath and not template_text:
			raise Exception('Dude, get a grip')
		self._filepath = filepath
		self._template_text = template_text

		if template_text:
			# User passed template as text (mostly useful for unittesting)
			if sys.version_info.major==2 and isinstance(template_text, basestring):
				template_text = unicode(template_text)
			import io
			stream = io.StringIO(template_text)
			template = self.ordered_load(stream)
		else:
			# User passed path to a yaml template file
			with open(filepath, 'r') as f:
				template = self.ordered_load(f)

		# .....................................................................

		all_entries = {
			'properties': {
				'template_path': filepath
			}}

		for k, v in template.__dict__.items():
			if isinstance(v, TemplateEntry):
				entry = v
				all_entries[k] = entry

				# Convert sub TemplateEntry instances to dict (usually 'defaults' entry)
				for kk, vv in entry.__dict__.items():
					if isinstance(vv, TemplateEntry):
						data = dict(vv)
						setattr(v, kk, data)

				# Finally, merge any defaults overrides into defaults dict
				# NOTE: In Py3 `items()` is an enumerator, not a list[tuple] copy.
				# Since we're expecting to make changes to the dictionary, we need to make a copy here
				items_copy = list(entry.__dict__.items())
				for kk, vv in items_copy:
					if kk.startswith('defaults.'):
						defaults_key = kk.split('.')[1]
						entry.defaults[defaults_key] = entry.pop(kk)
			elif k not in ('_order', '_keys'):
				all_entries['properties'][k] = v

		self._resolve_links(all_entries)
		self.template_entries = all_entries

	def _construct_mapping(self, loader, node):
		loader.flatten_mapping(node)
		pairs = loader.construct_pairs(node)
		self.counter['order'] += 1
		entry_obj = TemplateEntry(self.counter['order'], pairs)
		return entry_obj

	def ordered_load(self, stream):
		# https://stackoverflow.com/a/21912744
		# ToDo: Try to include corresponding line numbers from yaml file
		#       See https://stackoverflow.com/questions/13319067/parsing-yaml-return-with-line-number
		self.counter = {'order': -1} # helps us have the same order as in original yaml file

		yaml.SafeLoader.add_constructor(
			yaml.resolver.BaseResolver.DEFAULT_MAPPING_TAG,
			self._construct_mapping)

		template_entries = yaml.load(stream, yaml.SafeLoader)

		# Inject the key for each template entry (too much hassle to figure out
		# how to do it inside the loader)
		for k, v in template_entries.items():
			if isinstance(v, TemplateEntry):
				v.name = k

		return template_entries

	def _resolve_links(self, data):
		"""
		For a yaml file with formatting like this: ::

		   a:
			 template: 'foo/bar'
		   b:
			 template: '@a/xyz'

		Replace @ links with the corresponding template value.
		There might be a way to do this with proper yaml, but couldn't find it and
		need to get this working.
		"""
		# This method needs to be on TemplateLoader, not on the individual
		# TemplateEntry instance, as we need access to all values in template in
		# order to resolve the links
		
		for i in range(1, 100): # while any('@' in str(pair[1]) for )
			# Iter through data until all links have been resolved
			# FixMe: Make this recursive?
			# [str(entry) for entry in data.values()]
			if not any([entry._has_unresolved_links()
						for entry in data.values()
					   if isinstance(entry, TemplateEntry)]):
				break

			# This is a bit tricky: resolving links on top level entries is easy,
			# but we ALSO neeed to resolve links in template entries further down,
			# like in step_overrides, by using the resolved top level template
			# values. Just throw all sub entries into the same dict as the top
			# level ones, and hope all goes well.
			data = data.copy()
			for key, entry in data.copy().items():
				if entry.get('step_overrides', None):
					for step, step_data in entry['step_overrides'].items():
						if isinstance(step_data, (TemplateEntry, dict)) \
						   and 'template_string' in step_data.keys():
							key = ('%s_%s' % (key, step)).upper()
							data[key] = step_data

			for key, entry in data.items():
				resolved = None
				if isinstance(entry, (TemplateEntry, dict)):
					if entry['template_string'] and '@' in entry['template_string']:
						# Most entries fit this pattern, having a `template_string`
						# attr that needs to be resolved
						parsed_template_string = self._resolve_template_str(entry['template_string'], data)
						if parsed_template_string:
							entry['template_string'] = parsed_template_string
							entry._formatting_keys = entry._get_format_keys(parsed_template_string)
					else:
						# See if this contains a list of different path template
						# strings, like with `default_assetdirs` and `default_assetfiles`
						for k, v in entry.items():
							if isinstance(v, list):
								for i, list_item in enumerate(v):
									if isinstance(list_item, basestring) and '@' in list_item:
										parsed_template_string = self._resolve_template_str(list_item, data)
										if parsed_template_string:
											v[i] = parsed_template_string
		return data

	def _resolve_template_str(self, template_string, data):
		"""
		Takes a single template stringt -eg @versiondir/foo/@versionname and
		replaces all @links with the resolved values. This will usually be run
		multiple times on each entry, as all other entries in the template that
		are used as links here will need to be resolved first.
		"""
		tokens = template_string.split('/') # no no no - need a regex here
		for i, tok in enumerate(tokens):
			if tok.startswith('@'):
				link = tok.strip()[1:]
				tpl_property = data.get(link, data['properties'].get(link))
				if isinstance(tpl_property, TemplateEntry):
					if '@' in data[link].template_string:
						# linked entry has not been not resolved yet, so skip until next iteration
						resolved = False
						break
					tokens[i] = data[link].template_string
					resolved = True
				else:
					tokens[i] = tpl_property
					resolved = True

				if resolved:
					template_string = '/'.join(tokens)
				else:
					# never reached?
					return None
		return template_string

class _TemplateCache(object):
	template_versions = {} # type: dict[str, Template]

	@classmethod
	def get(cls, path):
		if path not in cls.template_versions:
			cls.add(path, _template_factory(path))

		return cls.template_versions[path]

	@classmethod
	def _get_template(cls, path):
		"""Unique name, for easier IDE navigation"""
		return cls.get(path)

	@classmethod
	def add(cls, path, template_instance):
		cls.template_versions[path] = template_instance

	@classmethod
	def clear(cls):
		cls.template_versions.clear()


def get_template(template=None, cached=True): # type: (str|float|int|None, bool) -> Template|_TemplateCache
	"""
	NOTE: Write this
	FIXME: The `template` argument is trying to fry way too many fish
	"""

	# FIXME: Why are we allowing this passthrough?
	if isinstance(template, _TemplateCache):
		from qshot import RAISE_HELL
		RAISE_HELL('TypeError _TemplateCache')
		return template

	# No template specified, offer the default version
	if template is None:
		template_path = config.Templates.template_default

	# Do some guesswork to locate the right template file. Failure is an option.
	else:
		template = str(template)
		template_path = ''

		if '/' in template or '\\' in template:
			template_path = os.path.normpath(template)
		elif template.endswith('.yml'):
			template_path = config._get_full_template_path(template)
		elif template.startswith('2020'):
			template_path = config.Templates.template_2020_0
		elif template in ('2020', '2020.0'):
			template_path = config.Templates.template_2020_0
		elif template in ('2023', '2023.0'):
			template_path = config.Templates.template_2023_0

	# No match
	if not template_path:
		raise ValueError('Unable to match `{}` to a known template'.format(template))

	# Supplied custom path doesn't exist
	elif not os.path.exists(template_path):
		raise FileNotFoundError('Cannot find template `{}`'.format(template_path))

	# Retrieve from cache
	if cached:
		return _TemplateCache._get_template(template_path)

	# Fresh copy
	else:
		return _template_factory(template_path)


def _template_factory(filepath='', template_text='', add_to_cache=True):
	"""
	Factory function that takes the path to a template (or template text)
	and returns a `Template` instance
	"""

	loader = TemplateLoader(filepath, template_text)
	template = Template(loader.template_entries)

	if filepath and add_to_cache:
		_TemplateCache.add(path=filepath, template_instance=template)

	return template