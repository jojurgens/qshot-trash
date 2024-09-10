# pyright: reportUnusedImport=false

from __future__ import absolute_import
import os

import _qshot_bootstrap
_qshot_bootstrap.CustomImports.sqalchemy()

from ._sqlalchemy_imports import SQA_1_4, SQA_2, SQA_X
from . import config
from .helpers import (
	format_query, print_query, replace_sessions, execute_query,
	json_decode, json_encode, execute_query as sql_query, _QUERY_NAMES
)

def use_sqlite():
	os.environ['QSHOT_SQLITE'] = 'True'