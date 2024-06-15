from __future__ import absolute_import

from lib2to3 import fixer_base
from lib2to3 import fixer_util
from libmodernize import touch_import


class FixMap(fixer_base.BaseFix):
    run_order = 1
    PATTERN = "'map'"

    def transform(self, node, results):
        if fixer_util.is_probably_builtin(node):
            touch_import('qdebug.qsix', 'map2', node)
            node.replace(fixer_util.Name('map2', prefix=node.prefix))
