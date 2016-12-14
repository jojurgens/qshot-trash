import time, os, sys
RETURN_TYPE = 2
LAZY_EXECUTE = True

__prnt__ = False
if __prnt__:
	tm_TOTAL = time.time()
	def _print_time(x, tm):
		print '{0:<5} ({1:<5}): {2}'.format(str(round(time.time()-tm,3)).rjust(5),
			                                round(time.time()-tm_TOTAL,3),
			                                x)
		return time.time()

	tm = time.time()

import database_config as db
import MySQLdb
if __prnt__: tm = _print_time('MySQLdb', tm)

import sqlalchemy
if __prnt__: tm = _print_time('sqlalchemy', tm)

import qshot.sql._sqlalchemy_imports as sqa
if __prnt__: tm = _print_time('sqlalchemy all', tm)
del(sqlalchemy, sqa, MySQLdb)


import qshot.sql.session as _session
if __prnt__: tm = _print_time('sql.session', tm)

import qshot.sql.events as events
if __prnt__: tm = _print_time('sql.events', tm)

if __prnt__: import qshot.sql.base as _base
if __prnt__: tm = _print_time('sql.base', tm)

import qshot.sql.model as m
import qshot.sql.model as model
from qshot.sql.helpers import print_query, format_query
if __prnt__: tm = _print_time('sql.model', tm)

from _base import *
if __prnt__: tm = _print_time('api._base', tm)

import db
from db import *
if __prnt__: tm = _print_time('db', tm)

from query import *
import query
if __prnt__: tm = _print_time('query', tm)

import query_condition
if __prnt__: tm = _print_time('query_condition', tm)

import qshot.config_tasks as _config_tasks
if __prnt__: tm = _print_time('qshot.config_tasks', tm)


from find import *
if __prnt__: tm = _print_time('find', tm)

from entitylist_base import Entity, EntityList
import entitylist
from entitylist import *
if __prnt__: tm = _print_time('entitylist', tm)

import requests
#from requests import *
if __prnt__: tm = _print_time('requests', tm)

import config2
if 0:
	import entities.activity  as activity
	import entities.asset     as asset
	import entities.cache     as cache
	import entities.gallery   as gallery
	import entities.movie     as movie
	import entities.note      as note
	import entities.playlist  as playlist
	import entities.project   as project
	import util.retire        as retire
	import entities.publish   as publish
	import entities.sequence  as sequence
	import entities.shot      as shot
	import entities.shotgroup as shotgroup
	import entities.take      as take
	import entities.task      as task
	import entities.user      as user
	import entities.version   as version
else:
	import activity
	import asset
	import cache
	import gallery
	import movie
	import note
	import playlist
	import project
	import retire
	import publish
	import sequence
	import shot
	import shotgroup
	import take
	import task
	import user
	import version

if __prnt__: _print_time('REST OF THE SHIT', tm)
if __prnt__: print 'Imported api in %s seconds' % round(time.time()-tm_TOTAL, 3)

os = sys = time = x = AND = OR = NOT = DELETES = api_cache = tm = __prnt__ = 0
del(os, sys, time, x, AND, OR, NOT, DELETES, api_cache, tm, query_condition, __prnt__)


##if __name__=='__main__':
##	print find('Shot',projectname='odd')
##if __name__=='__main__':
##	import qshot.lib.helpers as h
##	print h.wordwrap(' '.join([x for x in sorted(globals().keys()) if not x.startswith('_')]))
####	for x in dir(all):
####		print x
####	import sys
####	print sys.argv
####
####	print find(*sys.argv[1:])