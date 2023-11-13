from __future__ import absolute_import as _absolute_import
from .config import USE_API2
if USE_API2:
	from ..api2._all import *
	from ..api2._all import _gui_find, _gui_find_one, _fnd, _create_note, _create_task
else:
	from ._all import *
	from ._all import _gui_find, _gui_find_one, _fnd, _create_note, _create_task


def repr_(entity):
	text = u"%s(code='%s', id=%s)" \
			  % (entity['entity_type'], entity['code'][:20], entity['id'])
	return text
