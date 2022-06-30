from __future__ import absolute_import
import os, sys

from ._sqlalchemy_imports import SQA_1_4
from . import config
from .helpers import (format_query, print_query, replace_sessions,
					  _sq_exe as execute_query)

def use_sqlite():
	os.environ['QSHOT_SQLITE'] = 'True'