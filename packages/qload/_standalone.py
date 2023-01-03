from __future__ import print_function


if __name__=='__main__':
	#app = StandaloneAppTest('kutoppen2')
	#filepath = r"N:\kutoppen2\asset\char\klaraBackpack\model\dev\klaraBackpack_model.ma"
	#app.register_file(filepath, set_context=True)
	import qload._standalone as ql
	import sys
	projects = sys.argv[1:] or PROJECTS
	ql.batch_register_projectfiles(PROJECTS)
	ql.batch_assign_projectfile_thumbnails(PROJECTS)
	sys.exit(0)


from qshot.qt import QtGui
from qload import application
from qload import overrides
from qload.constants import HOOKS
import qshot.apps.qload.paths as qlpaths
import qshot.apps.qload.refactor_create_assetfiles as qlpaths_assfiles

class StandaloneAppTest(application.QloadApp):
	def __init__(self, projectname):
		self.qapp = QtGui.QApplication.instance() or QtGui.QApplication([])

		super(StandaloneAppTest, self).__init__(overrides=overrides.OVERRIDES,
												project=projectname)
		self._install_commands(qt_parent=self.qapp)
		#application.QloadApp._reload_app = reload_app
		#return appi

	def register_file(self, filepath, set_context=False):
		#self.execute_command(projectfiole)
		# set context and get projetfile, if we wanna pass a path
		if set_context:
			ctx = self.context_from_path(filepath, set_context=True)
		if ctx:
			return self._commands.register_file(filepath, self.context,
												HOOKS.register_existing_file,
											create_snapshot=0)
		else:
			print('    Failed to set context from path: %s' % filepath)




PROJECTS = """delete989898
pipple
kardemommeby
nsb_app_2017
knerten5
kardemomme_pitch
pondus
knutsen2_pitch
extw_rigs
rulletrappen
kongsberg_protector
kongsberg_norconsult
pode
assetlib_demo
reven
odd
olsenbanden_2017
olsenbanden_2016
qshot_test_project
kutoppen2
knutsen2
kutoppen
elias
knerten4
sabeltann""".split('\n')
PROJECTS = ['knutsen2', 'kutoppen2']

def batch_assign_projectfile_thumbnails(projects):
	from qshot import api
	from qload import actions, load
	actions.CommandManager.register_file
	actions.RegisterCommand.execute
	actions._SnapShot_Register_base.execute

	for projectname in projects:
		print(projectname)
		querystr = """SELECT id,projectname,code,_thumbnail FROM projectfile
WHERE (_thumbnail IS NULL OR _thumbnail='' OR _thumbnail LIKE "%misc/placeholders/maya_default_thumbnail%")
AND projectname='{}'""".format(projectname)
		projectfiles = api.execute_query(querystr)
		for pf in projectfiles:
			#print(pf['code'])
			pubs = load.loadSnapshotList(pf['code'])
			pubs = [x for x in pubs if x['_thumbnail'] and 'maya_default_thumbnail' not in x['_thumbnail']]
			if pubs:
				pubs = sorted(pubs, key=lambda x: x['created_at'])
				pubs.reverse()
				print(projectname, pf['code'], pubs[0]['code'])
				statement = ('UPDATE ProjectFile SET _thumbnail="%s" WHERE id=%i'
							 % (pubs[0]['_thumbnail'], pf['id']))
				api.execute_query(statement)

def batch_register_projectfiles(projects):
	from qshot.api import find
	import qshot.projectpaths.resolve_path2 as resolve_path2
	import qshot.projectpaths.assetpath2 as asp

	class FakeGui(object):
		# HackFix: Some stuff epects there to be a Qt gui around
		def show_error(self, *x, **xx):
			self
		def setBusyCursor(self, *x, **xx):
			pass
		def setArrowCursor(self, *x, **xx):
			pass

	app = StandaloneAppTest('reven')
	app.gui = FakeGui()

	for projectname in projects:
		assets = find('Asset', projectname=projectname)
		assets = sorted(assets, key=lambda x: '%s/%s' % (x['type'], x['code']))
		if not assets:
			continue
		print('%s: %i assets' % (projectname, len(assets)))
		for i, ass in enumerate(assets):
			if i % 20 == 0 and i>0:
				print('')
			print((i+1))
			#print('DO ASSET %i of %i: %s: %s (%s)' % (i+1, len(assets), ass['projectname'], ass['code'], ass['id']))
			files = qlpaths_assfiles.default_assetfiles_so_fucking_deprecated(ass, flatten=True)
			for f in files:
				if f.is_master:
					#print('    %s' % f)
					try:
						db_projectfile = app.register_file(f, set_context=True)
					except resolve_path2.ResolveError as err:
						print(err)
						continue
					db_projectfile
		print('\n' + ('-' *100))

