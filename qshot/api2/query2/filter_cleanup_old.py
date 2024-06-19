import os, sys
from copy import deepcopy
if __name__=='__main__':
    os.environ['MEGA_OPTIMIZE_IMPORT_SPEED'] = '1'
    import time
    tm = time.time()
    import  qshot
    print('Imported qshot in %s seconds' % (time.time()-tm))

    sys.path.insert(0, '')
    import _testdata as testdata # type: ignore
    import helpers as qh # type: ignore
else:
    import qshot.api.query2._testdata as testdata


def comvert_str_clauses_to_list(filter_list):
    filter_list = deepcopy(filter_list)

    for i, item in enumerate(filter_list):
        if isinstance(item, str) and item!='or':
            splat = item.split(' ')
            filter_list[i] = splat
        elif isinstance(item, dict) and 'conditions' in item:
            item['conditions'] = comvert_str_clauses_to_list(item['conditions'])
        elif isinstance(item, list):
            if item[0] == 'or':
                filter_list[i] = ['or', []]
                clauses = item[1:]
                if len(clauses)==3 and clauses[1] in ('is', 'is_not'):
                    filter_list[i][1] = clauses
                else:
                    _do_stuff(filter_list, i, clauses)
            else:
                if len(item)==3 and item[1] in ('is', 'is_not'):
                    pass
                else:
                    _do_stuff(filter_list, i, item)
    return filter_list


def _do_stuff(filter_list, i, clauses):
    for clause in clauses:
        if isinstance(clause, list):
            if len(clause)==3 and clause[1] in ('is', 'is_not'):
                filter_list[i][1].append(clause)
            else:
                filter_list[i][1] = comvert_str_clauses_to_list(clause)
        else:
            filter_list[i][1].append(clause.split())

def test_old_1():
    convert_demofilters = comvert_str_clauses_to_list(testdata.DEMO_FILTERS)

    #black_print(testdata.DEMO_FILTERS)
    #print('\n---->\n')
    #black_print(convert_demofilters)

    assert convert_demofilters == testdata.DEMO_FILTERS_EXPECT

def test_old2():
    converted_filterlist = comvert_str_clauses_to_list(testdata.SHOT_FILTERS)
    assert converted_filterlist == testdata.SHOT_FILTERS_EXPECT

if __name__=='__main__':
    test_old_1()
    test_old2()
    print('Happy')