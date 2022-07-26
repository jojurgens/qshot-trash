from __future__ import print_function
import os,sys,time
from qshot.qt import QtGui
from simpleGrid import setupView, dictReader
from qshot.qsix import range2


def _example1():
	headers = ['Name']
	data = [
	    {'value': 'char',
	     'children': sorted('billy bobby benny'.split(' '))},
	    {'value': 'prop',
	     'children': sorted(('chair table tv bed stuff gardenhose ladder '
	                         'dildo car revolver jekk'.split(' ')))},
	    {'value': 'set',
	    'children': [
	        {'value': 'house',
	         'children': sorted('chair table tv bed stuff'.split(' '))},
	        {'value': 'garden',
	         'children': sorted('gardenhose ladder dildo'.split(' '))},
	        {'value': 'garage',
	         'children': sorted('car revolver jekk'.split(' '))}]}]
	view = setupView(None, headers, data, dictReader)
	return view



def _example2():
	headers = ['Name', 'Type', 'Status']
	data = [
	    {'value': 'char',
	     'children': [
	         {'Name': 'Billy', 'Type': 'Char', 'Status': 'ip'},
	         {'Name': 'Bobby', 'Type': 'Char', 'Status': 'rdy'},
	         {'Name': 'Benny', 'Type': 'Char', 'Status': 'fin'}]
	     },
	    {'value': 'prop',
	     'children': sorted(('chair table tv bed stuff gardenhose ladder '
	                         'dildo car revolver jekk'.split(' ')))},
	    {'value': 'set',
	    'children': [
	        {'Name': 'House', 'Type': 'Set', 'Status': 'ip',
	         'children': sorted('Chair Table Tv Bed Stuff'.split(' '))},

	        {'Name': 'Garden', 'Type': 'Set', 'Status': 'apr',
	         'children': sorted('GardenHose Ladder Bucket'.split(' '))},

	        {'Name': 'Garage', 'Type': 'Set', 'Status': 'fin',
	         'children': sorted('Car Truck Bus Tractor'.split(' '))}]}]
	view = setupView(None, headers, data, 'fancy')
	return view


def _example3():
	headers = ['step']
	data = [
		{'value': 'Shot Steps',
		 'children': ('layout', 'block', 'anim', 'light', 'render', 'vfx', 'comp')
		 },
		{'value': 'Asset Steps',
		 'children': ('design', 'model', 'texture', 'shading', 'shapes', 'rig',
		              'skin', 'fur', 'cloth')}]
	view = setupView(None, headers, data, 'fancy')
	print('Im gonna crash now')
	return view

def _example4_dragon(xmlfile):
	headers = ['Key', 'Value']
	import time
	tm = time.time()
	import qshot.programs.dragon.untangle_xml as xml
	data = xml.extract(xmlfile)
	del(data['xml'])
	tm = round(time.time()-tm, 3)
	#import p# print
	# print p# print.pformat(data)
	# print tm

	view = setupView(None, headers, data)
	return view


def speedTest():
	for length in (100, 1000, 10000, 100000):
		tm = time.time()
		data = dict(('%05d'%i, i) for i in range2(length))
		view = setupView(None, headers, data, dictReader)
		view.resize(300, 200)
		header = view.header()
		header.resizeSection(0, 150)
		view.show()

def loremIpsum(sizes):
	sizes = sizes or (100, 1000, 10000, 30000)
	if not isinstance(sizes, (list,tuple)):
		sizes = (sizes,)
	views = []
	headers = ['Key', 'Value']
	import time, sys
	sys.path.append(r'C:\qvisten_pipeline\qshot-dev\external')
	from loremipsum import get_paragraph

	for length in sizes:
		lines = [get_paragraph(False) for i in range2(length)]
		tm = time.time()
		data = dict(('%05d'%i, lines[i]) for i in range2(length))
		view = setupView(None, headers, data, dictReader)
		view.resize(300, 200)
		header = view.header()
		header.resizeSection(0, 150)
		view.setWindowTitle('%i rows' % length)
		view.show()
		views.append(view)
		print('%i rows: %s sec' % (length, round(time.time()-tm, 3)))
		return views

if __name__=='__main__':
	app = QtGui.QApplication([])
	views = loremIpsum(7000)
	app.exec_()