from . import merge
if 'dev' in __file__:
    reload(merge)
merge_qshot_qore_hours = merge.merge_qshot_qore_hours