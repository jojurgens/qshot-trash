from qshot.lib.qtemplates import util
from qshot.lib.qtemplates.exceptions import ResolvePathError


class ResolveKeys:
	asset = '<asset>'
	type = '<type>'
	step = '<step>'
	variant = '<variant>'
	version = '<version>'
	extra = '<extra>'
	ext = '<ext>'


class ResolveResult(object):
	def __str__(self):
		return self.__repr__()

	def __repr__(self):
		return '{cls}({vars})'.format(
			cls=self.__class__.__name__,
			vars=vars(self)
		)


class AssetResolveResult(ResolveResult):
	def __init__(
			self,
			projectname, # type: str
			projectdir=None, # type: str|None
			asset=None, # type: str|None
			typ=None, # type: str|None
			step=None, # type: str|None
			variant=None, # type: str|None
			version=None, # type: str|None
			extra=None, # type: str|None
			ext=None # type: str|None
	):
		super(AssetResolveResult, self).__init__()

		self.projectname = projectname
		self.projectdir = projectdir
		self.asset = asset
		self.type = typ
		self.step = step
		self.variant = variant
		self.version = version
		self.extra = extra
		self.ext = ext

	def is_valid(self, require_variant=True, require_version=False, require_extra=False, require_ext=False):
		'''Ensure that this object is considered valid. Meaning that it has populated values
		for all required properties.

		The optional properties are `variant` and `version`. Not all lookups will be able
		to match these -- because not all templates require `variant`, and not all asset
		scenarios are applicable for `versions`.

		Args:
			require_variant (bool, optional): Require `variant` to be matched? Defaults to True.
			require_version (bool, optional): Require `version` to be matched?. Defaults to False.
			require_extra (bool, optional): Require `extra` to be matched?. Defaults to False.
			require_ext (bool, optional): Require `ext` (extension) to be matched?. Defaults to False.

		Returns:
			bool: True if valid, False if not
		'''

		requirements = [
			self.asset,
			self.type,
			self.step
		]

		if require_variant:
			requirements.append(self.variant)

		if require_version:
			requirements.append(self.version)

		if require_extra:
			requirements.append(self.extra)

		if require_ext:
			requirements.append(self.ext)

		# We want to check these values for `None`, not use falsy comparisons
		return not util.contains_none(requirements)

	def resolve_token(self, template_value, output_value, strict=True): # type: (str, str, bool) -> None
		'''Compare a given token against ResolveKeys, and store `output_value`
		to the corresponding class property if a match is found.

		Additionally if `strict` mode is enabled, ensure that all unknown token values
		match the output value counterpart. This will let you fail on processing for a
		path that has incorrectly named *constant* folders, like `dev`/`asset`/`pub` etc.

		Without `strict` mode, these will simply be ignored because they are not tokenized
		template parameters.

		NOTE: The filename.ext portion is completely ignored in this lookup. This may become
		an issue at some point, but all current templates are completely identifiable from the
		folder structure alone.

		Args:
			token_lookup (str): Template/token value, eg: the value that came from `template.get` after tokenizing
			output_value (str): Output value if a match is found, eg: the value that came from incoming path after tokenizing
			strict (bool, optional): Strict lookup as per description above. Defaults to False.

		Raises:
			ResolvePathError: Token mismatch or  in strict mode
		'''

		def ensure_identical_values(a, b, type_desc='value'): # type: (str, str, str) -> None
			if a.lower() != b.lower():
				raise ResolvePathError('{} mismatch in strict mode: `{}` != `{}`'.format(
					type_desc.capitalize(),
					a,
					b
				))

		# Empty entry. Can plausibly happen if template defines `whatever<SEP><SEP>more_stuff` or similar
		if template_value == '':
			return

		if template_value == ResolveKeys.asset:
			if self.asset is None:
				self.asset = output_value
			elif strict:
				ensure_identical_values(self.asset, output_value)

		elif template_value == ResolveKeys.type:
			if self.type is None:
				self.type = output_value.lower()
			elif strict:
				ensure_identical_values(self.type, output_value)

		elif template_value == ResolveKeys.step:
			if self.step is None:
				self.step = output_value.lower()
			elif strict:
				ensure_identical_values(self.step, output_value)

		elif template_value == ResolveKeys.variant:
			if self.variant is None:
				self.variant = output_value
			elif strict:
				ensure_identical_values(self.variant, output_value)

		elif template_value == ResolveKeys.version:
			if self.version is None:
				self.version = output_value
			elif strict:
				ensure_identical_values(self.version, output_value)

		elif template_value == ResolveKeys.extra:
			if self.extra is None:
				self.extra = output_value
			elif strict:
				ensure_identical_values(self.extra, output_value)

		elif template_value == ResolveKeys.ext:
			if self.ext is None:
				self.ext = output_value
			elif strict:
				ensure_identical_values(self.ext, output_value)

		# No known token matches. If we're in strict mode, ensure word-match
		# This is mean to apply to path- or file-level constants like `asset`, `dev`, `pub`, etc
		elif strict:
			ensure_identical_values(template_value, output_value, 'token')

	def __str__(self):
		return self.__repr__()

	def __repr__(self):
		return '{}(projectname={}, projectdir={}, asset={}, typ={}, step={}, variant={}, version={}, extra={}, ext={})'.format(
			self.__class__.__name__,
			self.projectname,
			self.projectdir,
			self.asset,
			self.type,
			self.step,
			self.variant,
			self.version,
			self.extra,
			self.ext
		)

	def __eq__(self, o):
		if not isinstance(o, type(self)):
			return False

		return bool(
			self.projectname == o.projectname and
			self.asset == o.asset and
			self.type == o.type and
			self.step == o.step and
			self.variant == o.variant and
			self.version == o.version and
			self.extra == o.extra and
			self.ext == o.ext
		)

	def __ne__(self, o):
		return not self.__eq__(o)