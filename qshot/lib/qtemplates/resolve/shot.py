import os
import re
import logging

from ..exceptions import ResolveShotError
from ..models import ResolveType, ResolveKeys, FootageResolveResult, ProductResolveResult
from .. import util, template, config
from . import helpers


LOG = logging.getLogger(__name__)


def resolve_footage(path, template_version=None): # type: (str, str|float|int|None) -> FootageResolveResult
	LOG.debug('Resolving footage with template `%s` from path: %s', template_version, path)

	path = util.normpath(path)
	if config.Expressions.filepath.match(path):
		path = os.path.dirname(path)

	project = helpers.resolve_project_entity(path)
	relative_path = helpers.remove_projectdir(path, project)
	project_path = path.replace(relative_path, '').rstrip('/')
	template_version = template_version or project['path_template']

	if not template_version:
		raise ResolveShotError('Unknown template version for project {} and no override was supplied by caller'.format(project))

	# TODO: Remove this guard once 2020 is supported...
	elif int(template_version) < 2023:
		raise ResolveShotError('Unsupported template version {}'.format(template_version))

	LOG.debug('Resolved project: %s', project)
	LOG.debug('Resolved relative path: %s', relative_path)

	parse_result = {}
	potential_keys = [
		'shot_workdir', # NOTE: most complex first
		'sequence_workdir'
	]

	for key in potential_keys:
		_template = template.get(
			key=key,
			template=template_version,
			path_only=False, # need TemplateEntry object
			seq=r'(?P<seq>q\d{3}\.\d)',
			step=r'?(?P<step>\w+)?',
			shot=r'(?P<shot>q\d{3}\.\d_s\d{3}\.\d)'
		) # type: template.TemplateEntry # type: ignore
		pattern = _template.path_raw # type: str # type: ignore
		shots_keyword = _template.parent.shots_root_name # type: str # type: ignore

		match = re.match(r'^{}$'.format(pattern), relative_path, re.MULTILINE)
		if match:
			parse_result = {k:v for k, v in match.groupdict().items()}
			if parse_result.get('step') == shots_keyword:
				LOG.debug('Preventing false positive on step="{}"'.format(shots_keyword))
				parse_result['step'] = None

			LOG.debug('Found match with key=%s and pattern=%s', key, pattern)
			LOG.debug(parse_result)
			break

	if not parse_result:
		raise ResolveShotError('Unable to reconcile path stub {} with any known footage template'.format(relative_path))

	sequence = parse_result.get('seq')
	shot = parse_result.get('shot')
	step = parse_result.get('step')
	assert sequence, 'Required match `sequence` is missing from parse result. Please report this'

	return FootageResolveResult(
		projectname=project['code'],
		projectdir=project_path,
		seq=sequence,
		shot=shot,
		step=step
	)

resolve_sequence = resolve_footage
resolve_shot = resolve_footage
resolve_workfile = resolve_footage


def resolve_product(path, template_version): # type: (str, str|float|int) -> ProductResolveResult
	LOG.debug('Resolving product with template `%s` from path: %s', template_version, path)

	# TODO: Remove this guard once 2020 is supported...
	if int(template_version) < 2023:
		raise ResolveShotError('Unsupported template version {}'.format(template_version))

	path = util.normpath(path)
	if config.Expressions.filepath.match(path):
		resolve_type = ResolveType.file
	else:
		resolve_type = ResolveType.directory

	LOG.debug('Resolve type is: %s', resolve_type)

	parse_result = {}
	potential_keys = {
		ResolveType.file: {
			'outputfile_full',
			'cachefile_full'
		},
		ResolveType.directory: [
			'output_versiondir',
			'cache_versiondir'
		]
	}

	# Recipe to regexify the tokenized template. Replacing `ResolveKeys` with appropriate capture groups
	# We can't inject these straight into the `template.get` method, because we need to get rid of
	# some file separators for optional keys.
	# This is admittedly confusing. Especially since the capture group names need to be unique, hence the {i} injections
	tokens = {
		'required': {
			ResolveKeys.rootdir: r'(?P<rootdir{i}>.+?)',
			ResolveKeys.step: r'(?P<step{i}>\w+?)',
			ResolveKeys.seq: r'(?P<seq{i}>q\d{{{version_padding}}}\.\d)',
			ResolveKeys.shot: r'(?P<shot{i}>q\d{{{version_padding}}}\.\d_s\d{{{version_padding}}}\.\d)',
			ResolveKeys.layer: r'(?P<layer{i}>\w+?)',
			ResolveKeys.version: r'(?P<version{i}>v\d{{{version_padding}}})',
			ResolveKeys.frame: r'(?P<frame{i}>\d{{{frame_padding}}})',
			ResolveKeys.ext: r'(?P<ext{i}>[\w<>\[\]#]{{1,}})'
		},
		'optional': {
			ResolveKeys.extra: r'(?P<extra{i}>{file_sep}\w+?)?',
			ResolveKeys.aov: r'(?P<aov{i}>{file_sep}\w+?)?',
			ResolveKeys.eye:r'(?P<eye{i}>{file_sep}\w+?)?'
		}
	}

	for key in potential_keys[resolve_type]:
		LOG.debug('Attempting template key: %s', key)

		_template = template.get(
			key=key,
			template=template_version,
			path_only=False, # need TemplateEntry object
			rootdir=ResolveKeys.rootdir,
			step=ResolveKeys.step,
			seq=ResolveKeys.seq,
			shot=ResolveKeys.shot,
			layer=ResolveKeys.layer,
			version=ResolveKeys.version,
			extra=ResolveKeys.extra,
			aov=ResolveKeys.aov,
			eye=ResolveKeys.eye,
			frame=ResolveKeys.frame,
			ext=ResolveKeys.ext

		) # type: template.TemplateEntry # type: ignore
		pattern = _template.path_raw # type: str # type: ignore
		file_sep = _template.parent.file_sep # type: str # type: ignore
		version_padding = _template.defaults.get('version_padding', 3) # type: int # type: ignore
		frame_padding = _template.defaults.get('frame_padding', 5) # type: int # type: ignore

		LOG.debug('Template pattern: %s', pattern)
		LOG.debug('Template props: file_sep=`%s`, version_padding=%s, frame_padding=%s', file_sep, version_padding, frame_padding)

		for token_category in tokens.keys():
			for key, expression in tokens[token_category].items():

				# If this is an "optional" parameter, include a leading file_sep in the replacement
				# This will be part of the optional capture group in the expressions
				if token_category == 'optional':
					search = '{sep}{key}'.format(sep=file_sep, key=key)
				else:
					search = key

				i=0
				while(search in pattern):
					# print('expr:', repr(expression))
					# print('i:', i)
					_expr = expression.format(
						i=i,
						version_padding=version_padding,
						frame_padding=frame_padding,
						file_sep=file_sep
					)
					pattern = pattern.replace(search, _expr, 1)
					i += 1

		LOG.debug('Regex pattern: %s', pattern)
		match = re.match(r'^{}$'.format(pattern), path, re.MULTILINE)
		if match:
			parse_result = {k:v for k, v in match.groupdict().items()}
			LOG.debug('Found match with key=%s and pattern=%s', key, pattern)

			# Inject product type (stored in defaults override): `output`, `cache`
			parse_result['type'] = _template.defaults.get('type') # type: ignore

			LOG.debug(parse_result)
			break

	if not parse_result:
		raise ResolveShotError('Unable to reconcile path {} with any known product template'.format(path))

	rootdir = parse_result.get('rootdir0')
	step = parse_result.get('step0')
	sequence = parse_result.get('seq0')
	shot = parse_result.get('shot0')
	layer = parse_result.get('layer0')
	version = parse_result.get('version0')
	extra = parse_result.get('extra0')
	aov = parse_result.get('aov0')
	eye = parse_result.get('eye0')
	frame = parse_result.get('frame0')
	ext = parse_result.get('ext0')

	assert rootdir, 'Required match `rootdir` is missing from parse result. Please report this'
	assert step, 'Required match `step` is missing from parse result. Please report this'
	assert sequence, 'Required match `sequence` is missing from parse result. Please report this'
	assert shot, 'Required match `shot` is missing from parse result. Please report this'
	assert layer, 'Required match `layer` is missing from parse result. Please report this'
	assert version, 'Required match `version` is missing from parse result. Please report this'

	return ProductResolveResult(
		resolve_type=resolve_type,
		rootdir=rootdir,
		step=step,
		seq=sequence,
		shot=shot,
		layer=layer,
		version=version,
		extra=[extra, aov, eye],
		frame=frame,
		ext=ext
	)

resolve_version = resolve_product
resolve_output = resolve_product
resolve_cache = resolve_product