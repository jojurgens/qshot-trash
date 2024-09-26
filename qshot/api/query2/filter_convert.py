import os, sys
from copy import deepcopy

if __name__=='__main__':
    import time
    tm = time.time()
    import  qshot
    print('IMPORTED QSHOT in %s seconds' % (time.time()-tm))
    sys.path.insert(0, '../../')
    sys.path.insert(0, '.')
##    from lib.qdebug import black_print  # type: ignore
    import _testdata as testdata # type: ignore
    import helpers as qh # type: ignore
else:
    import qshot.api.query2._testdata as testdata


##from qshot.api._base import Operators
def is_single_clause_list(item): # item = subitem
    return (
        isinstance(item, list)
        and len(item) == 3
        and isinstance(item[0], str)
        and item[1] in Operators._operators
    )
def is_filterdict(item):
    return isinstance(item, dict) and 'conditions' in item

def convert_to_clause_dict(filter_list):
    """
    Converts a filter list to a clause dictionary.

    Args:
    filter_list (list): The filter list to be converted.

    Returns:
    dict: The converted clause dictionary.
    """ # ['or', [['edit_in', 'is', '22'], ['edit_out', 'is', 32]]]
    clause_dict = {'conditions': [], 'operator': 'all'}

    for item in filter_list:
        if isinstance(item, list) and item[0] == 'or':
            # Convert 'or' conditions
            or_conditions = []
            for subitem in item[1]:
                if isinstance(subitem, list) and subitem[0] == 'or':
                    converted = convert_to_clause_dict(subitem)['conditions']
                    or_conditions.extend(converted)
                elif is_single_clause_list(subitem):
                    or_conditions.append(subitem)
                else:
                    if is_filterdict(subitem):
                        or_conditions.append(convert_to_clause_dict(subitem))
                    else:
                        subitem
            clause_dict['conditions'].append({
                'conditions': or_conditions,
                'operator': 'any'
            })

        elif isinstance(item, list):
            # Wrap multiple conditions in a single list with 'all' operator
            ###clause_dict['conditions'].append({'conditions': item, 'operator': 'all'})

            # Convert 'or' conditions
            or_conditions = []
            for subitem in item:
                if isinstance(subitem, list) and subitem[0] == 'or':
                    converted = convert_to_clause_dict(subitem)['conditions']
                    or_conditions.append(converted)
                elif is_single_clause_list(subitem):
                    or_conditions.append(subitem)
                else:
                    if is_filterdict(subitem):
                        or_conditions.append(convert_to_clause_dict(subitem))
                    else:
                        subitem
            clause_dict['conditions'].append({
                'conditions': or_conditions,
                'operator': 'any'
            })


        elif isinstance(item, dict) and 'conditions' in item:
            # Handle explicit 'conditions' with specified 'operator'
            all_conditions = [subitem for subitem in item['conditions']]
            clause_dict['conditions'].append({'conditions': all_conditions, 'operator': item.get('operator', 'all')})
    return clause_dict

if __name__=='__main__':
    # Example usage
    filter_list2 = [
        ['or', [['a', 'is', '1'], ['b', 'is', 2]]],
        ['or', [['b', 'is', 2], ['a', 'is', '1']]],
        [['c', 'is', 2], ['d', 'is', '1']],
        [
            'or',
            [
                ['1a', 'is', 2],
                ['1b', 'is', '1'],
                ['or', [['2a', 'is', 'nice'], ['2b', 'is', 'pung']]],
                [
                    'or',
                    [
                        ['3a', 'is', '1'],
                        ['3b', 'is', 2],
                        ['or', [['4a', 'is', '1'], ['4b', 'is', 2]]],
                    ],
                ],
                {
                    'conditions': [['c', 'is', '3'], ['kk', 'is', 'foo']],
                    'operator': 'all',
                },
                ['or', [['d', 'is', 4], ['e', 'is', 5]]],
            ],
        ],
    ]

    clause_dict = convert_to_clause_dict(filter_list)
    pprint.pprint(clause_dict)


def convert_clause_dict_to_filter_list(clause_dict):
    """
    Converts a clause dictionary to a filter list.

    Args:
    clause_dict (dict or list): The clause dictionary to be converted.

    Returns:
    list: The converted filter list.
    """
    if isinstance(clause_dict, dict) and 'conditions' in clause_dict:
        operator = clause_dict['operator']
        conditions = clause_dict['conditions']
        if operator == 'all':
            return [convert_clause_dict_to_filter_list(cond) for cond in conditions]
        elif operator == 'any':
            return ['or', [convert_clause_dict_to_filter_list(cond) for cond in conditions]]
    elif isinstance(clause_dict, list):
        # This assumes that a list is already in filter list format
        return clause_dict
    else:
        raise TypeError("Input must be either a clause dictionary or a filter list")

if __name__=='__main__':
    import pprint
    # Example usage
    clause_dict = {
        'conditions': [
            {'conditions': [['a', 'is', '1'], ['b', 'is', 2]], 'operator': 'any'},
            {'conditions': [['b', 'is', 2], ['a', 'is', '1']], 'operator': 'any'},
            {'conditions': [['c', 'is', 2], ['d', 'is', '1']], 'operator': 'all'},
            {'conditions': [
                ['1a', 'is', 2],
                ['1b', 'is', '1'],
                {'conditions': [['2a', 'is', 'nice'], ['2b', 'is', 'pung']], 'operator': 'all'},
                {'conditions': [
                    ['3a', 'is', '1'],
                    ['3b', 'is', 2],
                    {'conditions': [['4a', 'is', '1'], ['4b', 'is', 2]], 'operator': 'any'}
                ], 'operator': 'all'},
                {'conditions': [['c', 'is', '3'], ['kk', 'is', 'foo']], 'operator': 'all'},
                {'conditions': [['d', 'is', 4], ['e', 'is', 5]], 'operator': 'all'}
            ], 'operator': 'any'}
        ],
        'operator': 'all'
    }

    filter_list = convert_clause_dict_to_filter_list(clause_dict)
    pprint.pprint(filter_list)