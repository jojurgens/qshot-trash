RETURN_TYPE = 1

"""
	A ``condition`` is a ``condition_group`` dict, containing
	an ``operator`` and a ``condition_list``: ::

	    {'operator': 'and',
		'conditions': [['status', 'is', ['rdy']],
	                   ['usernames', 'is', [u'Jo']]]}

	A ``condition_list`` can contain other ``condition_group`` entries,
	or individual ``condition_expression`` lists:

	"""

#from qshot.api._base import *
#from qshot.api.db import *
#from qshot.api.find import *