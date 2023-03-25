import re
import os
from qshot.api.entitylist import ProjectEntity

from . import project, helpers
from qshot.lib.qtemplates import template, template_load, config
from qshot.lib.qtemplates.models import ResolveKeys, AssetResolveResult
from qshot.lib.qtemplates.exceptions import ResolveAssetError, ResolveKeyError


def _resolve_project_entity(path): # type: (str) -> ProjectEntity|dict
	proj = project.resolve_project(path=path, entity=True) # type: ignore

	# if not isinstance(proj, ProjectEntity):
	# 	raise ResolvePathError('Unable to resolve QShot project from path: {}'.format(path))
	if not proj:
		raise ResolveAssetError('QShot project resolve for {} came back emtpy'.format(path))

	return proj # type: ignore


def remove_projectdir(path, proj=None, sanitize=True): # type: (str, ProjectEntity|None, bool) -> str
	'''Remove project dir/unc portion of the incoming path

	Eg: N:/whateverproject/feature/asset/char/billy/model/dev/billy_model.ma -> asset/char/billy/model/dev/billy_model.ma

	Args:
		path (str): The full asset path. Both PROJECTDIR or PROJECTUNC style paths are supported
			The extraction method is case-insensitive, while retaining the original `path` case output
		proj (ProjectEntity, optional): Supplied ProjectEntity to use for path lookups, if you already have it. Defaults to None
		sanitize (bool, optional): Do we need to normalize the incoming path? Defaults to True

	Raises:
		ResolveAssetError: Path could not be resolved, for a variety of reasons

	Returns:
		str: sliced path as per description above
	'''

	proj = proj or _resolve_project_entity(path)

	# Sanitize and create a lookup-ready lower case version of path
	path_sanitized = helpers.normpath(path) if sanitize else path
	path_lower = path_sanitized.lower()

	# Project root candidates
	proj_roots = (proj['path_root'], proj['path_unc'])

	# Remove matching project root from path, store in `delta`
	path_delta = None
	for p in proj_roots:
		_p = helpers.normpath(p).lower()
		if not _p in path_lower:
			continue

		# Since we're comparing a lower-case version of `path`,
		# we need to calculate the slice and extract it from the originally cased version
		idx = path_lower.index(_p)
		slice = len(_p) + idx
		path_delta = path_sanitized[slice:].strip('/')

		break

	if not path_delta:
		raise ResolveAssetError('Unable to fit project root inside given path `{}` with candidates: {}'.format(path_sanitized, proj_roots))

	return path_delta


def compare_path_to_template(path, template_key, template_version=None, proj=None, strict=True, sanitize=True): # type: (str, str, str|float|int|None, ProjectEntity|None, bool, bool) -> AssetResolveResult
	'''Compare a path to a given `template key` and attempt to extract the match

	Args:
		path (str): Full path to asset, eg: N:/whateverproject/feature/asset/char/billy/model/dev/billy_model.ma
		template_key (str): Template key, eg: asset_workfile
		template_version (str|float|int, optional): Template version to target. Defaults to None,
			which means it will be looked up in project entity from database
		proj (ProjectEntity, optional): Supplied ProjectEntity to use for path lookups, if you already have it. Defaults to None
		strict (bool, optional). Strict match? Defaults to True
		sanitize (bool, optional): Do we need to normalize the incoming path? Defaults to True

	Raises:
		ResolveAssetError: Path could not be resolved, for a variety of reasons

	Returns:
		AssetResolveResult: The resolve result, automatically validated against template tokens
			However, you may want to confirm the individual members to ensure all the required keys were matched
			for your use-case. Eg: if the template doesn't offer `version`, but you're relying on it,
			you may have a problem. Probably a big one.
	'''

	if sanitize:
		path = helpers.normpath(path)

	# Remove project directory to extract a relative asset path
	proj = proj or _resolve_project_entity(path)
	relative_path = remove_projectdir(path, proj)
	project_path = path.replace(relative_path, '').rstrip('/')

	template_version = template_version or proj['path_template']

	# Generate a relative target-template (without projectdir)
	relative_template = template.get(
		key=template_key,
		template=template_version,
		asset=ResolveKeys.asset,
		type=ResolveKeys.type,
		step=ResolveKeys.step,
		variant=ResolveKeys.variant,
		version=ResolveKeys.version,
		extra=ResolveKeys.extra,
		ext=ResolveKeys.ext,
		path_only=True
	).str # type: ignore , # NOTE: extracts `str` from `Path`

	# Fetch template-defined separators
	tmp = template_load.get_template(template=template_version, cached=False)
	if not isinstance(tmp, template.Template):
		raise ResolveAssetError('Failed to load blank template with version `{}`'.format(template_version))

	path_sep = tmp.path_sep
	file_sep = tmp.file_sep

	# Split paths into tokens
	path_tokens = relative_path.split(path_sep)
	template_path_tokens = relative_template.split(path_sep)

	# Length mismatch here means we have a hierarchy issue
	if strict and len(template_path_tokens) != len(path_tokens):
		raise ResolveAssetError('Unable to reconcile path stub {} with template {}. Hierarchy depth mismatch'.format(relative_path, relative_template))

	# Require `asset` (or similar keyword) to anchor both objects
	elif template_path_tokens[0].lower() != path_tokens[0].lower():
		raise ResolveAssetError('Target path begins with keyword `{}`, but we were expecting `{}`'.format(path_tokens[0], template_path_tokens[0]))

	result = AssetResolveResult(projectname=proj['code'], projectdir=project_path)
	last_iter = len(template_path_tokens) - 1
	for i, token in enumerate(template_path_tokens):

		# Does the target path have this slice?
		if len(path_tokens) <= i:
			break

		# Filename part of string? Last token + general match against a filename.ext expectation
		filename_match = None
		if i == last_iter:
			filename_match = config.Expressions.filename.match(path_tokens[i])

		# Process filename tokens
		if filename_match:

			# Extract extension from regex match
			result.ext = filename_match.group(2)

			# Tokenize the bare filename and corresponding template
			file_tokens = filename_match.group(1).split(file_sep)
			template_file_tokens = os.path.splitext(token)[0].split(file_sep)

			for _i, _token in enumerate(template_file_tokens):

				# Does the target path have this slice?
				if len(file_tokens) <= _i:
					break

				result.resolve_token(_token, file_tokens[_i], strict=strict)

		# Process path tokens
		else:
			result.resolve_token(token, path_tokens[i], strict=strict)

	# If we've allowed non-strict matching, we may be ins a situation where we
	# haven't resolved the file extension because of hierachy mismatch
	if not strict and not result.ext:
		result.ext = os.path.splitext(relative_path)[-1].strip('.') or None

	# Validate result
	is_valid = result.is_valid(
		require_variant=ResolveKeys.variant in relative_template,
		require_version=ResolveKeys.version in relative_template,
		# require_extra=ResolveKeys.extra in relative_template, # NOTE: Can't automatically require `extra` because it's usually optional
		require_ext=ResolveKeys.ext in relative_template
	)

	if not is_valid:
		raise ResolveAssetError('Unable to completely resolve the target path {}. What we got was: {}'.format(relative_path, result))

	return result


def _find_correct_key(template_version, potential_keys):
	# all_keys = template._get_all_keys(template_version)
	all_keys = template_load.get_template(template=template_version)._keys # type: ignore

	for key in potential_keys:
		if key in all_keys:
			return key

	raise ResolveKeyError('Error finding keys in template: {}'.format(potential_keys))


def resolve_asset_workfile(path, template_version=None, strict=True): # type: (str, str|float|int|None, bool) -> AssetResolveResult
	'''Attempt to resolve the asset from a given workfile path

	Args:
		path (str): Full path to the asset workfile, eg: N:/whateverproject/feature/asset/char/billy/model/default/dev/billy-model-default.ma
		template_version (str|float|int, optional): Template version to target. Defaults to None, which means `lookup in db`
		strict (bool, optional). Strict match? Defaults to True.

	Raises:
		ResolveAssetError: Path could not be resolved, for a variety of reasons

	Returns:
		AssetResolveResult: The resolve result
	'''

	if config.Expressions.filepath.match(path):
		potential_keys=[
			'asset_workfile_full',
			'asset_workfile'
		]
	else:
		potential_keys=[
			'asset_workdir'
		]

	proj = _resolve_project_entity(path)
	template_key = _find_correct_key(
		template_version=template_version or proj['path_template'],
		potential_keys=potential_keys
	)

	return compare_path_to_template(
		path=path,
		template_key=template_key,
		template_version=template_version,
		proj=proj,
		strict=strict
	)


def resolve_asset_pubfile(path, template_version='', strict=True): # type: (str, str|float|int|None, bool) -> AssetResolveResult
	'''Attempt to resolve the asset from a given pubfile path

	Args:
		path (str): Full path to the asset pubfile, eg: N:/whateverproject/feature/asset/char/billy/model/default/pub/v001/billy-model-default-v001.mb
		template_version (str, optional): Template version to target. Defaults to '', which means `lookup in db`
		strict (bool, optional). Strict match? Defaults to True.

	Raises:
		ResolveAssetError: Path could not be resolved, for a variety of reasons

	Returns:
		AssetResolveResult: The resolve result
	'''

	if config.Expressions.filepath.match(path):
		potential_keys=[
			'asset_pubfile_full',
			'asset_pubfile'
		]
	else:
		potential_keys=[
			'asset_pubdir'
		]

	proj = _resolve_project_entity(path)
	template_key = _find_correct_key(
		template_version=template_version or proj['path_template'],
		potential_keys=potential_keys
	)

	return compare_path_to_template(
		path=path,
		template_key=template_key,
		template_version=template_version,
		proj=proj,
		strict=strict
	)