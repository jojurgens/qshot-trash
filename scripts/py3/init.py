# notes to self

"""
libfuturize.fixes.fix_raise OR lib2to3.fixes.fix_except
		try:
			print(a)
		except ValueError, NameError:

		becomes `except ValueError as NameError`
		should be `except (ValueError, NameError)`
"""

"""
seems six.reraise is equivalent to
from future.utils import raise_
but the fixer sometimes fucks up indentation,. so better to use reraise
"""