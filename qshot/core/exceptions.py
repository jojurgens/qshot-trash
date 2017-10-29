class QshotError(Exception):
	pass
class ArgumentError(QshotError):
	pass
class UserError(QshotError):
	pass

class FUCK_THIS_SHIT(QshotError):
	pass
class DeprecationError(FUCK_THIS_SHIT):
	pass
class DebugError(FUCK_THIS_SHIT):
	pass

# Api/db errors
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
