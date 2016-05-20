from qshot.sql.model import Version
from qshot import Path
import qshot.programs.dragon.paths as take_paths
import qshot.programs.nuke.submit_qube_3_0 as sub
SHOW_MESSAGE = 1

def resubmit_comp_render(entities, batch, new_version, app):
	ids = [e['id'] for e in entities]
	versions = Version.find(Version.shot_id.in_(ids),
	                            Version.step=='comp',
	                            Version.master==True)
	if len([v.shot_id for v in versions]) != len(set([v.shot_id for v in versions])):
		message = 'Some of the selected shots have more than one master comp version'
		raise Exception(message)

	versions = dict((v.shot_id,v) for v in versions)

	shots_versions = []
	for e in entities:
		version = versions.get(e['id'])
		if version:
			shots_versions.append((e, version))

	if not shots_versions:
		app.show_warning('Found no existing comp versions')
		return

	for shot, version in shots_versions:
		paths = take_paths.get_paths(**shot)
		compfiles = Path(paths['comp_dir']).files('*_comp_v*.nk')

		fucker = compfiles[-1]
		comfile_date = fucker.modified().str

		fucketi = None
		if not compfiles:
			app.show_warning('skjskjdksjkdj')

		elif len(compfiles) > 1:
			message = ('Found %i comps:<br><br>%s<br><br>Submitting <b>%s</b><br>Last saved %s<br><br>Happy?' \
			           % (len(compfiles), '<br>'.join([x.name for x in compfiles]),
			              fucker.name, fucker.modified().str))
			if not SHOW_MESSAGE or app.show_question(message, 'Submit the Shit'):
				fucketi = do_submit(fucker, shot, version, app, new_version)
		else:
			message = ('Submitting <b>%s</b><br>Last saved %s<br><br>Happy?' \
			           % (fucker.name, fucker.modified().str))
			if not SHOW_MESSAGE or app.show_question(message, 'Submit the Shit'):
				fucketi = do_submit(fucker, shot, version, app, new_version)

		if fucketi:
			ids = [x['id'] for x in fucketi]
			app.show_info('Submitted %i job%s: %s' % (len(ids), ['','s'][len(ids)>1],
			                                          ', '.join(map(str, ids))))


def do_submit(nukefile, shot, version, app, new_version):
	nukefile
	name = version.source_in
	source_in = version.source_in
	source_out = version.source_out

	reload(sub)
	fucketi = sub.submit_from_nuke(nukefile,
	                               start = source_in,
	                               end = source_out,
	                               qshot_resubmit = True,
	                               env = {'NUKE_NEW_VERSION': str(new_version)},
	                               submitted_from = 'qshot resubmit_comp_render')
	return fucketi