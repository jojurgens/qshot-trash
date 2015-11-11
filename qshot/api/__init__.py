import time
RETURN_TYPE = 2
LAZY_EXECUTE = True
_TM_TOTAL = time.time()

def _print_time(x, tm):
    print '{0:<4}/{1:<4}: {2}'.format(round(time.time()-tm,3),
                                      round(time.time()-_TM_TOTAL,3),
                                      x)
    return time.time()

tm = time.time()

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

import find
from find import *
import entitylist
from entitylist import *
tm = _print_time('find/entitylist', tm)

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
del(os, sys, time, x, AND, OR, NOT, DELETES, api_cache, tm)

if __name__=='__main__':
    import all
    for x in dir(all):
        print x
    import sys
    print sys.argv

    print find(*sys.argv[1:])