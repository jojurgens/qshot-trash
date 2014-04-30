#!/usr/bin/python
# -*- coding: utf-8-*-
#
from qshot.lib.error_handling import ERROR, error_handler

def a(*args, **kwargs):
	b(*args, **kwargs)

def b(*args, **kwargs):
	raise_hell(*args, **kwargs)

@error_handler('warn', True)
def raise_hell(*args, **kwargs):
	'''This function raises a ``NameError``. Nothing more.'''
	SILLY_STRING = u'æøå'
	print thisStringDoesntExist

if __name__=='__main__':
	#a(1,2,3,4, monkey=True)
	#import qshot.sql.helpers as sqh
	#sqh.execute('SELECT banana FROM swedish_pork')

	from qshot.sql.model import Project
	try:
		Project.find_one(Project.id==-1)
	except Exception as err:
		ERROR(err, 'warn', mail=True)
##	Project