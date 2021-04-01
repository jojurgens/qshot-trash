from __future__ import print_function
from scan_folders4 import *

def drop_version(shot, dropped):
	#project = api.resolve('Project', shot['project'])
	# UNITTEST THIS 3873 - resolve shot fails when passing project
	# shot = api.resolve('Shot', shot['project'], joinedload=['versions'])
	shot = api.resolve('Shot', shot, joinedload=['versions'])
	project = shot.project
	folders = []
	for f in dropped:
		if Path(f).isdir():
			folders.append(f)
		else:
			folders.append(Path(f).parent)

	for f in folders:
		args = dict(
		    step = 'unknown',
		    render_subdirs = [f],
		    metadata={'projectname':   shot['projectname'],
		              'seqname':       shot['seqname'],
		              'shotname':      shot['code'],
		              'cut_in':        shot['cut_in'],
		              'cut_out':       shot['cut_out'],
		              'path_template': '',
		              'step':          'unknown'},
		    minimum_length = 1,
		    get_dates=True,
		    get_size=True,
		    prnt=True)
		versions_on_disk, files = find_versions_on_disk(**args)

		if versions_on_disk:
			step = '[step]'
			# QVISTEN SPECIFIC
			if 'output_anim' in f or 'output_block' in f:
				step = 'anim'
			if 'output_light' in f or 'output_render' in f:
				step = 'render'
			if 'output_comp' in f:
				step = 'comp'
			db_versions_new, db_versions_updated = \
			    save_versions(project.path_root,
			                  versions_on_disk,
			                  shot.versions,
			                  step = step,
			                  project = project,
			                  sequence = shot.sequence,
			                  shot = shot)
			yield db_versions_new + db_versions_updated

			# Thumbnail temp disabled
##			import qshot.gui.thumbnail.filmstrip as filmstrip
##			import subprocess
##			command_args = dict(projectname=project.code,
##			                    refresh=False,
##			                    versions=[v.id for v in db_versions_new],
##			                    print_=True)
##			command = '%s "%s"' % (filmstrip.__file__, str(command_args))
##			print command
##			#yield db_versions_new + db_versions_updated
##			process = subprocess.Popen(command, shell=True,
##			                           stdin=subprocess.PIPE,
##			                           stdout=subprocess.PIPE,
##			                           stderr=subprocess.STDOUT,
##			                           creationflags=0x08000000)
##			#print process.communicate()
		else:
			yield None


if __name__=='__main__':
	shot_id = sys.argv[1]
	folders = sys.argv[2:]
	for versions in drop_version(int(shot_id), folders):
		print('YIELD',shot_id, versions)
