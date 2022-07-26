from __future__ import print_function
import sys
import __main__
import os
import qshot.config as CONFIG
from qshot.qsix import reload
DONT_CREATE_IF_NO_TASK = False
"""
sys.path.append(r'C:\Users\joju\SkyDrive\pipeline\qscripts\qscripts_jj2\qscripts\packages\qshot\qshot_2_1')
import qshot.programs.maya.maya_overrides as maya_overrides
maya_overrides.performFileDropAction()
"""

if 'maya' in sys.executable:
	import pymel.core as pc
else:
	class FakePymel(object):
		def createReference(self, path, namespace):
			print('createReference', path, namespace)
		def eval(self, text):
			print('EVAL', text)
		def confirmDialog(self, t, m):
			print('COMFIRMDIALOG: %s\n%s' % (t, m))

	pc = FakePymel()
	pc.mel = FakePymel()


def performFileDropAction():
	"""Override drops from file system

	This little hack lets us drop entities from Qshot, in order to open the
	corresponding asset or animation files in Maya. If the drop is a normal file,
	Maya will just use her default behaviour, which is to import the file.
	"""

	# Possible future functionality:
	# Add options for what to do when dragging ma/mb files into Maya, so user can
	# choose to reference or open the dropped file, rather than having it imported.
	# Add rollback

	# replace the default mel function
	pc.mel.eval(r"""
	global proc int performFileDropAction (string $theFile){
		print("ReceivedDrop: "+$theFile);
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


def qshotDrop(mimedata):
	errors = []
	if mimedata.lower().split('.')[-1] in ('jpg','jpeg','png','iff','tif','tiff'):
		print('IMAGE')
		import apps.maya.tools.texPlate as texPlate
		reload(texPlate)
		texPlate.create(mimedata)
		texPlate.TexPlate()
		return 1
	if 1:
		if mimedata.startswith('qshot'):
			print('\n', '-'*80)
			print('Received drop from Qshot:')
			print(mimedata)
			x, entity_type, operation, args, entries = mimedata.split('|')
			entries = eval(entries)
			print(entries)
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
						#prinxt "pc.createReference('{path}', namespace={namespace}')".format(**entry)
						#pc.createReference(entry['path'], namespace=entry['namespace'])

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

			print('-'*80)
			print('\n'.join(commands))
			pc.mel.evalDeferred(';'.join(commands), lp=True)
			if errors:
				message = '%i error%s ocurred:\n%s'\
				 % (len(errors), ('','s')[len(errors)>1],
				 '\n'.join(errors))
				pc.confirmDialog(t='Qshot Drag Drop Errors', m=message)
			return 1
	"""except Exception as err:
		try:
			print 'Qshot drop error: %s - %s' % (err._class__.__name__, err)
		except:
			print 'Qshot drop error' # in case of unicode shit
	"""
	return 0


##pc.mel.eval("""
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
		             "[{'path': u'xxx', 'error': 'No master file has been registered in Qshot for asset bobby_banana',"
		             "'namespace': u'xxx', 'entity_type': 'Asset'}]")
		qshotDrop(testdata2)
