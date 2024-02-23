from __future__ import print_function
import os
import re
import sys
import string
import logging

from qshot import Path
# from . import util
from . import config
from . import exceptions as exc

if sys.version_info.major==3:
	basestring = str # Relax, I'm a doctor
	unicode = str # Mega nice!
	long = int # So glad to be rid of stupid long in py 3


# Trigger on filenames with a trailing orphaned dash -> ../some-asset-.mb
# Allowing for alphanum in extension, but no punctuation and underscore (eg. \w)
# Additionally, allow for <>[]# in extension, anticipating templating keys in resolver/etc
# like <ext>, [ext] or #ext
TRAILING_DASH_OR_DOT_PATTERN = re.compile(r'^(.+?)[-\.]{1,}(\..+?)?\.?(\.[a-zA-Z0-9<>\[\]#]{1,})$', flags=re.MULTILINE)
DOUBLE_DASH_PATTERN = re.compile(r'-{2,}')

LOG = logging.getLogger(__name__)


class Template(object):
	def __init__(self, template_entries): # type: (dict) -> None
		# This class is kind'a dict-like, with methods like keys() and values()
		# and __iter__() We store the order entries are declared in the template
		# text, so that iterating the class etc returns things in the same order
		# as in the original template
		self._properties = template_entries.pop('properties')

		for entry in template_entries.values():
			if isinstance(entry, TemplateEntry):
				entry.parent = self

		self.__dict__.update(template_entries)
		sort1 = sorted((v._order, k)
					   for k, v in template_entries.items())
		self._keys = [x[1] for x in sort1]

		# ToDo: Possibly pass template defaults here and have each TemplateEntry
		# inherit them. That way, we can init Template with projectdir='/foo'
		# and then reuse that value in TemplateEntry.format(), so we don't have
		# to pass that explicitely every time

	@property
	def properties(self): # type: () -> dict[str,str]
		return self._properties

	@property
	def path_sep(self): # type: () -> str
		sep = self.properties.get('path_sep')
		assert sep
		return sep

	@property
	def file_sep(self): # type: () -> str
		sep = self.properties.get('file_sep')
		assert sep
		return sep

	@property
	def separators(self):
		return (self.path_sep, self.file_sep)

	@property
	def asset_root_name(self): # type: () -> str
		val = self.properties.get('asset_root_name')
		assert val
		return val

	@property
	def footage_root_name(self): # type: () -> str
		val = self.properties.get('footage_root_name')
		assert val
		return val

	@property
	def shots_root_name(self): # type: () -> str
		val = self.properties.get('shots_root_name')
		assert val
		return val

	@property
	def output_root_name(self): # type: () -> str
		val = self.properties.get('output_root_name')
		assert val
		return val

	@property
	def cache_root_name(self): # type: () -> str
		val = self.properties.get('cache_root_name')
		assert val
		return val

	@property
	def keys(self):
		'''NOTE: This for some reason is not working at runtime. Consider self._keys directly'''

		return self._keys

	def __iter__(self):
		# Makes it possible to iterate all template entries in the order they
		# were declared in the original template file/text
		for k in self._keys:
			if not k.startswith('_'):
				yield self.__dict__[k]

	def __repr__(self):
		address = str(hex(id(self)).upper().replace('X', 'x'))[0:-1]
		if 'template_path' in self._properties:
			name = '(%s) ' % os.path.split(self._properties['template_path'])[-1]
		else:
			name = ''
		return ("<%s %sat %s>" % (self.__class__.__name__, name, address))

	def get(self, key, projectdir='', step='', strict=True, **args):
		return get(key, projectdir=projectdir, step=step, strict=strict, **args)

	def __getitem__(self, key):
		return self.__dict__[key]


class _NonetyNone(object):
	"""
	Debug helper, to separate values that are None because user passed
	None, and those that are None because they were initually set to that
	"""
	def __bool__(self):
		return False
	__nonzero__ = __bool__ # py3 - do we need the old one?
	def __repr__(self):
		return '<NONE>'
	def __getstate__(self):
		return _NONE
	def __setstate__(self):
		return _NONE
_NONE = _NonetyNone()


class TemplateEntry(object):
	"""
	Represents a single root level entry in the yaml template. For example,
	an entry like this: ::

	  projectdir:
		  template: '{mount}/{projectdir}'
		  entity_type: Project
		  type: folder

	is turned into a :class:`.TemplateEntry` with the same attributes - template,
	entity_type, type, etc - as well as the resolved template string. ::

		>>> ptl = TemplateEntry(0, [('template', '{projectdir}/assets/{type}/{asset}'),
		...                         ('entity_type', 'Asset'),
		...                         ('type', 'folder')])
		>>> ptl.template
		'{projectdir}/assets/{type}/{asset}'
		>>> ptl.format(projectdir='/movie', type='char', asset='bobbyBang')
		Path(u'/movie/assets/char/bobbyBang')

	This class should not be called directly. Use :meth:`.get`
	""" # fixme: Check if this doc string is up to date

	def __init__(self, order, pairs):
		"""
		``order`` helps us preserve the order of entries fron the yaml file
		``pairs`` are key/value tuples extracted from the yaml file
		"""
		self._order = order
		"""Helps us preserve the order of entries in the yaml file."""

		self.template_version = _NONE # gonna set to None, _NONE just for debug

		self.template_string = _NONE
		"""The `template` entry in each template definition in the Yaml
		template, with internal links marked by @ replaced with resolved values
		from the template This is normally a combination of path elements and
		formatting placeholders."""

		self.template_raw = _NONE
		"""The original text of the `template` value in each template entry in
		the Yaml file. This still has internal links marked by @ - whereas
		`self.template_string` represents the final template used for formatting
		the path"""

		self.type = _NONE
		self.entity_type = _NONE
		self.defaults = _NONE
		self.doc = _NONE
		self.name = _NONE

		self._keys = []
		"""List of public attributes on each instance of this class. Ensures
		that values are returned in the same order they were declared in the
		template Yaml file. """

		for i, pair in enumerate(pairs):
			pairs[i] = list(pair)
			if pairs[i][0]=='template':
				# The yaml template string is named `template`, but we use
				# `template_string` here, to avoid using the word `template`
				# everywhere. The `template_string` will be modified when resolving
				# links, so we store the original yaml string as `template_raw`
				pairs[i][0] = 'template_string'
				self._keys.append('template_string')
				self._keys.append('template_raw')
			else:
				self._keys.append(pairs[i][0])

		self.defaults = {
			'extra': ''
		}
		self.ignore = [] # type: list[str]
		self.step_overrides = {}
		self.parent = None # type: Template|None

		# Do we want to store yaml parser pairs?. Maybe it just gets confusing
		# and people wonder what it's there for. Serves no purpose once template
		# has been parsed - but maybe use it to reconstruct original yaml text -
		# at least for testing
		self._pairs = pairs
		"""Internal yaml parsing stuff."""

		if 'template_string' in self._keys:
			self._keys.insert(0, 'path')
			self.path = None # type: Path|None

		for k, v in pairs:
			# FixMe: Should we add all formatting keys to each TemplateEntry,
			# or just those that actually exist in the template definition?
			self.__dict__[k] = v
		
		# At this point in the TemplateEntry's creation process, `template_string`
		# is still the original raw yaml entry, which may contain links that
		# need to be resolved once we have loaded the entire template. 
		
		# This will be done by `template_load.TemplateLoader._resolve_links()`
		# after all initial TemplateEntry objects have been created. 
		# Once the template links have been resolved, we'll be able to set
		# `self._formatting_keys` as well.
		self._formatting_keys = []		
		self.template_raw = self.template_string
		self.path_raw = None

	def __repr__(self):
		try:
			address = str(hex(id(self)).upper().replace('X', 'x'))[0:-1]
			name = self.__dict__.get('name', '')
			template_string = self.__dict__.get('template_string', '')
			text = '<TemplateEntry'
			if name:
				text += ' %s' % name
			if template_string:
				text += " '%s'" % template_string
			return "%s at %s>" % (text, address)
		except:
			return super(TemplateEntry, self).__repr__()

	def __str__(self):
		if self.template_string:
			return self.template_string
		else:
			return 'TemplateEntry'

	def __getitem__(self, key):
		return self.__dict__[key]

	def __setitem__(self, key, value):
		if key not in self._keys:
			raise NameError(key)
		self.__dict__[key] = value

	def __contains__(self, key):
		return key in self._keys

	def help(self, print_=True):
		"""Print any doc entry found in the yaml template definition."""
		doc = (self.doc + '\n') if getattr(self, 'doc', None) else '' # type: ignore
		text = "%sTemplate: '%s'" % (doc, self.template_string)
		if print_:
			print(text)
		else:
			return text

	_memo = object()
	def get(self, key, default=_memo):
		"""Dict-like method"""
		if key in self.__dict__:
			return self.__dict__[key]
		elif default is not self._memo:
			return default
		else:
			raise KeyError(key)

	def _to_dict(self, recursive=True):
		"""Hackadoodledey"""
		data = self.__dict__.copy()
		for k in ('_keys', '_order', '_pairs'):
			data.pop(k)
		for k, v in data.copy().items():
			if v==_NONE:
				data.pop(k)
			if isinstance(v, TemplateEntry):
				data[k] = dict(zip(v.keys(), v.values()))
		return data # defaults step_overrides

	def keys(self):
		"""
		Dict like method (Python 2 style) which returns list of class attributes
		that correspond to keys in the yaml template definition. Keys are
		returned in the order they were defined in the source template."""
		return self._keys

	def items(self):
		return [(k, self.__dict__[k]) for k in self._keys]

	def values(self):
		return [self.__dict__[k] for k in self._keys]

	def pop(self, key):
		value = self.__dict__.pop(key)
		self._keys.remove(key)
		return value

	def format(self,
	           projectdir = '',
	           rootdir	  = '',
	           step		  = None,
	           asset	  = None,
	           type		  = None, # hnggghh - maybe use assettype?
	           variant	  = None,
	           version	  = None,
	           ext		  = None,
	           seq		  = None,
	           shot		  = None,
	           layer	  = None,
	           aov		  = None,
	           framenum	  = None,
	           frame	  = None,
	           strict	  = True,
	           custom_template =False,
	           **kwargs
		):
		"""
		Applies Python string formatting to `self.template_string`.
		Returns the formatted template text as a QPath instance.
		"""
		if not config.Misc.allow_unknown_formatting_keys:
			# FixMe: Disallow unkown kwargs unless user explicitely tells us to
			# allow it This currently makes using template2020 a pain in the
			# assfile, so gonna deal with this later
			if kwargs and strict and not custom_template and self.template_version:
				raise exc.UnknownArgs(', '.join(kwargs))

		# Dynamic runtime automagic. Now, THIS is the way to get things done!
		args = {k: v for k, v in locals().copy().items()
				if k not in ('self', 'strict', 'secret_debug_hack')}
		args['projectdir'] = projectdir
		args.update(kwargs)

		# Deal with framenum<->frame compat
		# If user supplied both... well, interesting choice, good luck
		_frame = args.get('frame')
		_framenum = args.get('framenum')
		if _frame and not _framenum:
			args['framenum'] = _frame
		elif _framenum and not _frame:
			args['frame'] = _framenum

		# We nornally use the expanded template_string found on `self`, but will
		# use the step specific override if it has been defined
		# For example, if the template looks like this:
		#     foo:
		#         template: /foo
		#         step_overrides:
		#             rig:
		#                 template: /bar
		# ...then the result will be '/foo', unless the given step is 'rig',
		# in which case the result will be '/bar'
		if self.step_overrides.get(step, {}).get('template_string', None):
			template_string = self.step_overrides[step]['template_string']
		else:
			template_string = self.template_string

		if template_string is _NONE or not template_string:
			# See if this is a list of per-step options,
			# like default_assetdirs or default_assetfiles.
			# FixMe:
			#   figure out a name for this kind of entry
			#   smarter way of detecting that it is indeed a step/list
			list_values = self.get(step, getattr(self, 'default', None))
			if list_values:
				return [self._do_formnatting_stuff(x, args) for x in list_values] # type: ignore
			elif list_values==[]:
				return []
			else:
				raise exc.TemplateStringResolveError(
					"%s - No list values found for step '%s' and no default"
					" values found in template definition" % (self.name, step))
		return self._do_formnatting_stuff(template_string, args)

	def _do_formnatting_stuff(self, template_string, args):
		# * Validate passed args
		# * Insert defaults OR step override where user hasn't specified anything
		# * Raise Exception if any wrongness found
		args2, missing, no_value = self._get_args(args, template_string)

		if missing:
			raise exc.MissingTemplateKey(
				"{entry_name}: Missing value{s} '{missing}' to format string '{tpl}'"
				.format(entry_name = self.name,
						s = 's' if len(missing)>1 else '',
						missing = "', '".join(missing),
						tpl = template_string
				   ))
		if no_value:
			raise exc.MissingTemplateValue(
				"{entry_name}: Value{s} not set for format key{s} '{keys}'"
				" - required to format template string '{tpl}'"
				.format(entry_name = self.name,
						s = 's' if len(no_value)>1 else '',
						keys = "', '".join(no_value),
						tpl = template_string)
				)
		if '{version}' in template_string:
			# Quick'n Dirty Qvisten Style (tm)
			args2['version'] = self._expand_version_numbers(args2.get('version'))

		if '{frame}' in template_string or '{framenum}' in template_string:
			args2['frame'] = self._expand_frame_numbers(args2.get('frame'))
			args2['framenum'] = self._expand_frame_numbers(args2.get('framenum'))

		if '{frame}' in template_string and 'frame' in args2:
			# If frame number argument is string ('001', '%03d' etc), leave unchanged.
			# If it's is a number, simply pad it with 5.
			if isinstance(args2['frame'], (int, long, float)):
				args2['frame'] = '%05d' % args2['frame']

		# Do a standard str.format on the template string with passed args
		formatted_str = template_string.format(**args2)

		# Strip the first slash if result is a relative path - or things will
		# blow up on Linux
		if formatted_str.startswith('/') and not args.get('projectdir') and not args.get('rootdir'):
			formatted_str = formatted_str[1:]

		# Get rid of double dashes and dots. This can occur if an optional keyword
		# is missing from the middle of a template entry. This will not be caught by
		# the trailing pattern below
		formatted_str = DOUBLE_DASH_PATTERN.sub('-', formatted_str)

		# Remove orphaned trailing dashes, if applicable.
		# This is primarily intended to clean up the '...-{extra}.{ext}' formatting,
		# which results in a trailing dash if no value is provided for the optional `extra` field
		match = TRAILING_DASH_OR_DOT_PATTERN.match(formatted_str)
		if match:
			# Expression groups capture everything EXCEPT the offending dash
			# Just join them all back together
			formatted_str = ''.join([x for x in match.groups() if x])

		self.path_raw = formatted_str
		self.path = Path(formatted_str) ## type: qshot.lib.qpath.Path

		# Store this template instance on the path object.
		# Is there any point in doing that?
		self.path._template_entry = self # type: ignore
		return self.path

	def _get_args(self, args, template_string):
		"""
		Check the template string against the args that have been passed by
		user to see if anything is missing - and if any required values are `None`.
		"""
		found, missing, none = {}, [], []
		defaults = self.defaults # have this available locally so it'll be visible in RollBar reports
		ignore = self.ignore
		step_overrides = self.step_overrides # ditto
		step = args['step']

		# Figure out what keys are actually required for the formatting to work
		# For example '{foo}/{bar}' --> ['foo', 'bar']
		# This is mainly so that we can raise more detailed exceptions listing
		# ALL missing keys rather than just on the first missing value when
		# str.format() is called
		format_keys = self._get_format_keys(template_string)
		for k in format_keys:
			# See if a default definition exists for key, OR a step-specific
			# override. These will be used if nothing specified in args. Step
			# ovverides take precedence over defaults
			default = defaults.get(k) # type: ignore
			if step \
			   and step in step_overrides \
			   and step_overrides[step].get(k, None) not in (None, _NONE):
				default = step_overrides[step][k]

			if k in args:
				if k in ignore and default:
					found[k] = default
				elif args[k] in (None, '', _NONE):
					# Empty arg value - we allow this with projectdir, for
					# cases where user wants a relative path. For any other args,
					# check  if a default value has ben set in the template.
					# If not, add to list of none values
					if k=='projectdir' or k=='rootdir':
						found[k] = ''
					elif k in defaults:
						found[k] = default
					else:
						none.append(k)
				else:
					found[k] = args[k]
			elif k in defaults:
				found[k] = default
			else:
				missing.append(k)

		missing = sorted(set(missing))
		none = sorted(set(none))
		return found, missing, none

	def _get_default(self, key, step):
		self

	def _get_format_keys(self, template_string):
		"""Returns list of formatting keys found in template string"""
		keys = []
		for foo in string.Formatter().parse(template_string):
			field_name = foo[1]
			if field_name is not None:
				keys.append(field_name)
		return keys

	# Helper methods
	def _expand_version_numbers(self, version):

		# No incoming value (except zero, which is plausibly allowed)
		if not version and version != 0:
			version = self.defaults['version'] # type: ignore

		# long/float -> int
		elif isinstance(version, (long, float)):
			version = int(version)

		# Allow non-numeric pasthrough
		if not isinstance(version, int):
			return version

		# Obviously we should use printf formatting here, like {:0>3}, but
		# zfill is cleaner, since we need to use the value set in
		# `self.defaults['padding']`
		# Getting a whole lot of bugs with 2020 template, so just hack it
		verion_padding = self.defaults.get('version_padding', 3)
		version_number_pad = str(version).zfill(verion_padding) # type: ignore
		return 'v' + version_number_pad

	def _expand_frame_numbers(self, frame):

		# Numeric
		if isinstance(frame, (int, float)):

			# float -> int
			if isinstance(frame, float):
				frame = int(frame)

			return str(frame).zfill(self.defaults['frame_padding']) # type: ignore

		# Empty
		elif not frame:
			return ''

		# Passthrough
		else:
			return frame

	def _parse_shotname(self, shotname):
		"""
		Placeholder, not in use yet. Lazy ass hack that extracts seq - and
		optionally episode - from a shotname, so that we don't have to pass all
		three all the time"""
		ep, seq = None, None
		tokens = shotname.split('_')
		if len(tokens)==2:
			seq = tokens[0]
		elif len(tokens)==3:
			ep = tokens[0]
			seq = tokens[1]
		else:
			raise Exception('Oh, I dont know')
		return ep, seq

	def filter(self, key):
		found = []
		for k, entry in self.items():
			if hasattr(entry, 'key'):
				found.append(entry)
		return found

	def pprint(self):
		import pprint
		pprint.pprint(self.__dict__)

	def _has_unresolved_links(self):
		if self.template_string:
			return '@' in self.template_string # type: ignore
		else:
			for k, v in self.__dict__.items():
				if isinstance(v, list) and any(['@' in x for x in v]):
					return True
		return False


# ------------------------------------------------------------------------------

def _resolve_all(entity_type, template, echo=False, **args):
	"""Helper function that resolves all template entries using passed args"""
	if isinstance(entity_type, basestring):
		entity_type = [entity_type]
	resolved = {}
	space=' '*25
	for k, tpl in template.items():
		if not hasattr(tpl, 'entity_type'):
			pass
		elif (isinstance(tpl, TemplateEntry)
			  and tpl.entity_type in entity_type):
			try:
				tpl.format(**args)
			except KeyError as err:
				print('Resolve error: %s\n' % (tpl, repr(err)))
			resolved[k] = tpl.path
			if echo:
				if 'steps' in tpl._keys:
					print('\n{k:.<25}{tpl.template}'
						  '\n{space}{tpl.template_raw}'
						  '\n{space}{tpl.path}'
						  '\n{space}{tpl.steps}'
						  '\n{space}parent: {tpl.parent}'
						  '\n{space}        {tpl.PARENT}'
						  .format(**locals()))
				else:
					print('\n{k:.<25}{tpl.template}\n{space}{tpl.path}'.format(**locals()))
	return resolved

def _get_all_keys(template):
	"""
	Helper function that returns list of all formatting keys used in a
	template - eg {asset}, {step}, {layer} and so on."""
	from . import template_load # avoid circular
	template_instance = template_load.get_template(template)
	keys = []
	for what, value in template_instance.__dict__.items():
		if isinstance(value, TemplateEntry):
			keys.extend(value._get_format_keys(value.template_string))
	return sorted(set(keys))


def get(key, # type: str

        # common template values
        projectdir	  = _NONE, # type: str | None | _NonetyNone
        rootdir	      = _NONE, # type: str | None | _NonetyNone
        step	      = _NONE, # type: str | None | _NonetyNone
        version	      = _NONE, # type: int | str | None | _NonetyNone
        ext	          = _NONE, # type: str | None | _NonetyNone
        extra	      = _NONE, # type: str | None | _NonetyNone

        # assset values
        asset	      = _NONE, # type: str | None | _NonetyNone
        type	      = _NONE, # type: str | None | _NonetyNone
        variant	      = _NONE, # type: str | None | _NonetyNone

        # sequence/shot values
        seq	 	      = _NONE, # type: str | None | _NonetyNone
        shot	      = _NONE, # type: str | None | _NonetyNone
        layer	      = _NONE, # type: str | None | _NonetyNone
        aov	 	      = _NONE, # type: str | None | _NonetyNone
        framenum      = _NONE, # type: int | str | None | _NonetyNone
        frame	      = _NONE, # type: int | str | None | _NonetyNone # alias for `framenum`

        # non-template stuff
        path_only	  = True,
        strict	 	  = True,
        template	  = None, # type: str|float|int|Template|None
        template_text = '',
        cached	      = True,
        custom_template = False,
        **kwargs
    ):
	# ToDo: Passing all formatting args explicitely is nice and tidy and
	# gives us code completion and PyLance magic. When everything is explicit,
	# it's easy to raise an exception when someone calls get() with the
	# wrong arguments.

	# BUT what about compatibility with older templates that use different
	# formatting keys? Do we add them explicitely to the function signature,
	# or just pass them, quietly through kwargs?

	# If - for example - we change `type` in template2020 to `assettype` in
	# template2023, it will be confusing as hell to have both arguments
	# available above.

	from . import template_load # avoid circular

	if kwargs.get('variation'):
		# Backwards compatibility hack to make this work with Qload/Qshot
		# will be removed no later than February 10 2023, for realz!
		# Edit: Will be removed September 2023, promise!
		variant = kwargs.pop('variation')

	kwargs.update(**locals())
	[kwargs.pop(k) for k in (
		'key', 'kwargs', 'template', 'template_text',
		'path_only', 'strict', 'template_load'
	)]

	# Remove _NONE instances from kwargs
	for k in [x for x in kwargs.keys()]:
		if kwargs[k] == _NONE:
			#LOG.debug('Removing unused arg `%s`', k)
			kwargs.pop(k)

	# debug printing ...................................................
	"""
	_print_args = []
	for k, v in kwargs.items():
		if k not in ('key', 'custom_template', 'projectdir') and not (k,v)==('cached', True):
			if isinstance(v, basestring):
				_print_args.append("%s='%s'" % (k, v))
			else:
				_print_args.append("%s=%s" % (k, v))
	msg = "qtemplates.get('%s', '%s', %s)" % (key, projectdir, ', '.join(_print_args))
	if 'dev' in __file__.lower():
		print(msg)
	else:
		LOG.debug(msg)
	"""
	# ..................................................................

	if template_text:
		# User passed a custom template as text, so use that instead of
		# reading a template.yml fil
		template_instance = \
			template_load._template_factory(template_text=template_text) # type: Template
	elif isinstance(template, Template):
		# user passed an already instanced template, so just use that
		template_instance = template # type: Template
	else:
		load_result = template_load.get_template(template, cached)
		assert isinstance(load_result, Template), 'Template load failed'
		template_instance = load_result

	result = template_instance[key] # type: TemplateEntry

	if '{ext}' in str(result.template_string) and not ext:
		# See if we can figure out file extension from template's
		# `filetype_defaults` entry. It is rather hard to always pass the
		# correct file extension, as the caller (Qshot, Qload etc) has no way of
		# knowing what the default file type for various steps should be
		filetypes = template_instance.filetype_defaults.get(key, {}) # type: ignore
		default_ext = filetypes.get(step, filetypes.get('default'))
		if default_ext:
			kwargs['ext'] = default_ext

	result.path = result.format(secret_debug_hack='foo-barf', **kwargs)

	if path_only:
		# TemplateEntry.format # just Wing being stupid
		return result.path
	else:
		return result

_get_value = get # Try to use this internally, which makes it easier to find usages
