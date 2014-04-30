#!/usr/bin/python
# -*- coding: utf-8-*-

import random
from qshot.qt import QtGui
from qshot.lib.qpath import Path

import sys
sys.path.insert(0, Path(__file__).parent.parent.str)
import gui
from _dependencies.dicts import sdict
import ui.editabletreemodel_ui as demoUi
sys.path.pop(0)


'''
import apps.maya.skin.all as skn
skn.skinAs()

import qshot.qgrid.demos.demo_shotgun as sg
reload(sg)
sg.qGunGui.launch(cache=False, groupBy='sg_sequence', sortBy='sg_cut_out')


import qshot.qgrid.demos.demo_iconList as ico
reload(ico)
ico.main()
'''

icons = []
for pth in (
    r'S:/pipeline/qScripts/qScripts_jj/qscripts/packages/gui/resources/fileicons',
##    r'S:/pipeline/qScripts/qScripts_jj/qscripts/packages/gui/resources/icons',
##    r'S:/pipeline/qScripts/qScripts_jj/qscripts/packages/gui/resources/shotgun/entities',
##    r'S:/pipeline/qScripts/qScripts_jj/qscripts/packages/gui/resources/shotgun/status'
    ):
	files = [p for p in Path(pth).walk(['*.jpg', '*.png', '*.gif'])]
	# walk fail
	for f in files:
		if any([ext in f for ext in ['.jpg', '.png', '.gif']]):
			icons.append(f)
	icons.sort()

def get_category(pth):
	if 'entities' in pth:
		return 'Shotgun Entity'
	if 'status' in pth:
		return 'Shotgun Status'
	if 'fileicons' in pth:
		return 'File Icon'
	if 'stuff2' in pth:
		return 'Stuff 2'
	if 'stuff' in pth:
		return 'Stuff 1'
	if 'blur/' in pth:
		return 'Blur'
	return 'Misc'

for i, icon in enumerate(icons):
	created = icon.created()
	modified = icon.modified()
	icons[i] = {
	    'path': icon,
	    'name': str(icon.name),
	    'category': get_category(icon),
	    'created': created.datetime,
	    'created_display': created.format('%A, %b. %d, %Y'),
	    'modified': modified.str,
	    'size': icon.size_pretty(),
	    'parent': str(icon.parent)
	}


def demoData():
	data = []
	for i, icon in enumerate(icons):
		row = []
		#for i in range(10):
		data.append({
		    'num': i,

		    'category': icon['category'],

		    'image': {'image': icon['path'],
		              'value': '',
		              'tooltip': str(icon)},

			'name': {
		        'value': icon['name'],
		        'cell': True,
		        'textColor': 'darkBlue'},

			'created': {
		        'value': icon['created'],
		        'tooltip': str(icon['created']),
		        'value_display': icon['created_display'],
		        'value_edit': icon['created'],
		        'cell': True
		    },

			'modified': icon['modified'],

			'size': {
		        'value': icon['size'],
		        'cell': True,
		        'align': 'right'
		    },

		    'dir': {
		        'value': icon['parent'],
		        'image': 'S:/pipeline/qScripts/qScripts_jj/qscripts/packages/gui/resources/icons/folder_open_16.png'}
		})
	return data

class IconList(gui.TreeGui):
	_app_id = ('qScripts','qTreeDemo2')
	name = 'Icons'

	def __init__(self, *args, **kwargs):
		self.setupWindow()
		gui.TreeGui.__init__(self, *args, **kwargs)

	def setupWindow(self):
		'''Must be called explicitely before TreeGui.__init__'''
		self.window = QtGui.QMainWindow(None)
		self.gui = demoUi.Ui_MainWindow()
		self.gui.setupUi(self.window)


def main():
	column_names =  ('num','category','image','name','created','modified','size','dir')
	columns = [{'name': c} for c in column_names]
	return IconList.launch(
	                 data=demoData(),
	                 #groupBy = 'category',
	                 columns=columns)

if __name__=='__main__':
	main()