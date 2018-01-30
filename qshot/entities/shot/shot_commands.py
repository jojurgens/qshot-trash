
def exportMovieWindow(shots, widget):
	"""Launch the ExportMov window with given list of shots. If ``widget`` is given,
	show error messages in gui instead of raising exceptions"""
	def onError(text):
		if widget:
			widget.show_error.emit('Error', text)
		else:
			raise Exception(text)

	from copy import deepcopy
	import qshot.apps.export_movie.gui as export_movie_gui
	cutlist = []
	missing = []
	for shot in shots:
		if shot['version_latest']=='deferred load':
			onError('Please wait until Qshot has loaded the '
			        'list of latest versions from the database')
			return
		if not shot['version_latest']:
			missing.append(shot['code'])
			continue

		version = shot['version_latest']['name']
		if '.' in version:# early knutsen bug - .%06d in version name
			version = version.split('.')[0]
		if not version:
			version = 'v000'
		cut = {
		    'audio':        shot['audio'],
		    'audio_offset_frames': shot['audio_offset'],
		    'edit_in':      shot['edit_in'],
		    'edit_out':     shot['edit_out'],
		    'cut_in':       shot['cut_in'],
		    'cut_out':      shot['cut_out'],
		    'cut_order':    shot['cut_order'],
		    'duration':     shot['cut_duration'],
		    'thumbnail':    shot['thumbnail'],
		    'image_sequence': shot['version_latest']['path_proxy'],
		    'seqname':      shot['seqname'],
		    'projectname':  shot['project']['code'],
		    'step':         shot['version_latest']['step'],
		    'name':         shot['code'],
		    'code':         shot['code'],
		    'version':      version,
		    'version_data': shot['version_latest']
		}
		# hack for carl 2015-03-09:
		if cut['projectname']=='solan2' and cut['step'] == 'animatic':
			cut['audio_offset_frames'] = [0,10][cut['cut_order'] > 10]
		cutlist.append(cut)

	if len(missing)==len(shots):
		onError(("The Quicktime Exporter uses the versions that are shown.\n"
		         "in the 'Latest Version' column. Nothing appears to be\n"
		         'loaded there.  Try selecting a different pipeline step.'))
		return

	if widget and missing:
		ask = QtGui.QMessageBox.question(widget, 'Warning',
		                                 ('Could not find any footage for %i of %i shots. Do you want to continue?'
		                                  % (len(missing), len(shots))),
		                                 QtGui.QMessageBox.Yes | QtGui.QMessageBox.No,
		                                 QtGui.QMessageBox.No)
		if ask == QtGui.QMessageBox.No:
			return

	cutlist = deepcopy(cutlist)
	ARGS = dict(projectname=shot['project']['code'],
	            shots = cutlist,
	            standalone = False,
	            output = 'default',
	            allow_drop = False,
	            rv_outfps = 24,
	            project_root = shot['project']['path_root'],
	            dark=True)
	gui = export_movie_gui.ExportMovieWindow(**ARGS)
	gui.show()
	return gui


def move_to_sequence(project, sequence, shots, error_callback = None):
	# Better function in api.util.move.move_shot_to_sequence(), minus error handling
	FAIL = []
	from qshot.api._base import resolve, NothingFoundError

	try:
		project = resolve('Project', project)
	except NothingFoundError:
		FAIL.append('No matching project found')
	except Exception as err:
		FAIL.append('Obscure error message 9186:\n'+repr(err))

	try:
		sequence = resolve('Sequence', sequence, project)
	except NothingFoundError:
		FAIL.append('No matching sequence found')
	except Exception as err:
		FAIL.append('Obscure error message 9187:\n'+repr(err))

	try:
		shots = resolve('Shot', shots, project)
	except Exception as err:
		FAIL.append('Obscure error message 9188:\n'+repr(err))

	if FAIL:
		if error_callback is not None:
			error_callback('\n'.join(FAIL))
			return
		raise Exception('\n'.join(FAIL))

	for s in shots:
		s.sequence = sequence

	from qshot.sql.model import Version
	versions = Version.find(Version.shot_id.in_([x.id for x in shots]))
	for v in versions:
		v.sequence = sequence

	project.commit()

	return True


def rename_shots(shots, parentWidgetFucker):
	from qshot.qt import QtGui
	from qshot.api._base import resolve, NothingFoundError

	seq = resolve('Sequence', shots[0]['sequence_id'])
	#shots = resolve('Shot', shots, force_return_list=True)
	shots = seq.shots
	preview = []
	for i, shot in enumerate(shots):
		name = '%s_s%03d.0' % (seq.code, i+1)
		preview.append('%s > %s' % (shot.code, name))

	message = '%i shots will be renamed like this:\n\n%s' % (len(shots), '\n'.join(preview))
	reply = QtGui.QMessageBox.question(parentWidgetFucker, "This okay?", message,
                                       QtGui.QMessageBox.Ok | QtGui.QMessageBox.Cancel,
	                                   QtGui.QMessageBox.Ok)
	if reply==QtGui.QMessageBox.Cancel:
		return False

	for i, shot in enumerate(shots):
		name = '%s_s%03d.0' % (seq.code, i+1)
		shot.code = name
	shots[0].commit()
	return True


def set_sequence_prefix(shots):
	from qshot.api._base import resolve
	shots = resolve('Shot', shots, force_return_list=True)
	sequence = shots[0].sequence
	seqshots = [x.code for x in sequence.shots if not x.retired]
	for s in shots:
		newname = s.sequence.code + s.code[6:]
		if newname in seqshots and s.code != newname:
			return 'This will result in duplicate shot names (%s). Please fix manually' % newname
		##if s.seqname != s.sequence.code:
		##	s.seqname
	for s in shots:
		newname = s.sequence.code + s.code[6:]
		s.code = newname
	s.commit()





# 3.0 only - is this in use?
def rotate_shots(shots):
	import qshot.api._base as api
	import qshot.api.thumbnail2 as api_thumbnail2
	shots = api.resolve('Shot', shots, joinedload=['versions','takes'])

	versions = []
	rotate = 180
	if shots[0].rotate not in (0, None):
		rotate = 0
	for s in shots:
		s.rotate = rotate
		for t in s.takes:
			t.rotate = rotate
			for v in t.versions:
				if v.step in ('shoot', 'resize'):
					v.rotate = rotate
					versions.append(v)
					try:
						from qshot import Path
						thumbfiles = Path(v.thumbnail['thumbnail_path']).parent.files()
						for f in thumbfiles:
							f.remove(errors='warn')
					except:
						pass

	api_thumbnail2.refresh_thumbnails_command('Version', versions, rotate=rotate)
	shots[0].commit()
