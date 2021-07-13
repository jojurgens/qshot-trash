# -*- coding: utf-8-*-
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

	# Frode: er vell bare om attributter skal være short name eller long name i fila som lagers,
	# 0 er short, 1 er long.  p er vell antall desimaler i tall, default er vell 17. kan ikke se en option for f
	command = ('file -f -options "v=0;p=17;f=0"  -ignoreVersion  -typ "{ma_mb}" -o "{path}"'
			   .format(path=path, ma_mb='.mayaBinary' if path.endswith('.mb') else 'mayaAscii'))
	print(command); LOG.info(command)
	p.mel.eval(command)

	msg = 'qload.openFile - done'
	print(msg); LOG.debug(msg)
	return True

# Original openFile function suddenly died on me.
# Original command is in C:\Program Files\Autodesk\Maya2018\scripts\others\performFileAction.mel, line 874
"""
def openFile(path):
	'''Uses Maya's standard ``performFileAction``, so that all
	preferences are respected (reference loading, for example)'''

	#;addRecentFile("N:/kutoppen2/asset/prop/bucket/model/bucket_model.mb", "mayaBinary");

	# We should use savePrompt, which won't ask to save if scene is empty,
	# but we're using default Maya open functionality (performFileAction),
	# so Maya will ask no matter what

	# FIXME: This isnt used much anymore, and should be replaced by QLoad equivalent command
	## savePrompt()
	LOG.info("Open scene: %s" % path)
	path = path.replace('\\','/')
	operationMode = 'Open' # "Import" "Open" Reference

	# Use default Maya open functionality (performFileAction) so that referencing
	# settings are observed. Should refactor this so that we dont't have to rely
	# on Maya's function
	saveOperationMode = p.melGlobals.get('gv_operationMode', 'string')
	p.melGlobals.set('gv_operationMode', operationMode.capitalize()) # huh?
	try:
		print("p.mel.performFileAction('%s', 1, '')" % path)
		result = p.mel.performFileAction(path, 1, '')
	except p.core.language.MelError as err:
		from fnmatch import fnmatch
		if fnmatch(err.message, '*Plug-in, "*", was not found on MAYA_PLUG_IN_PATH*'):
			# We get these all the time. Pretend like nothing happened
			result = 1
		else:
			raise type(err), err, sys.exc_info()[2]
	p.melGlobals.set('gv_operationMode', saveOperationMode) # is this necessary?
	return result
"""



def savePrompt(ignoreEmptyScene=True):#checkNeedSaving=True, checkIsEmpty=True):
	"""Save command that behaves just like standard save in Maya gui. Checks if
	scene needs saving, then asks user if he wants to save. Does Svn Save/commit
	where applicable.

	Unlike Maya, this does not ask about saving when scene is empty (meaning it
	has four cameras and less than 100 nodes)."""
	if ignoreEmptyScene and isEmptyScene():
		#print "Scene is empty."# Don't bother saving"
		LOG.debug("Scene is empty.")# Don't bother saving")
		return 2

	needsSave = p.mel.eval('file -q -modified')
	if not needsSave:
		LOG.debug("Scene doesn't need saving")
		return 2
	else:
		LOG.debug("Scene needs saving")
		sceneName = p.sceneName() or 'untitled scene'
		ask = p.confirmDialog(t='Save Changes',
				              m='Save changes to %s?' % sceneName,
				              b=['Save','Don\'t Save', 'Cancel'],
				              defaultButton='Save',
				              cancelButton='Cancel'
				              )
		if ask=='Cancel':
			LOG.debug('qload.savePrompt: Cancel')
			print('qload.savePrompt: Cancel')
			return 0
		elif ask=='Don\'t Save':
			LOG.debug('qload.savePrompt: Don\'t Save')
			print('qload.savePrompt: Don\'t Save')
			return 2
		else:
			LOG.debug('qload.savePrompt: Do Save')
			print('qload.savePrompt: Do Save')
			p.mel.FileMenu_SaveItem()

			if not p.sceneName():
				# user probably cancelled saving new file
				return 0
			return 1


def isEmptyScene():
	'''Checks if current scene is empty - ie it only contains 4 cameras and at
	most 100 nodes.'''
	return len(mc.ls(transforms=True))==4 and len(mc.ls())