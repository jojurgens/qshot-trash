from __future__ import print_function

# ------------------------------------------------------------------------------
# set sys.path
import os, sys, imp
import warnings

x = os.path.dirname(__file__)
while os.path.basename(x) != 'qshot':
	x = os.path.dirname(x)
startup = imp.load_module('startup', *imp.find_module('startup', [x]))
startup.startup()
del (imp, startup)
# ------------------------------------------------------------------------------
import qshot
from qshot.qsix import map2
from qshot import Path
import qshot.api as api
import qshot.sql.events
import qshot.gui.readers as rd
import qshot.thumbnail as qsthumbs
import qshot.sql.helpers as sqh


def update_thumbnails(projectname, overwrite=True):  # chatgpt comments
	# Set NO_EVENTS2 to True to disable SQL event firing
	no_events = qshot.sql.events.NO_EVENTS2
	qshot.sql.events.NO_EVENTS2 = True

	# Find all the sequences in the given project and fetch their shots
	seqs = api._fnd('Sequence', project=projectname)
	seqs.fetch_shots()  # prefetch

	for seq in seqs:
		# If the sequence has no shots, skip to the next one
		if not seq.shots:
			continue

		# Get the sequence thumbnail's source versions
		seq_thumbnail = seq.thumbnail
		previous_sources = seq_thumbnail.get('source_versions')

		# Get the sequence's thumbnail source shot
		if seq_thumbnail.get('thumbnail_path'):
			seqthumb_sourceshot = Path(seq_thumbnail['thumbnail_path']).name[:13]  # @SHOTNAME_FAIL
		else:
			# No existing thumbnail; use the first shot
			# FixMeL: Us  the first shot that actually has a thumb/version
			seqthumb_sourceshot = seq.shots[0].code

		try:
			# Add the latest version to all shots in the sequence
			rd.add_latest_version_to_shots(
				seq.shots,
				step = 'date',
				caller = 'maintenance.sequence_thumbnail',
				inject = True,
				inject_thumbnail = False,
				map_entity = True
			)
		except qshot.exc.DebugError as err:
			# If there is an error, print a warning and skip to the next sequence
			warnings.warn(repr(err))
			continue

		# Create lists for the shot thumbnails and their source versions
		shot_thumbnails = []
		source_versions = []

		# Loop through each shot in the sequence
		for s in seq.shots:
			if s.version_latest:
				# If the shot has a thumbnail, add it to the shot thumbnails list and
				# its source version to the source versions list
				version_thumb = s.version_latest.thumbnail
				if version_thumb:
					shot_thumbnails.append(version_thumb)
					source_versions.append(s.version_latest.id)
			else:
				version_thumb = None

			if s.code == seqthumb_sourceshot and version_thumb:
				# If the shot is the one used for the thumbnail, update it with the
				# latest version's thumbnail
				seq_thumbnail = version_thumb

		# Skip if there are no changes to the source versions
		if previous_sources == source_versions:
			print('No changes on %s' % seq.code)

			for task in seq.tasks:
				task.setattr('_thumbnail', seq_thumbnail)

		# If there is only one shot thumbnail, set the sequence thumbnail to that thumbnail
		elif len(shot_thumbnails) == 1:
			#thumbnail_json = sqh.json_encode(seq_thumbnail)
			seq.setattr('_thumbnail', seq_thumbnail)
			seq.commit()

		else:
			# If there are multiple shot thumbnails, create a filmstrip montage
			print('Updating %s' % seq.code)
			thumbpath = qsthumbs.get_thumbnail_paths('Sequence', seq.projectname, seq.id)
			# filmstrip_path = (thumbdir+'/'+thumbfile.format('jpg')).replace('//','/')
			filmstrip_path = Path(thumbpath['path'].parent,
								  seq.code + '_filmstrip_%i.jpg')
			# filmstrip_path = '%s/%s_filmstrip_%s.jpg' % (filmstrip_path, seq.code, '%i')
			filmstrip_path.parent.mkdir()

			# Get the thumbnail path for each shot in the sequence
			# Only get those with a thumbnail_path value in their latest version
			sourcefiles = [t['thumbnail_path'] % 320
						   for t in shot_thumbnails
						   if 'thumbnail_path' in t]

			# Create a filmstrip montage using the sourcefiles
			# Only include the first 50 sourcefiles to prevent the filmstrip from getting too long
			qsthumbs.filmstrip_montage(pth = None,
									   w = 320,
									   h = 180,
									   frames = sourcefiles[:50],
									   path_filmstrip = filmstrip_path % 320)

			# Update the sequence thumbnail dictionary with the new filmstrip data
			seq_thumbnail['filmstrip_frames'] = len(sourcefiles[:50])
			seq_thumbnail['filmstrip_gapsize'] = None
			seq_thumbnail['filmstrip_path'] = filmstrip_path
			seq_thumbnail['source_versions'] = map2(int, source_versions)

			# Remove old thumbnail and filmstrip data from the sequence thumbnail dictionary
			seq_thumbnail.pop('filmstrip', None)
			seq_thumbnail.pop('thumbnail', None)

			#thumbnail_json = sqh.json_encode(seq_thumbnail)
			seq.setattr('_thumbnail', seq_thumbnail)
			for task in seq.tasks:
				task.setattr('_thumbnail', seq_thumbnail)
			seq.commit()

	if seqs:
		seqs[0].commit()

	# Reset the NO_EVENTS2 flag to its original value
	qshot.sql.events.NO_EVENTS2 = no_events

	# Return the list of sequences that were updated
	return seqs


def set_default_thumbnail(projectname):
	seqs = api._fnd('Sequence', project=projectname)
	seqs.shots  # prefetch all shots

	for q in seqs:
		if not q._thumbnail and q.shots:
			versions = rd.add_latest_version_to_shots(
			    q.shots, map_entity=False, caller='set_default_thumbnail'
			)
			for v in sorted(versions.values(), key=lambda x: x['code']):
				if v['_thumbnail']:
					q.setattr('_thumbnail', v['_thumbnail'])
					break

	if seqs:
		q.commit()


def run(projectname):
	set_default_thumbnail(projectname)
	update_thumbnails(projectname)


if __name__ == '__main__':
	if len(sys.argv) == 2:
		run(sys.argv[1])
	else:
		from qshot.api import _fnd
		projects = _fnd('Project', [['status', 'is', 'Active']],
						add_custom_columns=True)
		for prj in projects:
			if prj.count_sequences:
				print('-' * 100)
				print(prj.count_sequences, prj.code)
				run(prj.code)
	print('Done')
