# -*- coding: utf-8-*-
from __future__ import print_function
import time
import datetime as dt
import qshot
import qshot.api as api

class ComputerLoader(object):
	hosts = {}
	computers = {}

def load(conditions, query_name='', **xx):
	tm = time.time()
	conditions = conditions or {}
	if list(conditions.keys())==['conditions']:
		conditions = conditions['conditions']
	puters = api._gui_find('Computer', conditions, query_name=query_name)

	for puter in puters:
		if puter['human_readable_memory']=='0 Bytes':
			puter['human_readable_memory'] = ''

	return puters