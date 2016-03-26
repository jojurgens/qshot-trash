from qshot.entities.version.scan_folders4 import *
from qshot.sql.model import Project, Shot, Sequence
import qshot.sql.events as ev
ev.NO_EVENTS2 = True

def ROMPEPURT(shot, renderdirs, step='[step]', commit=True):
	#project = api.resolve('Project', shot['project'])
	# UNITTEST THIS 3873 - resolve shot fails when passing project
	# shot = api.resolve('Shot', shot['project'], joinedload=['versions'])
	#shot = api.resolve('Shot', shot['code'], project=project, joinedload=['versions'])
	folders = []
	versions_on_disk = []
	for f in renderdirs:
		if Path(f).isdir():
			folders.append(f)
		else:
			folders.append(Path(f).parent)

	for f in folders:
		v_on_disk = find_versions_on_disk(
		                              step = step,
		                              render_subdirs = [f],
		                              metadata={'projectname':   shot['projectname'],
		                                        'seqname':       shot['seqname'],
		                                        'shotname':      shot['code'],
		                                        'cut_in':        shot['cut_in'],
		                                        'cut_out':       shot['cut_out'],
		                                        'path_template': '',
		                                        'step':          'unknown'},
		                              minimum_length = 6, # project config
		                              get_dates=True,
		                              get_size=True,
		                              prnt=True)
		versions_on_disk.extend(v_on_disk)

	if versions_on_disk:
		# QVISTEN SPECIFIC
		if step in ('[step]', '', None):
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

		if commit:
			shot.commit()

		import qshot.gui.thumbnail.filmstrip-DEPRECATED as filmstrip
		import subprocess
		db_versions = db_versions_new + db_versions_updated
		command_args = dict(projectname=project.code,
	                        refresh=True,
	                        versions=[v.id for v in db_versions],
	                        print_=True)
		filmstrip.do_filmstrip_lalala(**command_args)
##		command = '%s "%s"' % (filmstrip.__file__, str(command_args))
##		print command
##
##		process = subprocess.Popen(command, shell=True,
##	                               stdin=subprocess.PIPE,
##	                               stdout=subprocess.PIPE,
##	                               stderr=subprocess.STDOUT,
##	                               creationflags=0x08000000)
##		print process.communicate()


##for s in project.shots:
##	try:
##		s.code = s.seqname + ' ' + s.code
##		print s.code
##	except:
##		print 'err', s
"""
knerten2
	project = Project.find_one(Project.code=='knerten_02')
	seq = project.sequences[0]
	for shot in project.shots:
		seq = shot.seqname
		shotshort = shot.code.split('_')[1]
		shotroot = r'R:\feature\knerten_02\footage\{seq}\{shotshort}'.format(**locals())
		footroot = r'R:\purgatory\feature\knerten_02\footage\{seq}\{shotshort}\output__comp\png'.format(**locals())
		shot.path_root = shotroot

		if Path(footroot).exists():
			ROMPEPURT(shot, [footroot], 'comp')
"""
if __name__=='__main__':
	project = Project.find_one(Project.code=='Kongsberg_DC')
	seq = project.sequences[0]
	for seq in project.sequences:
		for shot in seq.shots:
			seqname = seq.code
			shotname = shot.code
			shotshort = shot.code.split('_')[1]
			shotroot = r'P:\Kongsberg_DC\footage\{seqname}\shots\{shotname}'.format(**locals())
			for step in ('render','comp'):
				footroot = Path(shotroot + r'\output_{step}'.format(**locals()))

				if footroot.exists():
					ROMPEPURT(shot, footroot.dirs(), step)

	#seq  = Sequence('q001.0', project=project)
	#seq.add_to_session()
	#root = 'P:/Hunderfossen/hunderfossen_rollercoaster/footage/q001/'
##	for i in range(1,11):
##		code = 'q001.0_s%03d.0' % i
##		shot = Shot.find(Shot.code==code, Shot.sequence==seq)
##		if shot:
##			shot = shot[0]
##			shot.path_root = 'P:/Hunderfossen/hunderfossen_rollercoaster/footage/q001/'+code
##
####		else:
####			shot = Shot(code, sequence=seq, project=project)
####			shot.add_to_session()
####		if Path(root, code, 'output_render').exists():
####			ROMPEPURT(shot, Path(root, code, 'output_render').dirs(), 'render')
####		if Path(root, code, 'output_render').exists():
####			ROMPEPURT(shot, Path(root, code, 'output_comp').dirs(), 'comp')
##
##
##	seq = project.sequences[1]
##	for rdir in Path(r'R:\commercial_2003-10\Rema\rema3000\Render\COMP').dirs():
##		if not rdir.name.lower().startswith('shot'):
##			continue
##		#code, num = rdir.name.split('_')
##		#if num in list('123456789'):
##		#	code = '%s_%02d' % (code, int(num))
##		#else:
##		code = rdir.name
##
##		#code = '%s %02d' % (code, int(num))
##		shot = Shot(code, project=project, sequence=seq)
##		shot.add_to_session()
##		ROMPEPURT(shot, [rdir], step='comp')

	Project.commit()

