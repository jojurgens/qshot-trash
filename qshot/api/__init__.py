RETURN_TYPE = 2
LAZY_EXECUTE = True

def find(*args, **kwargs):
    import qshot.api.find
    return qshot.api.find(*args, **kwargs)

def find_one(*args, **kwargs):
    import qshot.api.find
    return qshot.api.find_one(*args, **kwargs)


DEFAULT_PROJECT_COLUMNS = ('Project.id', 'Project.code', 'Project.status', 'Project.path_root',
                           'Project.name', 'Project.project_type', 'Project.technique')

class Keywords:
    is_ = 'is'
    isnot = 'is_not'
    is_not = isnot
    contains = 'contains'
    not_contains = 'not_contains'

    all_ = 'all'
    any_ = 'any'

    conditions = 'conditions'
    operator = 'operator'

    no_value = '$NULL'
    any_value = '$ANY'

    like_operators = ('startswith', 'not_startswith', 'contains',
                      'not_contains', 'endswith', 'not_endswith')


"""
	A ``condition`` is a ``condition_group`` dict, containing
	an ``operator`` and a ``condition_list``: ::

	    {'operator': 'and',
		'conditions': [['status', 'is', ['rdy']],
	                   ['usernames', 'is', [u'Jo']]]}

	A ``condition_list`` can contain other ``condition_group`` entries,
	or individual ``condition_expression`` lists:

	"""

_ASSETLIB_IGNORE = ('assetlib_demo', 'kutoppen', 'pelle2_animatic1', 'solan',
                    'big_buck_bunny', 'pelle1_KILL', 'sintel', 'test_project',
                    'solan2', 'solan', 'hakkebakke', 'dmt', 'DELETE',
                    'hakkebakke_pilot', 'mayarigs', 'matrevolusjon')

_ASSETLIB_CHAR_IGNORE = ('assetlib_demo', 'kutoppen', 'pelle2_animatic1', 'solan',
                         'big_buck_bunny', 'pelle1_KILL', 'sintel', 'test_project',
                         'solan2', 'solan', 'hakkebakke', 'dmt', 'DELETE',
                         'hakkebakke_pilot', 'mayarigs', 'matrevolusjon')
#from qshot.api._base import *
#from qshot.api.db import *
#from qshot.api.find import *