import os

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


##def rotate_shots(shots):
##	import qshot.api._base as api
##	import qshot.thumbnail.modify_thumbnail as modify_thumbnail
##	shots = api.resolve('Shot', shots, joinedload=['versions','takes'])
##
##	versions = []
##	rotate = 180
##	if shots[0].rotate not in (0, None):
##		rotate = 0
##	for s in shots:
##		s.rotate = rotate
##		for t in s.takes:
##			t.rotate = rotate
##			for v in t.versions:
##				if v.step in ('shoot', 'resize'):
##					v.rotate = rotate
##					versions.append(v)
##					try:
##						from qshot import Path
##						thumbfiles = Path(v.thumbnail['thumbnail_path']).parent.files()
##						for f in thumbfiles:
##							f.remove(errors='warn')
##					except:
##						pass
##
##	modify_thumbnail.refresh_thumbnails2('Version', versions, rotate=rotate)
##	shots[0].commit()


def batch_export_quicktime(shots, step):
	shotnames = ','.join([s['code'] for s in shots])
	projectname = shots[0]['projectname']
	pyfile = r'C:\qvisten_pipeline\qshot_beta\qshot\apps\export_shots_to_mov\export_shots_to_mov.py'
	command = '{pyfile} {projectname} {step} {shotnames} 1'.format(**locals())
	from  qshot import Path
	print command
	try:
		if os.getenv('USERNAME',os.getenv('USER')) in ('jo','joju'):
			from qshot.qt import QtGui
			clipboard = QtGui.QApplication.clipboard()
			clipboard.setText(command)
	except:
		pass

	Path().tempfile(suffix='.bat').write(command).startfile()
