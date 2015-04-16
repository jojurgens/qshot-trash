import hiero
import hiero as hi
import hiero.ui as ui
from PySide.QtGui import QApplication

def currentProject():
    return currentSequence().project()

def currentSequence():
    return ui.currentViewer().player().sequence()

def add_to_globals():
	import __main__
	__main__.currentProject = currentProject
	__main__.currentSequence = currentSequence
	__main__.findAll = findAll
	__main__.clips = clips

def findAll(rootbin=None, clips=None, sequences=None): # rootbin,clips,sequences=None,[],[]

	"""Recursively find all clips and sequences in a bin.
     If started from the root bin of a project it will return
     all clips and sequences in the entire project.
     """
	if not rootbin:
		rootbin = currentProject().clipsBin()
	clips = clips or []
	sequences = sequences or []
	if not isinstance(rootbin, list):
		rootbin = [rootbin]

	for s in rootbin:
		if isinstance(s, hiero.core.Bin):
			for item in s.items():
				if isinstance(item, hiero.core.BinItem) and hasattr(item, "activeItem"):
					if isinstance(item.activeItem(), hiero.core.Clip):
						clips.append(item.activeItem())
					if isinstance(item.activeItem(), hiero.core.Sequence):
						sequences.append(item.activeItem())
				elif isinstance(item, hiero.core.Bin):
					findAllItems([item], clips, sequences)
		elif isinstance(s, hiero.core.BinItem) and hasattr(s, "activeItem"):
			if isinstance(s.activeItem(), hiero.core.Clip):
				clips.append(s.activeItem())
			if isinstance(s.activeItem(), hiero.core.Sequence):
				sequences.append(s.activeItem())

	return clips, sequences

findAllItems = findAll

def clips():
	return findAll()[0]


def openViewers():
	'''Find all open Viewers
	'''
	allViewers = []
	for widget in QApplication.allWidgets():
		if "viewer" in widget.objectName():
			widget.setFocus()
			view = hiero.ui.activeView()
			allViewers.append(view)

	return allViewers

def findViewer(self, sequence, start=None):
	'''Find a specific Viewer
	'''
	for widget in QApplication.allWidgets():
		try:
			if widget.windowTitle() == sequence.name() and "viewer" in widget.objectName():
				widget.setFocus()
				if hiero.ui.activeView().player().sequence() == sequence:
					return hiero.ui.activeView()
				else:
					continue
		except:
			pass

	return None
"""

def allTrackItems(self, onlyOpen=False):
	'''Search projects for all track items in all sequences.
	   Optionally, only search sequences that are opened in a Viewer.
	'''
	trackItems = []
	if not onlyOpen:
		for project in hiero.core.projects():
			bin = project.clipsBin()
			clips, sequences = self.findAllItems(bin.items(), [], [])
			for sequence in sequences:
				items = self.trackItems(sequence)
				trackItems += items
	else:
		openViewers = self.openViewers()
		for viewer in openViewers:
			sequence = viewer.player().sequence()
			if isinstance(sequence, hiero.core.Sequence):
				items = self.trackItems(sequence)
				trackItems += items

	return trackItems

def trackItems(self, sequence):
	'''Get all track items from a sequence
	'''
	trackItems = []
	for track in sequence:
		for ti in track:
			link = False
			if ti not in trackItems:
				for item in trackItems:
					if ti in item.linkedItems():
						link = True
				if not link:
					trackItems.append(ti)
				else:
					pass

	return trackItems

def FindOrCreateTrack(self, sequence, trackName):
	track = None
	isNewTrack = False
	# Look for existing track
	for existingtrack in sequence.videoTracks():
		if existingtrack.trackName() == trackName:
			track = existingtrack
			break

	# No existing track. Create new video track
	if track is None:
		track = hiero.core.VideoTrack(str(trackName))
		sequence.addTrack(track)
		isNewTrack = True

	return track, isNewTrack
"""