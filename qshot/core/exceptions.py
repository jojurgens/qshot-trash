
class Python3error(Exception):
	pass

class QshotError(Exception):
	pass
class ArgumentError(QshotError):
	pass
class UserError(QshotError):
	pass

class HandledError(QshotError):
	"""
	An error that has already been dealt with - meaning we can disregard
	any occurrences in error logs and similar
	"""
	pass

class DebugError(QshotError):
	pass

# Api/db errors
class CreateEntityError(QshotError):
	pass
class FindOneError(QshotError):
	pass
class FilterError(QshotError):
	pass
class DatabaseError(QshotError):
	pass
class UniqueNameError(QshotError):
	pass
class QueryError(QshotError):
	pass
class SchemaError(QshotError):
	pass
class NothingFoundError(QshotError):
	pass
class QueryRefactorError(QshotError):
	pass
class ValidationError(QshotError):
	pass
