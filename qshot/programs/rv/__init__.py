
class _AudioPath(unicode):
	def __new__(cls, value, hello):
		value = value.replace('\\', '/')
		return unicode.__new__(cls, value)

	def __init__(self, value, hello):
		assert value is not None
		self._hello = hello
		self._value = value.replace('\\', '/')

	def __repr__(self):
		return "<%s '%s' (%s)>" % (self.__class__.__name__,
								 self._value, self._hello)

	def __nonzero__(self):
		return self._value !=''

class _AudioOffset(int):
	def __new__(cls, value, hello):
		return int.__new__(cls, value or 0)
	def __init__(self, value, hello):
		self._hello = hello
	def __repr__(self):
		return '<%s %s (%s)>' % (self.__class__.__name__,
								 		int.__repr__(self), self._hello)
