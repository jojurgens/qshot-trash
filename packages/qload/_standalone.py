from qshot.qt import QtGui
from qload import application
from qload import overrides
from qload.constants import HOOKS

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
			ctx = app.context_from_path(filepath, set_context=True)
		return self._commands.register_file(filepath, self.context,
											HOOKS.register_existing_file,
											create_snapshot=0)


##	pipple
##	nsb_app_2017
##	knerten5
##	pondus
##	kardemomme_pitch
##	knutsen2_pitch
##	extw_rigs
##	rulletrappen
##	kongsberg_protector
##	kongsberg_norconsult
##	pode
##	assetlib_demo
##	reven
##	odd
##	olsenbanden_2017
##	olsenbanden_2016
##	qshot_test_project
##	kutoppen
##	knerten4
if __name__=='__main__':
	projects = '''
elias
knutsen2
kutoppen2
sabeltann'''.split('\n')


	import qtemplates.asset as assp
	from qshot import api
	from qshot.api import find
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
				print projectname, pf['code'], pubs[0]['code']
				statement = ('UPDATE ProjectFile SET _thumbnail="%s" WHERE id=%i'
							 % (pubs[0]['_thumbnail'], pf['id']))
				api.execute_query(statement)

	class FakeGui(object):
		# HackFix: Some stuff epects there to be a Qt gui around
		def show_error(self, *x, **xx):
			self
		def setBusyCursor(self, *x, **xx):
			pass
		def setArrowCursor(self, *x, **xx):
			pass

##	import qshot.projectpaths.resolve_path2 as resolve_path2
##	app = StandaloneAppTest('reven')
##	app.gui = FakeGui()
##	# [Asset(code='elge', id=9706)]
##	for projectname in ('knuts2en2', 'sabel2tann', 'elias'):
##		assets = find('Asset', projectname=projectname)
##		assets = sorted(assets, key=lambda x: '%s/%s' % (x['type'], x['code']))
##		for i, ass in enumerate(assets):
##			print('DO ASSET %i of %i: %s: %s (%s)' % (i+1, len(assets), ass['projectname'], ass['code'], ass['id']))
##			files = assp.default_files(ass, flatten=True)
##			for f in files:
##				if f.is_master:
##					#print('    %s' % f)
##					try:
##						db_projectfile = app.register_file(f, set_context=True)
##					except resolve_path2.ResolveError as err:
##						print(err)
##						continue
##					db_projectfile

##	app = StandaloneAppTest('kutoppen2')
##	filepath = r"N:\kutoppen2\asset\char\klaraBackpack\model\dev\klaraBackpack_model.ma"
##	app.register_file(filepath, set_context=True)
