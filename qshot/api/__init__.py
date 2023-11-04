from __future__ import absolute_import as _absolute_import

from ._all import *
from ._all import _gui_find, _gui_find_one, _fnd, _create_note, _create_task
from .config import USE_API2


def repr_(entity):
	text = u"%s(code='%s', id=%s)" \
			  % (entity['entity_type'], entity['code'][:20], entity['id'])
	return text
