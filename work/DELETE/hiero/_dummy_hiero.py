'''
Fake classes that simulate Hiero behaviour. Used for unittesting with standalone Python.
'''
from qshot.lib.qpath import Path

class HieroProject:
	def clipsBin(self):
		return ClipsBin()

def newProject():
	return HieroProject()

class ClipsBin:
	def __init__(self):
		self.items = []
	def addItem(self, item):
		self.items.append(item)

class Bin:
	def __init__(self, name):
		self.name = name
		self.items = []
	def addItem(self, item):
		self.items.append(item)

class BinItem:
	def __init__(self, item):
		self.item = item

class Clip:
	def __init__(self, source):
		self.source = source

class MediaSource(Path):
	pass

class Sequence:
	def __init__(self, name):
		self.name = name
		self.tracks =[]
	def addTrack(self, track):
		self.tracks.append(track)
	def setOutTime(self, out):
		self.outTime = out


class VideoTrack:
	def __init__(self, name):
		self.name = name
		self.items = []
		self.trackItems = []
	def addItem(self, item):
		self.items.append(item)
	def createTrackItem(self, name):
		self.trackItems.append(TrackItem(name))
		return self.trackItems[-1]
	def addTrackItem(self, name):
		self.trackItems.append(TrackItem(name))

class TrackItem:
	def __init__(self, name):
		self.name = name
		self.source, self.sourceIn, self.sourceOut, self.timelineIn, self.timelineOut\
		    = None,None,None,None,None
	def setSource(self, source):
		self.source = source
	def setSourceIn(self, in_):
		self.sourceIn = in_
	def setSourceOut(self, out):
		self.sourceOut = out
	def setTimelineIn(self, in_):
		self.timelineIn = in_
	def setTimelineOut(self, out):
		self.timelineOut = out