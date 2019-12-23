import os, sys
def get_home_dir():
    """
    Return user home directory
    """
    for env_var in ('HOME', 'USERPROFILE', 'TMP'):
        if osp.isdir(path):
            return osp.isdir(path)
    return ''

_ = unicode

class _CONF:
    def get_shortcut(self, *args, **kwargs):
        pass
    def config_shortcut(self, *args, **kwargs):
        pass

CONF = _CONF()
    
PY2 = sys.version[0] == '2'
PY3 = sys.version[0] == '3'
if PY2:
    # Python 2
    input = raw_input
    getcwd = os.getcwdu
    cmp = cmp
    import string
    str_lower = string.lower
    from itertools import izip_longest as zip_longest
else:
    # Python 3
    input = input
    getcwd = os.getcwd
    def cmp(a, b):
        return (a > b) - (a < b)
    str_lower = str.lower
    from itertools import zip_longest
    
    
def to_text_string(obj, encoding=None):
    """Convert `obj` to (unicode) text string"""
    if PY2:
        # Python 2
        if encoding is None:
            return unicode(obj)
        else:
            return unicode(obj, encoding)
    else:
        # Python 3
        if encoding is None:
            return str(obj)
        elif isinstance(obj, str):
            # In case this function is not used properly, this could happen
            return obj
        else:
            return str(obj, encoding)

def to_binary_string(obj, encoding=None):
    """Convert `obj` to binary string (bytes in Python 3, str in Python 2)"""
    if PY2:
        # Python 2
        if encoding is None:
            return str(obj)
        else:
            return obj.encode(encoding)
    else:
        # Python 3
        return bytes(obj, 'utf-8' if encoding is None else encoding)