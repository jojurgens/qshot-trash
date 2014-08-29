import sys
import __main__
import os
from qshot import Path
import qshot.config as CONFIG
DONT_CREATE_IF_NO_TASK = False
"""
sys.path.append(r'C:\Users\joju\SkyDrive\pipeline\qscripts\qscripts_jj2\qscripts\packages\qshot\qshot_2_1')
import qshot.programs.maya.maya_overrides as maya_overrides
maya_overrides.performFileDropAction()
"""

if 'maya' in sys.executable:
	import pymel.all as p
else:
	class FakePymel(object):
		def createReference(self, path, namespace):
			print 'createReference', path, namespace
		def eval(self, text):
			print 'EVAL', text
		def confirmDialog(self, t, m):
			print 'COMFIRMDIALOG: %s\n%s' % (t, m)

	p = FakePymel()
	p.mel = FakePymel()


def performFileDropAction():
	"""Override drops from file system

	This little hack lets us drop entities from qShot, in order to open the
	corresponding asset or animation files in Maya. If the drop is a normal file,
	Maya will just use her default behaviour, which is to import the file.
	"""

	# Possible future functionality:
	# Add options for what to do when dragging ma/mb files into Maya, so user can
	# choose to reference or open the dropped file, rather than having it imported.
	# Add rollback

	# replace the default mel function
	p.mel.eval(r"""
	global proc int performFileDropAction (string $theFile){
		print ("ReceivedDrop: "+$theFile);
	    python("import qshot.programs.maya.maya_overrides as maya_overrides");
	    python("reload(maya_overrides)");
	    int $dropHack = python("qshotDrop(\"" + $theFile + "\")");
	    if ($dropHack){
		    return 0;
		}

		global string $gv_operationMode;

		string $save_gv_operationMode = $gv_operationMode;
		$gv_operationMode = "Import";
		int $result = performFileAction ($theFile, 1, "");
		$gv_operationMode = $save_gv_operationMode;

		return ($result);
	}
	""")

	# add the qshotDrop function to the global namespace
	__main__.qshotDrop = qshotDrop


"""
file -r -type "mayaBinary" -gl -loadReferenceDepth "all"
-mergeNamespacesOnClash false -namespace "amanda" -options "v=0"
"N:/knutsen/asset/char/amanda/amanda.mb";
"""



# file -import -type "OBJ" -rdn -mergeNamespacesOnClash false -rpr "amanda_model" -options "mo=1"  -pr -loadReferenceDepth "all" "N:/knutsen/asset/char/amanda/model/amanda_model.obj";
"""
asset actions refactor

def get_assetpath(self): 	# same as task.scratch
	import qshot.projectpaths.assetpath as assetpath
	reload(assetpath)
	assetdirs = []

	if len(self.selected) > 1:
		QtGui.QMessageBox.critical(self, 'Please only select only one row')
		return None, None, None, None

	asset = self.first.sourcedata
	if asset['entity_type']=='Task':
		from qshot.sql.model import Asset
		asset = Asset.find_one(Asset.id==asset['asset_id'])
		asset = asset.extract()
		task = self.first.sourcedata
		step = task['step']
	else:
		task = self.first.celldata.value
		if 'step' in self.first.columnConfig:
			step = self.first.columnConfig.step
		else:
			step = None # when loading from none-task cells


	# -------------------------
	if step=='proxy':
		step = 'model'
	if step=='sim':
		step = 'rig'

	fifi = assetpath.assetdir(asset['project_id'], asset['id'], step)
	return asset, task, step, fifi

def none_task_file_operations(self):
	import qshot.icons2 as qicons2
	import qshot.qt.qthelpers as qth
	qth.makeAction(self,
	               'Open Asset Folder',
	               lambda *x: explorer_loadCommand_fromEntityPage(self, 'open_rootdir'),
	               icon = qicons2.filetypes.folder)
	if 'maya' in sys.executable.lower():
		qth.makeAction(self,
			           'Create Reference',
			           lambda *x: explorer_loadCommand_fromEntityPage(self, 'reference'),
			           icon = qicons2.filetypes.mb)



def create_files(slef):
	import qshot.entities.task.page.scratch as task_scratch
	reload(task_scratch)
	task_scratch.create_shitbang(slef.parent(), slef.selected)

def file_operations_menu(self, parent_menu=None):
	import qshot.qt.qthelpers as qth
	import qshot.icons2 as qicons2

	parent_menu = parent_menu or self

	is_maya = 'maya' in sys.executable.lower()
	if self.first.sourcedata['entity_type']=='Task':
		task = self.first.sourcedata
		step = task['step']
	else:
		task = self.first.celldata.value
		step = self.first.columnConfig.step

	if DONT_CREATE_IF_NO_TASK and (not task or not task.get('asset_id')):
		def no_task_warning(*x):
			from qshot.qt import QtGui
			QtGui.QMessageBox.critical(self,
			                        'No task' + ['',' f232'][CONFIG.LOCATE],
			                        "Please create the task first",
			                        QtGui.QMessageBox.Ok)
		qth.makeAction(parent_menu, 'Open %s Folder' % step.capitalize(),
		               no_task_warning, icon = qicons2.filetypes.folder)

		qth.makeAction(parent_menu, 'Create Files && Folders',
		               no_task_warning, icon = qicons2.filetypes.folder)
		return

	# todo: should maybe hide this if not proper project
	#if task['projectname'] in ('solan','pe'knutsen':
	#	return

	if step=='proxy':
		step = 'model'
	if step=='sim':
		step = 'rig'

	if step not in ('design', 'texture', 'setdress'):
		qth.makeAction(parent_menu,
                   'Open %s master' % step.capitalize(),
                   lambda *x: explorer_loadCommand_fromEntityPage(self, 'open'),
                   icon = [qicons2.apps.maya, qicons2.filetypes.ma][is_maya])

		if is_maya:
			qth.makeAction(parent_menu,
				       'Create Reference',
				       lambda *x: explorer_loadCommand_fromEntityPage(self, 'reference'),
				       icon = qicons2.filetypes.mb)
			qth.makeAction(parent_menu,
				       'Open master in new Maya',
				       lambda *x: explorer_loadCommand_fromEntityPage(self, 'launch'),
				       icon = qicons2.apps.maya)
			self.addSeparator()

	qth.makeAction(parent_menu,
	               'Open %s Folder' % step.capitalize(),
	               lambda *x: explorer_loadCommand_fromEntityPage(self, 'open_folder'),
	               icon = qicons2.filetypes.folder)

	qth.makeAction(parent_menu,
               'Create Files && Folders',
               lambda *x: create_files(self),
               icon = qicons2.filetypes.folder)


def explorer_loadCommand_fromEntityPage(self, operation):
	from qshot.qt import QtGui

	asset, task, step, fifi = get_assetpath(self)
	print 'explorer_loadCommand_fromEntityPage', operation

	if operation == 'open':
		masterfile = fifi.master()
		if not masterfile.exists():
			QtGui.QMessageBox.critical(self.parent(),
			                'Error' + ['',' d231'][CONFIG.LOCATE],
			                "The default master file - %s - could not be found"%masterfile,
			        QtGui.QMessageBox.Ok)
		else:

##			QtGui.QMessageBox.information(self.parent(), 'Fuck Yeah',
##			                              masterfile,
##			                              QtGui.QMessageBox.Ok)

			if 'maya' in sys.executable.lower():
				explorer_load('open', [masterfile])
			else:
				explorer_load('launch', [masterfile])

	elif operation == 'reference':
		publishfile = fifi.published()
		if not publishfile.exists():
			QtGui.QMessageBox.critical(self.parent(), 'Error',
			            "The default published file - %s - could not be found",
			            QtGui.QMessageBox.Ok)
		else:
##			QtGui.QMessageBox.information(self.parent(),
##			                              'Fuck Yeah', publishfile,
##			                              QtGui.QMessageBox.Ok)
			explorer_load('reference', [publishfile])

	elif operation == 'open_folder':
		if Path(fifi, 'dev').exists():
			Path(fifi, 'dev').startfile()
		elif fifi.exists():
			fifi.startfile()
		else:
			QtGui.QMessageBox.critical(self.parent(),
			                           'Error' + ['',' 22op'][CONFIG.LOCATE],
			                           'No folder found',
			                           QtGui.QMessageBox.Ok)


	elif operation == 'open_rootdir':
		if fifi.exists():
			fifi.startfile()
		else:
			reply = QtGui.QMessageBox.question(self.parent(),
			            'Error' + ['',' tw72'][CONFIG.LOCATE],
			            'No folder found. \nDo you want to create %s now?' % fifi,
			            QtGui.QMessageBox.Yes | QtGui.QMessageBox.No,
			            QtGui.QMessageBox.No)
			if reply==QtGui.QMessageBox.Yes:
				import qshot.entities.task.page.scratch as task_scratch
				reload(task_scratch)
				task_scratch.create_shitbang_folders(fifi, [fifi], force_svn_add=True)


def explorer_loadCommand(self, fnames):
	from qshot import Path

	if fnames[0].endswith('.mb'):
		from qshot.qt import QtGui
		question = QtGui.QMessageBox.question(self,
                        'Load Maya File' + ['','2323d'][CONFIG.LOCATE],
				        'Maya MB files should never be altered. Do you want to reference it into the current scene instead?',
                        QtGui.QMessageBox.No | QtGui.QMessageBox.Yes,
                        QtGui.QMessageBox.Yes)
		if question==QtGui.QMessageBox.Yes:
			explorer_load('reference', fnames)
		else:
			print 'Suit yourself'
			explorer_load('open', fnames)
		return True

	elif fnames[0].endswith('.ma'):
		explorer_load('open', fnames)
		return True

	elif Path(fnames[0]).filetype == 'image':
		explorer_load('texPlane', fnames)
		return True


# file -import -type "OBJ" -rdn -mergeNamespacesOnClash false -rpr "amanda_model" -options "mo=1"  -pr -loadReferenceDepth "all" "N:/knutsen/asset/char/amanda/model/amanda_model.obj";

def explorer_load(operation, files):
	print "explorer_load('%s', %s)" % (operation, files)
	for path in [files[0]]:
		path = Path(path)
		if path.filetype == 'image':
			import apps.maya.tools.texPlate as texPlate
			reload(texPlate)
			texPlate.create(str(path))
			texPlate.TexPlate()

		elif operation=='launch':
				os.startfile(path)

		else:
			fileType = path.ext.lower()[1:]
			fileType = ('mayaBinary','mayaAscii')[fileType=='ma']
			loadReferenceDepth = 'all'
			mergeNamespacesOnClash = 'false'
			namespace = path.stem
			options = "v=0"

			if operation == 'reference':
				command = ('file -r -type "{fileType}" -gl '
					       '-loadReferenceDepth "{loadReferenceDepth}" '
					       '-mergeNamespacesOnClash false '
					       '-namespace "{namespace}" '
					       '-options "{options}" '
					       '"{path}"').format(**locals())
			else:
				import qshot.programs.maya.scene as scene
				save = scene.savePrompt()
				if save==0:
					return
				command = ('file -f '
				           '-options "{options}" '
				           '-typ "{fileType}" '
				           '-o "{path}"').format(**locals())

			p.mel.eval(command)
			print '-' * 80
			print 'qShot referenced %s' % path
			print command
			print '-' * 80

exporer_load = explorer_load
"""

def qshotDrop(mimedata):
	print 'DROP BUNNY'
	errors = []
	if mimedata.lower().split('.')[-1] in ('jpg','jpeg','png','iff','tif','tiff'):
		print 'IMAGE'
		import apps.maya.tools.texPlate as texPlate
		reload(texPlate)
		texPlate.create(mimedata)
		texPlate.TexPlate()
		return 1
	if 1:
		if mimedata.startswith('qshot'):
			print '\n', '-'*80
			print 'Received drop from qShot:'
			print mimedata
			x, entity_type, operation, args, entries = mimedata.split('|')
			entries = eval(entries)
			print entries
			commands = []
			for entry in entries:
				if entry.get('error'):
					errors.append(entry['error'])
				elif not os.path.exists(entry['path']):
					errors.append('Missing file: '+entry['path'])
				else:
					entry.update({'fileType': ['mayaAscii', 'mayaBinary'][entry['path'].endswith('.mb')],
					              'loadReferenceDepth': 'all',
					              'mergeNamespacesOnClash': 'false',
					              'options': 'v=0'})

					if operation == 'reference':
						commands.append(('file -r -type "{fileType}" -gl '
						                 '-loadReferenceDepth "{loadReferenceDepth}"'
						                 '-mergeNamespacesOnClash {mergeNamespacesOnClash}'
						                 '-namespace "{namespace}"'
						                 '-options "{options}"'
						                 '"{path}"').format(**entry))
						#"C:/Users/joju/SkyDrive/pipeline/qscripts/qscripts_jj2/qscripts/packages/qshot/qshot_2_1/qshot/lib/_kube.ma";
						#prinxt "p.createReference('{path}', namespace={namespace}')".format(**entry)
						#p.createReference(entry['path'], namespace=entry['namespace'])

					elif operation == 'open':
						#entry['forced'] = ['', '-f']['forced' in args]
						if 'forced' not in args:
							import apps.maya.scene.scene as scene
							save = scene.savePrompt()
							if save==0:
								return

						commands.append(('file -f -options "{options}" '
						                 '-typ "{fileType}" -o "{path}"').format(**entry))

##						# "C:/Users/joju/SkyDrive/pipeline/qscripts/qscripts_jj2/qscripts/packages/qshot/qshot_2_1/qshot/lib/_kube.ma";
##						#addRecentFile("C:/Users/joju/SkyDrive/pipeline/qscripts/qscripts_jj2/qscripts/packages/qshot/qshot_2_1/qshot/lib/_kube.ma", "mayaAscii");
##						1
##					else:
##						file -import -type "mayaAscii" -ra true -rdn -mergeNamespacesOnClash false -namespace "_kube" -options "v=0"  -pr -loadReferenceDepth "all" "C:/Users/joju/SkyDrive/pipeline/qscripts/qscripts_jj2/qscripts/packages/qshot/qshot_2_1/qshot/lib/_kube.ma";

			print '-'*80
			print '\n'.join(commands)
			p.mel.evalDeferred(';'.join(commands), lp=True)
			if errors:
				message = '%i error%s ocurred:\n%s'\
				 % (len(errors), ('','s')[len(errors)>1],
				 '\n'.join(errors))
				p.confirmDialog(t='qShot Drag Drop Errors', m=message)
			return 1
	"""except Exception as err:
		try:
			print 'qShot drop error: %s - %s' % (err._class__.__name__, err)
		except:
			print 'qShot drop error' # in case of unicode shit
	"""
	return 0


##p.mel.eval("""
##global proc int performFileDropAction (string $theFile){
##	prinxt ("ReceivedDrop: "+$theFile);
##	python "import qshot.programs.maya.maya_overrides
##	int $dropHack = python("qshotDrop('"+$theFile+"')"); // $theFile = "jkjkjkjkjkjk"
##	if ($dropHack){
##		return 0;
##	}
##
##	global string $gv_operationMode;
##
##	string $save_gv_operationMode = $gv_operationMode;
##	$gv_operationMode = "Import";
##	int $result = performFileAction ($theFile, 1, "");
##	$gv_operationMode = $save_gv_operationMode;
##
##	return ($result);
##}
##""")


if __name__=='__main__':
	if 'maya' not in sys.executable:
		testdata = "qshot_drag|Asset|reference|[{'path': u'x:/pelle2/asset/prop/leisure/bananaBox/bananaBox.mb', 'namespace': u'bananaBox', 'entity_type': 'Asset'}]"
		qshotDrop(testdata)

		testdata2 = ("qshot_drag|Asset|reference|"
		             "[{'path': u'xxx', 'error': 'No master file has been registered in qShot for asset bobby_banana',"
		             "'namespace': u'xxx', 'entity_type': 'Asset'}]")
		qshotDrop(testdata2)
