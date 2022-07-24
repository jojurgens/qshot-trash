# -*- coding: utf-8-*-
from __future__ import print_function

import os, sys
import logging

if 'maya' in sys.executable:
	import pymel.all as p
	import maya.cmds as mc
LOG = logging.getLogger(__name__)


##	def openFile(self, force=False, loadReferenceDepth='default', returnNewNodes=False, **kwargs):
##		'''Open this file in Maya.
##
##		:param str loadReferenceDepth:
##		  Used to specify which references should be loaded. Valid types are:
##
##		    * *default*: Use Maya preference setting.
##			* *all*: Load all references.
##			* *none*: Load no references.
##			* *topOnly*: Load top-level references only.
##
##		  When ``loadReference`` is *none*, only path validation is performed.
##		  This can be used to replace a reference without triggering reload.
##		:param bool force:
##		  Open the file without saving the current one first.
##		:param bool returnNewNodes:
##		  Return a list of new nodes added to the current scene.
##		:param str type:
##		  Set the type of this file.  By default this can be any one of: mayaAscii,
##		  mayaBinary, mel,  OBJ, directory, plug-in, audio, move, EPS, Adobe(R)
##		  Illustrator(R), image plug-ins may define their own types as well.
##		  Return a string array of file types that match this file.
##		'''
##		p.openFile(str(self), force=force, loadReferenceDepth=loadReferenceDepth,
##		           returnNewNodes=returnNewNodes, type=type)


def openFile(path):
	msg = "qload.openFile('%s')" % path
	print(msg); LOG.info(msg)
	if savePrompt()==0:
		return False

	# Maybe this fixes that Martina bug...

	msg = 'qload.openFile - create empty scene'
	print(msg); LOG.debug(msg)

	p.mel.eval('file -f -new')

	msg = 'qload.openFile - execute file open'
	print(msg); LOG.debug(msg)

