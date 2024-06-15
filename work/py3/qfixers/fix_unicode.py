from __future__ import absolute_import

from lib2to3 import fixer_base
from lib2to3 import fixer_util
from libmodernize import touch_import


class FixUnicode(fixer_base.BaseFix):
    run_order = 1
    PATTERN = "'unicode'"

    def transform(self, node, results):
        if fixer_util.is_probably_builtin(node):
            touch_import('qdebug.qsix', 'unicode', node)
