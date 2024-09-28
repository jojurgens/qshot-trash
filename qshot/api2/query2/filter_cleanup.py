"""


# qshot3

find('User', [
		['status', 'is' 'active'],
		['info', 'is_not', 'Service User']
	]
)

find('User', {
	'conditions': [
		['status', 'is' 'active'],
		['info', 'is_not', 'Service User']
	],
	'operator': 'any'
	}
)
# .....................................................

# qshot4
find('User', [
	['or', [
		['status', 'is' 'active'],
		['info', 'is_not', 'Service User']
	]]]
)


find('User', [
	['or', [
		'status is active',
		'info is_not "Service User"'
	]]]
)
"""

from copy import deepcopy
import helpers as qh # type: ignore

ECHO = False


def convert_strclause_to_listclause(filter_list, level=0, copy=True, echo=ECHO):
    """::

       >>> convert_strclause_to_listclause(
       ...     [['or', ['a is 1', ['b', 'is', 2]]]]
       ... )
       [['or', [['a', 'is', '1'], ['b', 'is', 2]]]]

       >>> convert_strclause_to_listclause(
       ...    ['or', ['a is 1', ['b', 'is', 2]]]
       ... )
       ['or', [['a', 'is', '1'], ['b', 'is', 2]]]

       >>> convert_strclause_to_listclause(
       ...     {'conditions': ['c is 3', 'kk is foo'], 'operator': 'all'}
       ... )
       {'conditions': [['c', 'is', '3'], ['kk', 'is', 'foo']], 'operator': 'all'}

       >>> convert_strclause_to_listclause([
       ...     ['foo', 'is', 'bah'],
       ...     'bang is boom',
       ...     {'conditions': ['c is 3', 'kk is foo'], 'operator': 'all'},
       ... ])
       [['foo', 'is', 'bah'], ['bang', 'is', 'boom'], {'conditions': [['c', 'is', '3'], ['kk', 'is', 'foo']], 'operator': 'all'}]

        """
    if copy:
        filter_list = deepcopy(filter_list)

    if isinstance(filter_list, dict) or (
        filter_list[0] == 'or'
        and isinstance(filter_list[1], (list, tuple))
        and len(filter_list) == 2
        ):
        filter_list = [filter_list]
        return_first_list_item = True
    else:
        return_first_list_item = False

    space = '    ' * level if level else ''
    recursion_args = {'level': level+1, 'copy': False, 'echo': echo}
    levelstr = 'L%i -' % level

    for i, item in enumerate(filter_list):
        qh.debug_print('{}{} doing element {} of {}: {}...'.format(
            space, levelstr, i, len(filter_list), item), echo
        )
        if isinstance(item, dict):# and 'conditions' in item:
            qh.debug_print('{space}{levelstr} item is dict, recursing... ({item})'.format(**locals()), echo)
            item['conditions'] = convert_strclause_to_listclause(
                item['conditions'], **recursion_args
            )
        elif isinstance(item, list):
            if item[0]=='or':
                qh.debug_print('{space}{levelstr} start new OR clause on {item}'.format(**locals()), echo)
                if not isinstance(item[1], list):
                    raise ArithmeticError(
                        'Filter format error - second element must be list: %s' % item
                    )
                if not len(item)==2:
                    raise ArithmeticError(
                        'Filter format error - to many elements in list: %s' % item
                    )
                assert len(item)==2, 'Filter fornmat error on %s' % item[1]
                # easy to make error here:
                # ['or', ['a', 'is', 1], ['b', 'is', 2]]
                # should have been ['or', [['a', 'is', 1], ['b', 'is', 2]]]
                # fixme: raise here. Trying to magically convert it is just gonna make things buggier for now
                convert_remainder = convert_strclause_to_listclause(
                    item[1], **recursion_args
                )
                filter_list[i] = ['or', convert_remainder]


            elif qh.is_single_clause_list(item):
                filter_list[i] = item
                qh.debug_print('{space}{levelstr} happy ball: {item}'.format(**locals()), echo)

            else:
                qh.debug_print('{space}{levelstr} dig into list on "({item}"'.format(**locals()), echo)
                recursy = convert_strclause_to_listclause(
                    item, **recursion_args
                )
                filter_list[i] = recursy
                qh.debug_print('{}{levelstr} finished OR clause; got: "{}"'.format(space + '  ', recursy), echo,)

        elif isinstance(item, str):# and item!='or':
            assert item != 'or'
            splat = item.split(' ')
            filter_list[i] = splat
            _highlighted = qh.highlight_item_in_list(filter_list, i)
            qh.debug_print(
                '{space}{levelstr} str to list: "{item:}": split -> {splat}, add to list[{i}] - result {_highlighted}'
                .format(**locals()), echo
            )

    if return_first_list_item:
        assert len(filter_list) == 1
        return filter_list[0]
    else:
        return filter_list

if __name__=='__main__':
    from filter_cleanup_tests import DEMO_FILTERS
    convert_strclause_to_listclause(DEMO_FILTERS, echo=True)