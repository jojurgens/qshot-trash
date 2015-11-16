import time, os, sys
RETURN_TYPE = 2
LAZY_EXECUTE = True
_TM_TOTAL = time.time()

def _print_time(x, tm):
	print '{0:<5} ({1:<5}): {2}'.format(str(round(time.time()-tm,3)).rjust(5),
		                              round(time.time()-_TM_TOTAL,3),
		                              x)
	return time.time()

tm = time.time()

try:
	import qshot
except:
	import imp
	x = os.path.dirname(__file__)
	while os.path.basename(x) != 'qshot':
		x = os.path.dirname(x)
	imp.load_module('startup', *imp.find_module('startup', [x])).startup()

import qshot.sql.model as model
import qshot.sql.model as m
tm = _print_time('sql.model', tm)

from _base import *
tm = _print_time('_base', tm)

import db
from db import ConnectionWrapper, connect, execute, batch_update
tm = _print_time('db', tm)

from query import *
import query
tm = _print_time('query', tm)

import query_condition
tm = _print_time('query_condition', tm)


##tm = _print_time('qshot.config', tm)
##from qshot.qt import QtGui,QtCore,Qt
##
##import qshot.icons2 as _qicons
##tm = _print_time('qshot.icons2', tm)
##
##import qshot.loggers as _loggers
##tm = _print_time('qshot.loggers', tm)
##
##import qshot.config as _CONFIG
##tm = _print_time('qshot.qt', tm)
##
##import qshot.configg.step_status_config as _step_status_config
##tm = _print_time('qshot.step_status_config', tm)
##
import qshot.config_tasks as _config_tasks
tm = _print_time('qshot.config_tasks', tm)


import find
from find import *
tm = _print_time('find', tm)
import entitylist
from entitylist import *
tm = _print_time('entitylist', tm)

import activity
import asset
import cache
import config
import gallery
import movie
import note
import playlist
import project
import retire
import requests
import sequence
import shot
import shotgroup
import take
import task
import user
import version
_print_time('rest of the shit', tm)

os = sys = time = x = AND = OR = NOT = DELETES = api_cache = 0
del(os, sys, time, x, AND, OR, NOT, DELETES, api_cache, tm, query_condition)

if __name__=='__main__':
	import qshot.lib.helpers as h
	print h.wordwrap(' '.join([x for x in sorted(globals().keys()) if not x.startswith('_')]))
##	for x in dir(all):
##		print x
##	import sys
##	print sys.argv
##
##	print find(*sys.argv[1:])