##try:
##    import api.query2._testdata as testdata # type: ignore
##    import api.query2.helpers as qh # type: ignore
##except:
##    import qshot.api.query2._testdata as testdata # type: ignore
##    import qshot.api.query2.helpers as qh # type: ignore

OPERATORS = [
    'between', 'conditions', 'contains', 'custom_search', 'endswith',
    'operator', 'is', 'is_not', 'larger', 'larger_or_equal', 'not_between', 'not_contains',
    'not_endswith', 'not_startswith', 'on', 'on_date', 'smaller', 'smaller_or_equal', 'startswith'
]

ECHO = True
def debug_print(msg, echo):
    if echo:
        print(msg)

def is_single_clause_list(item): # item = subitem
    return (
        isinstance(item, list)
        and len(item) == 3
        and isinstance(item[0], str)
        and item[1] in OPERATORS
    )
def is_filterdict(item):
    return isinstance(item, dict) and 'conditions' in item

def highlight_item_in_list(lst, index):  # type: (list, int) -> None
    lst = lst[:]
    lst[index] = '**%s**' % lst[index]
    return ' '.join(map(str, lst))