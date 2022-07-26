import qshot
from qshot.qsix import map2
from qshot.qsix import reload
qshot.RAISE_HELL('qshot.puke deprecated!')
from qshot.sql.model import Version
from qshot import Path, _get_app_from_parent
import qshot.sm.takepaths as take_paths
import qshot.programs.nuke.submit_qube_qshot_3 as sub

SHOW_MESSAGE = True

def resubmit_comp_render(app, entities, batch=True, create_new_version=False):
	if SHOW_MESSAGE:
		show_message = SHOW_MESSAGE if app is not None else False
	else:
		show_message = False

	ids = [e['id'] for e in entities]
	versions = Version.find(Version.shot_id.in_(ids),
	                        Version.step=='comp',
	                        Version.master==True)

	if len([v.shot_id for v in versions]) != len(set([v.shot_id for v in versions])):
		message = ("Some of the selected shots have more than one master comp version.\n"
		           "Please don't make me try to guess which one to resubmit.")
		if show_message:
			app.gui.show_error(message)
			return
		else:
			raise Exception(message)

	versions = dict((v.shot_id,v) for v in versions)
	#stop_motion = entities[0]['project']['technique']=='Stop Motion'
	shots_versions = []
	for e in entities:
		version = versions.get(e['id'])
		if version:
			shots_versions.append((e, version))

	if not shots_versions:
		app.gui.show_warning('Found no existing comp versions')
		return

	for shot, version in shots_versions:
		#paths = take_paths.get_paths(**shot)

		import qshot.projectpaths.projectpaths as prp
		paths = prp.ProjectPaths(project=shot['project'],
	                             seqname=shot['seqname'],
	                             shotname=shot['code'])
		compfiles = Path(paths['compdir']).files('*_comp*v*.nk')

		nukefile = compfiles[-1]
		comfile_date = nukefile.modified().str

		jobs = None
		if not compfiles:
			app.gui.show_warning('Found no Nuke files')

		elif len(compfiles) > 1:
			if len(compfiles)>10:
				comp_filenames = '...<br>' + '<br>'.join([x.name for x in compfiles[-8:]])
			else:
				comp_filenames = '<br>'.join([x.name for x in compfiles])

			message = ('Found %i comps:'
			           '<br><br>%s<br><br>'
			           'Using <b>%s</b><br>Last saved %s'
			           '<br><br>'
			           'Do you want to resubmit to Qube? The existing render will be overwritten.'
			           )% (len(compfiles), comp_filenames,
			              nukefile.name, nukefile.modified().str)

			if not show_message or app.gui.show_question(message, 'Submit the Shit'):
				jobs = do_submit(nukefile, version.source_in, version.source_out)
		else:
			message = ('Submitting <b>%s</b>'
			           '<br>Last saved %s'
			           '<br><br>'
			           'Do you want to resubmit to Qube? The existing render will be overwritten.'
			           ) % (nukefile.name, nukefile.modified().str)

			if not show_message or app.gui.show_question(message, 'Submit the Shit'):
				jobs = do_submit(nukefile, version.source_in, version.source_out)

		if jobs:
			ids = [x['id'] for x in jobs]
			app.gui.show_info('Submitted %i job%s: %s' % (len(ids), ['','s'][len(ids)>1],
			                                          ', '.join(map2(str, ids))))


def do_submit(filepath, source_in, source_out, nuke_version=None):
	from qshot.programs.nuke.nukefile import NukeFile
	info = NukeFile(filepath)
	if not nuke_version:
		nuke_version = 'nuke%i' % info.nuke_version_number
	writenodes = info.get_writenodes()
	plugins = info.get_plugins()

	# Create the output folder - whatever is set on the first writenode
	# TODO: Do this with a Nuke callback that gets executed whn the actual render runs
	Path(writenodes[0].file).parent.mkdir()

	reload(sub)
	jobs = sub.submit(filepath,
	                  show_submit_gui = False,
	                  start = source_in,
	                  end = source_out,
	                  qshot_resubmit = True,
	                  nuke_version = nuke_version,
	                  vray = plugins['Vray'],
	                  submitted_from = ('resubmit_comp_render.py (qshot %s)'
	                                    % qshot.__version__))
	return jobs

if __name__=='__main__':
	#resubmit_comp_render([{'id':34281,
	#                       'project': 'kutoppen',
	#                       'code':'q027.0_s002.5',
	#                       'seqname':'q027.0'}])
	do_submit(r"N:\kutoppen\footage\q027.0\shots\q027.0_s002.0\comp\q027.0_s002.0_comp_mattis_v001.nk",
	          1301, 1335)