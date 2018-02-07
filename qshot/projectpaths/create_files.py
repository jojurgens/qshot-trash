import qshot
from qshot import Path

##MAYA_ASSET_STARTFILE = '{projectdir}/.config/default_files/asset_startfile.ma'
##MAYA_ASSET_STARTFILE_QSHOT_DEFAULT = ''

def maya_asset_startfile(*x):
	return 'N:/kutoppen/.config/default_files/asset_startfile.ma'

def create_mayafile(step, projectdir, filepath, assetdata=None):
	#startfile = MAYA_ASSET_STARTFILE.format(projectdir=projectdir)
	# temp hack
	startfile = maya_asset_startfile(step, projectdir, filepath, assetdata)

	# Read file and split content at first 'createNode statement, so we can insert some metadata
	header, content = Path(startfile).read().split('\ncreateNode',1)

	# Add fileInfo
	if assetdata:
		header += """\n
// qshot custom data
fileInfo "metadata_version" "1";
fileInfo "executed_first_load" "0";
fileInfo "created_with" "qshot {qshot_version}";
fileInfo "step" "{step}";
fileInfo "projectname" "{projectname}";
fileInfo "project_id" "{project_id}";
fileInfo "entity_type" "Asset";
fileInfo "entity_code" "{assetname}";
fileInfo "entity_id" "{asset_id}";\n
// end of qshot custom data\n""".format(qshot_version = qshot.__detailed_version__,
		                                projectname = assetdata['project']['code'],
		                                project_id = assetdata['project']['id'],
		                                assetname = assetdata['code'],
		                                asset_id = assetdata['id'],
		                                step = step, )
	else:
		header += """
// qshot custom data
fileInfo "qshot_version" "{qshot_version}";
fileInfo "entity_type" "Asset";
fileInfo "step" "{step}";\n
// end of qshot custom data\n""".format(qshot_version = qshot.__detailed_version__,
		                            step = step, )

	content = 'createNode'+content

	Path(filepath).write(header + content)
	Path(filepath).parent.startfile()


def context_create_mayafile(context, filepath):
	create_mayafile(context.step, context.project_root, filepath, context.entity)

if __name__=='__main__':
	ASSETDATA = {'code': u'thing2',
		         'entity_type': 'Asset',
		         'path_meta': {'ref_exists': None, 'root_exists': False},
		         'path_ref': u'thing2.mb',
		         'path_root': u'S:/pipeline/test_projects/qshot_test_project/asset/animal/thing2',
		         'project': {'code': u'qshot_test_project',
		                     'id': 943,
		                     'name': u"The Girl who Ate Hitler's Brain",
		                     'path_root': u'S:/pipeline/test_projects/qshot_test_project',
		                     'technique': u'3d',},
		         'project_id': 943,
		         'projectname': u'qshot_test_project',
		         'type': u'Prop',}

	create_mayafile('model', 'S:/pipeline/test_projects/qshot_test_project',
	                'S:/pipeline/test_projects/qshot_test_project/asset/animal/thing2/model/dev/thing2_model.ma',
	                ASSETDATA)