from qshot.sql.model import Version
from qshot import Path
import qshot.programs.dragon.paths as take_paths
import qshot.programs.nuke.submit_qube_3_0 as sub

def resubmit_comp_render(entities, app):
	entities = entities['entities'] # FIXME 7663 crappy signal_command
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

		if not compfiles:
			app.show_warning('skjskjdksjkdj')

		elif len(compfiles) > 1:
			message = ('Found %i comps:<br><br>%s<br><br>Submitting <b>%s</b><br><br>Happy?' \
			           % (len(compfiles), '<br>'.join([x.name for x in compfiles]),
			              fucker.name))
			if app.show_question(message, 'Submit the Shit'):
				do_submit(fucker, shot, version, app)
		else:
			message = ('Submitting <b>%s</b><br><br>Happy?' \
			           % fucker.name)
			if app.show_question(message, 'Submit the Shit'):
				do_submit(fucker, shot, version, app)


def do_submit(nukefile, shot, version, app):
	nukefile