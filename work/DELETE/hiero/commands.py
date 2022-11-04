import hiero
import hiero as hi
import hiero.ui as ui
import hiero.core as hc
from PySide.QtGui import QApplication

__all__ = ['currentProject', 'currentSequence', 'clips', 'sequences', 'openViewers',
           'findViewer', 'wing', 'qshotgui', 'selected']



def _add_to_globals():
	"""Lazy bastard"""
	import __main__
	__main__.currentProject = currentProject
	__main__.currentSequence = currentSequence
	__main__.selected = selected
	__main__.clips = clips
	__main__.sequences = sequences
	__main__.openViewers = openViewers
	__main__.findViewer = findViewer
	__main__.qshotgui = qshotgui
	__main__.wing = wing

def currentProject():
	return currentSequence().project()

def currentSequence():
	return ui.currentViewer().player().sequence()


"""
reconnect media ha ha wha didnt work *Carls reel)

import hiero.core as hc
project = hc.projects()[0]
sequences = project.sequences()
clipsBin = project.clipsBin()
for seq in sequences:
   for track in seq.videoTracks():
      for item in track.items():
         # Create a clip with the new media source
         clip = hc.Clip(hc.MediaSource(r"N:\knutsen\offline\output_editorial\Knutsen Reel2\Footage\EXR_trk1\Knutsen Reel2_trk1_1440x778_linear_v01.%07d.exr"))
         # Add clip to bin.
         clipsBin.addItem(hc.BinItem(clip))
         # Replace the source of the track item with new clip
         item.setSource(clip);

"""
##def selected():
##	class _geTseleCtioN(object):
##		kAlwaysReturnActiveItem = True # Change me to False if you want BinItems rather than Clips/Sequences in the BinView
##		def __init__(self):
##			self._selection = []
##			view = hiero.ui.activeView()
##
##			if hasattr(view, 'selection'):
##				selection = view.selection()
##
##				# If we're in the BinView, we pretty much always want the activeItem, so whack that in...
##				if isinstance(view,hiero.ui.BinView):
##					if self.kAlwaysReturnActiveItem:
##						self._selection = [(item.activeItem() if hasattr(item,'activeItem') else item) for item in selection]
##
##						# We  special case when a Project is selected, as the default selection method returns a Bin('Sequences') item, not a Project.
##						indices_to_replace = [i for i, item in enumerate(self._selection) if (hasattr(item,'parentBin') and isinstance(item.parentBin(), hiero.core.Project))]
##						for ix in indices_to_replace:
##							self._selection[ix] = self._selection[ix].parentBin()
##
##					else:
##						self._selection = selection
##
##				elif isinstance(view,(hiero.ui.TimelineEditor, hiero.ui.SpreadsheetView)):
##					self._selection = selection
##
##	selected = _geTseleCtioN()
##	return selected._selection


# not sure we need this
def _findAll(rootbin=None, clips=None, sequences=None): # rootbin,clips,sequences=None,[],[]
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
		if isinstance(s, hi.core.Bin):
			for item in s.items():
				if isinstance(item, hi.core.BinItem) and hasattr(item, "activeItem"):
					if isinstance(item.activeItem(), hi.core.Clip):
						clips.append(item.activeItem())
					if isinstance(item.activeItem(), hi.core.Sequence):
						sequences.append(item.activeItem())
				elif isinstance(item, hi.core.Bin):
					_findAll([item], clips, sequences)
		elif isinstance(s, hi.core.BinItem) and hasattr(s, "activeItem"):
			if isinstance(s.activeItem(), hi.core.Clip):
				clips.append(s.activeItem())
			if isinstance(s.activeItem(), hi.core.Sequence):
				sequences.append(s.activeItem())

	return clips, sequences


# not sure we need this
def clips():
	"""Not sure we need this""" # well, maybe all, in project, in bin"""
	return _findAll()[0]

def sequences():
	"""Not sure we need this""" # well, maybe all, in project, in bin"""
	return _findAll()[0]

def findAll(what, *args, **kwargs):
	"""Calls hiero.corefindItems on all open projects"""
	projects = hc.projects()
	things = []
	for pr in projects:
		things.extend(hc.findItems(pr, what, *args, **kwargs))
	return things

def mediaSources():
	sources = {}
	for c in findAll('Clip'):
		source = c.mediaSource()
		sources[source.firstpath()] = source
	return sources


def openViewers():
	"""Find all open Viewers"""
	allViewers = []
	for widget in QApplication.allWidgets():
		if "viewer" in widget.objectName():
			widget.setFocus()
			view = hi.ui.activeView()
			allViewers.append(view)

	return allViewers

def findViewer(self, sequence, start=None):
	'''Find a specific Viewer
	'''
	for widget in QApplication.allWidgets():
		try:
			if widget.windowTitle() == sequence.name() and "viewer" in widget.objectName():
				widget.setFocus()
				if hi.ui.activeView().player().sequence() == sequence:
					return hi.ui.activeView()
				else:
					continue
		except:
			pass

	return None


def wing():
	'''Set up WingIDE as Python debugger'''
	import os, sys
	if os.path.exists(r'C:\Program Files (x86)\Wing IDE 5.1'):
		sys.path.append(r'C:\Program Files (x86)\Wing IDE 5.1')
	else:
		sys.path.append(r'C:\Program Files (x86)\Wing IDE 5.0')
	import wingdbstub

	Ensure = wingdbstub.Ensure
	Ensure()

def qshotgui():
	import qshot.programs.hiero.hiero_qshot_pyside as 	hiero_qshot
	hiero_qshot.main()

"""

def allTrackItems(self, onlyOpen=False):
	'''Search projects for all track items in all sequences.
	   Optionally, only search sequences that are opened in a Viewer.
	'''
	trackItems = []
	if not onlyOpen:
		for project in hi.core.projects():
			bin = project.clipsBin()
			clips, sequences = self.findAllItems(bin.items(), [], [])
			for sequence in sequences:
				items = self.trackItems(sequence)
				trackItems += items
	else:
		openViewers = self.openViewers()
		for viewer in openViewers:
			sequence = viewer.player().sequence()
			if isinstance(sequence, hi.core.Sequence):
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
		track = hi.core.VideoTrack(str(trackName))
		sequence.addTrack(track)
		isNewTrack = True

	return track, isNewTrack
"""