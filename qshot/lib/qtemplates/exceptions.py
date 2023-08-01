class QTemplateError(Exception):
	'''Base class for all QTemplate specific exceptions'''

class ResolvePathError(QTemplateError):
	'''Path resolve has failed'''

class ResolveAssetError(ResolvePathError):
	'''To avoid confusion in the future, this path resolve has been raised from `resolve.asset`'''

class ResolveShotError(ResolvePathError):
	'''Path resolve for shot/footage/product has failed'''

class ResolveKeyError(QTemplateError):
	'''A key cannot be resolved/found in template'''

# TODO: Replace `pass` with docstring for the below

class MissingTemplateKey(QTemplateError):
	pass

class MissingTemplateValue(QTemplateError):
	pass

class UnknownArgs(QTemplateError):
	pass

class TemplateStringResolveError(QTemplateError):
	pass
