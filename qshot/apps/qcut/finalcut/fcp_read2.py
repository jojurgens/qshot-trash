import os, sys
from random import randint
from math import floor
import pprint
from qshot.lib.dicts import odict
#from qshot.lib.qpath import Path

import fcp as fcp
import clip as clipClass
import autodesk.importExport as iex
from mayaNodes import *

try:
	import maya.cmds as cmds
	import pymel.all as pymel
	MAYA = True
except:
	cmds = None
	MAYA = False
	import qshot.programs.maya._fake_pymel.pymel as _fake_pymel
	pymel = _fake_pymel.ALL()
	cmds = pymel

MAYA_DEBUG = False # execute Maya functionality. Nothing will actually happen; this is just for debugging
MAYAMAYA = False

##import _dependencies.refresh_modules as rfr
##def refresh():
##	rfr.refresh(fcp, iex, clipClass)


##	def __init__(self):
##		self.calls = []
##		self.shots = {}
##		self.sounds = {}
##	def shotTrack(self, *args, **kwargs):
##		self.calls.append(('shotTrack', args, kwargs))
##		return cmds.shotTrack(*args, **kwargs)
##
##	def setAttr(self, name, value, **kwargs):
##		self.calls.append((name, value, kwargs))

class Clip(object):
	def __init__(self, start, end, clip_info, translator, overrides, isVideo, in_adjustment):
		self._clip_info = clip_info
		self._overrides = overrides
		self._translator = translator
		self._clip_info = clip_info

		self.__dict__.update(clip_info)

		self.__dict__.update({
		    'clip': self._overrides.get('clip'),
		    'sequenceStartTime': self._get_sequenceStartTime(),
		    'sequenceEndTime': self._get_sequenceEndTime(),
		    'name': self.get_name(isVideo),
		    'start': int(self._overrides.get('cut_in', start)),
		    'end': self._overrides.get('cut_out', int(self.end)-1)
		})
		self.__dict__.update({
		    'CUT_IN': self.start,
		    'CUT_OUT': self.end,
		    'SOURCE_IN': getattr(self, 'in'),
		    'SOURCE_OUT': self.out,
		    'EDIT_IN': self.sequenceStartTime,
		    'EDIT_OUT': self.sequenceEndTime,
		})
		self.get_fileInfo()

	def __getattr__(self, key):
		return self.__dict__[key]
	__getitem__ = __getattr__

	def __getstate__(self): # pickling
		data = self.__dict__.copy()
		for k in ('_file_elem', '_translator', 'clipNode', 'file',
		          'mayaNode', 'siblings'):
			if hasattr(self, k):
				del(data[k])
		data['_clip_info'].pop('file', None)
		#import pprint
		#print pprint.pformat(data)

		return data

	def setAttr(self, k, v):
		setattr(self, k, v)

	def __setstate__(self, memo): # pickling
		self.__dict__.update(memo)


	def get_name(self, isVideo):
		clip_name = self._overrides.get("name", self._clip_info.get('name', ''))
		clip_name = clip_name.replace('_animatic.mov', '')
		return clip_name
##		if isVideo:
##			# split of seq name from name. Or maybe not?
##			# dont do this for audio
##			clip_name = clip_name.split('_')[-1] # QVISTEN SOLAN LUDVIG
##			clip_name = clip_name.replace('.', '_') # improve this
##
##		# Note: The XML file could be utf-8, but Maya's nodes and attrs cannot be unicode.
##		# So only use the name if it's valid
##		try:
##			clip_name = clip_name.encode("ascii")
##		except:
##			print ("Clip name contains multi-byte characters, using default name")
##			clip_name = ''
##
##		return iex._getValidClipObjectName( clip_name, isVideo )


	def _get_sequenceStartTime(self):
		if 'edit_in' in self._overrides:
			return int(self._overrides['edit_in'])
		else:
			return int(self.start)

	def _get_sequenceEndTime(self):
		if 'edit_out' in self._overrides:
			return self._overrides['edit_out']
		else:
			end = int(self.end)
			return end - 1

	def get_fileInfo(self):
		self._file_elem = self._clip_info.get("file", None)
		if not self._file_elem:
			self.file_info = None
		else:
			self.file_info = self._file_elem and self._translator.getFile(self._file_elem)
		return self._file_elem, self.file_info


##	def _get_end(self):
##		#if 'cut_out' in self._overrides:
##		return self._overrides.get('cut_out', int(self.end)-1)
##		#else:
##		#	end = int(self.end)
##		#	return end - 1

##		for maya_key, value in clip_info.items():
##			qckut_key = translate(maya_key)
##			if qckut_key in overrides:
##				setattr(self, maya_key, overrides[qckut_key])
##			else:
##				setattr(self, maya_key, value)
#print self.cut_in
#1

##	def __getattr__(self, key):
##		translate_key = translate(key)
##		if translate_key in self.__dict__:
##			return self.__dict__[translate_key]
##		raise KeyError(key)

	def iterkeys(self):
		'''An iterator over sorted keys. This skips private attributes
		(``_clip_info`` and ``_overrides``), so any dict-like functionality will
		not return those. For example, ``clip.values(), clip.items(), clip.keys()``
		will only return the public data.'''
		return iter(sorted([k for k in self.__dict__.keys() \
		                    if k not in ('_clip_info', '_overrides')]))

class Importer(iex.Importer):
	def __init__(self,
	             maya=True,
	             seq_index = 0,
	             imageplanes_create = True,
	             overrides = None,
	             class_clip=Clip,
	             class_mayaNode = Node,
	             class_mayaShot = Shot,
	             class_mayaAudio = Audio,
	             class_mayaShotTrack = ShotTrack,
	             class_mayaCmds = MayaCmds
	             ):
		#del(swallow)
		#ImportExport.__init__(self) # maya
		self.CMDS = MayaCmds()
		self.MAYA = maya
		self.TRACKS_VIDEO = []
		self.TRACKS_AUDIO = []
		# self.SHOTS = odict()
		self.SHOTS2 = []
		#self.CLIP_OBJECTS = odict()
		self.CLIP_OBJECTS2 = []
		self.AUDIOS = odict()

		self.seq_index = seq_index
##		self.startframe_global = 0
##		self.startframe_local = 0
##		self.minimum_shot_offset = 0

		self.config = {
		    'imageplanes_create': True,
		    'imageplanes_checkVideo': False,
		    'imageplanes_use_movie': True
		}

		self.OVERRIDES = overrides or {}

##		import pprint
##		print pprint.pformat(overrides)

		# Reset the list of shotnames on Shot DECREPATE FUCKSHIT
		Shot.__shots__ = []

		super(Importer, self).__init__()

	def _setupLoggingHandlers(self):
		pass

	def doIt(self, fileName):
		"""
		Reads an XML file into Maya. Will generate shots, tracks and audio in Maya that
		corresponds to the tracks and clips in the XML.
		"""
		fileName = unicode(fileName)

		if not os.path.exists(fileName):
			raise OSError(fileName+' does not exist')

		# translate the xml file
		ext = os.path.splitext(fileName)[-1]
		if ext.lower() == ".xml":
			self.translator = fcp.FCP(fileName)
		elif ext.lower() == ".aaf" and self.MAYA: # maya only: translate aaf to xml
			tempdir = tempfile.gettempdir()
			taskId = cmds.aaf2fcp(srcFile=fileName,dstPath=tempdir)
			cmds.aaf2fcp(waitCompletion=taskId)
			# construct the filename and read it
			basePath = os.path.splitext(fileName)[0]
			baseName = os.path.basename(basePath)
			fcpTempfile = tempdir + "/" + baseName + ".xml"
			self.translator = FCP(fcpTempfile)
			cmds.aaf2fcp(terminate=taskId)
##		self.xml_translator = self.translator

		# TODO: determine if this should return quietly, or raise an exception
		if self.translator is None:
			self._closeLoggingHandlers()
			raise Exception("Could not find translator for XML file: %s" % fileName)

		self._setupLoggingHandlers()

		self.translator.readFromFile()

		self.__GET_SEQUENCE = None; del(self.__GET_SEQUENCE)
		'''
		FCP.getSequence: Result of xml parsing. Contains:

		name			= name of the sequence
		duration 		= duration in frames
		framerate 		= in frames per second
		timecode		= timecode string
		video_tracks 	= list of video track SubElements. Use getTrack to
						  read the contents
		audio_tracks	= list of audio track SubElements. Use getTrack to
						  read the contents
						  '''
		import time
		tm = time.time()
		self.seq_info = self.translator.getSequence(seq_index=self.seq_index)
		#print 'Parsed XML in %s seconds' % round(time.time()-tm, 4)
		self.sequence_count = len(self.translator.sequences_all)


		# Set the maya frame rate to whatever the sequence's frame rate is
		if self.MAYA:
			self.maya_applyFrameRate()

		if self.MAYA:
			# read timecode
			timecode = self.seq_info.get("timecode", None)
			if timecode is not None:
				iex._setTimeCode( timecode )

		video_tracks = self.seq_info.get("video_tracks", None)

		# Inverting track orders to respect original FCP evaluation order
		# audio dont need to be inverted
		video_tracks.reverse()

		self.__DO_READ_TRACKS = None; del(self.__DO_READ_TRACKS)

		if video_tracks is not None:
			for i, track in enumerate(video_tracks):
				self._readTrack(track, True, i)

		audio_tracks = self.seq_info.get("audio_tracks", None)

		if audio_tracks is not None:
			for i, track in enumerate(audio_tracks):
				self._readTrack(track, False, i)

		self.maya_applyLinks()

		# final Maya cleanup
		if self.MAYA:
			self.maya_setImagePlaneType()
			self.maya_cleanupNaming()
			#self.createCutNode()

		self._closeLoggingHandlers()

	def maya_applyLinks(self):
		"""
		Read the link information and associate audio clips to shots
		"""

		# Link info is a list of dictionaries
		link_info = self.translator.getLinks()
		for link in link_info:
			pass
##			# note: Maya currently only supports linking of one
##			# audio clip to one video clip.
##			audio = None
##			video = None
##			for clip in link.itervalues():
##				mayaNode = self.clip_dict.get(clip, None)
##				if mayaNode is not None:
##					type = cmds.nodeType(mayaNode)
##					if type == "shot":
##						video = mayaNode
##					elif type == "audio":
##						audio = mayaNode
##			if audio is not None and video is not None:
##				self.CMDS.shot(video, e=1, linkAudio=audio)


	def maya_checkFrameRates(self, elem, elem_info): # added better error message
		"""
		Check that the frame rate for the given element matches the sequence (i.e Maya) frame rate.
		If it does not, log an error.
		"""
		fps = cmds.currentUnit(q=1, time=1)
		fps = [k for k, v in iex.mayaFrameRates.iteritems() if v == fps][0]
		elemFPS = elem_info.get("framerate", None)
		if elemFPS is not None and elemFPS != fps:
			self.translator.logger.error(("Frame rate for %s (%s) does not not match"
			                              "sequence frame rate (%s)")\
			                             % (self.translator.formatErrorElement(elem), elemFPS, fps))

	def _readTrack(self, track, isVideo, track_num):
		track_info = self.translator.getTrack(track)

		# i forgot where the sorting happens
		sortedShits = [float(self.translator.getClip(clip)['start'])\
		               for clip in track_info["clip_list"]]
		for i, v in enumerate(sortedShits):
			if i>0:
				assert v > sortedShits[i-1], 'Shit aint sorted right'

		# Ensure that track frame rate matches sequence frame rate
		if self.MAYA:
			self.maya_checkFrameRates(track, track_info)

		trackNum = 0
		if isVideo and self.MAYA:
			trackNum = self.CMDS.shotTrack(q=1, numTracks=1) + 1
##			assert trackNum == len(self.TRACKS_VIDEO) + 1, (trackNum, len(self.TRACKS_VIDEO) + 1)
		elif isVideo:
			# todo: This is wrong wrong wrong, but does it matter?
			# How does the shotTrack command work?
			trackNum = len(self.TRACKS_VIDEO) + 1 # wrooooong
		elif self.MAYA:
			trackNum = cmds.audioTrack(q=1, numTracks=1) + 1
		else:
			trackNum  = len(self.TRACKS_AUDIO) + 1

		locked = track_info.get("locked", False)

		# Precompute the real start, stop and centers for every clipItem
		# these arent necessarely the one read from the file when transition clips are involved
		# in these cases values are always -1

		transitions = []		#boolean that indicates if the clip at index is a clip or a transition
		starts = []
		ends = []
		alignments = []			# alignment value read from the XML file, valid only for transitions
		in_adjustments = []     # media offset that must be apply to the right due to the removal of overlaps
		transvestites = []      # transition info (refactoring)

		# Initialise the starts and ends with the XML file values
		for clip in track_info["clip_list"]:
			self.__GET_TRANSITIONS = 1; del(self.__GET_TRANSITIONS)

			trans = {}
			isTransition, start, end, alignment = self._getTransitionInfo( clip )
			transvestites.append({
			    'isTransition': isTransition,
			    'start': start,
			    'end': end,
			    'alignment': alignment,
			    'in_adjustments': 0.0
			})
			transitions.append( isTransition )
			starts.append( start )
			ends.append( end )
			alignments.append( alignment )
			in_adjustments.append( 0.0 )


		FUCKETI = []
		for i, clip in enumerate(track_info["clip_list"]):
			clip_info = self.translator.getClip(clip)
			FUCKETI.append({
			    'num': i,
			    'clip_info': clip_info,
			    'start': float(clip_info['start']),
			    'end': float(clip_info['end']),
			    'in': float(clip_info.get('in',-1)), # transition clips have no in/out
			    'out': float(clip_info.get('out',-1)),
			    'framerate': int(clip_info.get('framerate', -1)),
			    'transition': transvestites[i]['isTransition'],
			    'transition_alignment': transvestites[i]['alignment']
			})
		#del(clip,i,clip_info)

		# Find the transition clips and check how they should be applied
		for i, clip in enumerate(track_info["clip_list"]):

			# jj transition fuckery
			if transitions[i]:
				# defermine on which side(s) the clip should be applied the fix

				applyLeft = False
				applyRight = False

				if i > 0 and ends[i-1] == -1:
					applyLeft = True

				if i < len( starts )-1 and starts[i+1] == -1:
					applyRight = True

				# Compute a transiton time matching the determine the transition alignment
				transitionTime = 0

				if alignments[i] == "center":
					transitionTime = float(int((ends[i]+starts[i])/2))
				elif alignments[i] == "start-black" or alignments[i] == "start":
					transitionTime = starts[i]
				elif alignments[i] == "end-black" or alignments[i] == "end":
					transitionTime = ends[i]
				elif applyLeft and applyRight:
					transitionTime = float(int((ends[i]+starts[i])/2))
				elif applyLeft:
					transitionTime = ends[i]
				elif applyRight:
					transitionTime = starts[i]

				# apply computed transition time to prev and next clips
				if applyLeft:
					ends[i-1] = transitionTime
				if applyRight:
					starts[i+1] = transitionTime
					in_adjustments[i+1] = transitionTime - starts[i]


		# Read the clips (without the transitions, no bitch, WITH transitions outside Maya)
		for i, clip in enumerate(track_info["clip_list"]):
			if not transitions[i]:
				# we got a shot, create it in Maya
				# If running outside Maya, this only inits the Shot object
				self.__DO_READ_CLIP = 1; del(self.__DO_READ_CLIP)
				shot = self._readClip(clip, isVideo, starts[i], ends[i],
				                      in_adjustments[i], track_num)

##				# Just add transition info here for now. Gonna refactor.
##				shot.update({
##				    '_transition': transvestites[i]['isTransition'],
##				    '_transition_start': transvestites[i]['start'],
##				    '_transition_end': transvestites[i]['end'],
##				    '_transition_alignment': transvestites[i]['alignment']})

				# TODO: make sure trackNum and shot -determineTrack return the
				# same number!
##				self.TRACKS_VIDEO.append(ShotTrack(shot, self.MAYA, lock=locked))
				if self.MAYA:
					if isVideo:
						shot.setAttr('track', trackNum)
						self.CMDS.shotTrack(shot, lock=locked)
				else:
					shot.setAttr('order', trackNum)

# this is wrong wrong wrong outside maya. Do we need it?
#original:
##				if self.MAYA:
##					# TODO: Do we need this outside Maya?
##					if isVideo:
##						cmds.setAttr((shot + ".track"), trackNum)
##						self.CMDS.shotTrack(shot, lock=locked)
##					else:
##						cmds.setAttr((shot + ".order"), trackNum)

	# def _getTransitionInfo( self, clip ):

	def _readClip(self, clip, isVideo, start, end, in_adjustment, track_num): # param in_adjustment Some shit to do with transitions
		# TODO: ensure that we don't already have a shot with the same shot name in
		# the scene

		# TODO: ensure that the rate associated with the clip is the same as the
		# rate of the whole sequence. Can Maya support playback of different shots
		# at different rates? (I'm guessing no)

		# TODO: figure out how the naming should work. Should the shot/audio node's
		# name also match the "name" specified in the EDL?

		if start == -1:
			self.logger.warning("Importer._readClip, start parameter == -1, clip not loaded")
			return

		if end == -1:
			self.logger.warning("Importer._readClip, end parameter == -1, clip not loaded")
			return


		# Extract all clip data from xml
		clip_info = self.translator.getClip(clip)
##		clip_info['FUCK'] = {
##		    'in': clip_info['in'],
##		    'out': clip_info['out'],
##		    'start': clip_info['start'],
##		    'end': clip_info['end'],
##		    'in_adjustment': in_adjustment
##		}

		# Get clip's id
		# Each clip is identified by the uuid (FinalCut) or clip id (Premiere)
		# TODO: Merge id and uuid
		clipId = clip_info.get('uuid', clip_info.get('id'))

		# Overrides may be passed from outside. They are keyed by id, and may
		# contain overrides for cut points, name, footage (for imagePlane)
		overrides = self.OVERRIDES.get(clipId, {})
		CLIP = Clip(start, end, clip_info, self.translator, overrides, isVideo, in_adjustment)
		CLIP.safeName = CLIP.name.replace('.','_')
		CLIP.safeName = iex._getValidClipObjectName(CLIP.safeName, isVideo)
		#CLIP.reallyFuckingGreatName = CLIP.name.replace('_animatic.mov', '')

		# Ensure that clip frame rate matches sequence frame rate
		if self.MAYA: # ???
			self.maya_checkFrameRates(clip, clip_info)
		self.maya_setNamespace(CLIP) # maya only

		# clipIn: used by audio, clipZeroOffset; calculated in some way based on transitions or whatever
		clipIn = float(clip_info.get("in", 0))
		clipIn += in_adjustment

		clipNode = None


		if isVideo and not MAYAMAYA:
				self.SHOTS2.append(CLIP)
		elif isVideo:
			self.__CREATE_SHOT = 1; del(self.__CREATE_SHOT)
			#-------------------------------------------------------------------
			def createShot():
				# sequenceEndTime (edit_out) minus one!!! - if override NOT!!!
				adjustedEnd = float(end)
				adjustedEnd -= 1			#Final frame in editorial is always exclusive bug 342715

				if not overrides:
					assert adjustedEnd == CLIP.end == CLIP.sequenceEndTime

				# SOLAN HACKSHIT or maybe always, YEAH!
				# DDO NAME SHITFUCK HERE,


				mayaNode = Shot(CLIP.name, self.MAYA, siblings=self.SHOTS2)
				#shotNode.name = CLIP.reallyFuckingGreatName

				# self.SHOTS[mayaNode] = mayaNode
				self.SHOTS2.append(mayaNode)
				#self.CLIP_OBJECTS[mayaNode] = CLIP
				self.CLIP_OBJECTS2.append(CLIP)
				CLIP.mayaNode = mayaNode
				CLIP.clipNode = mayaNode # DECREPATE
				mayaNode.CLIP = CLIP

				# Maya: Edit shot values
				args = dict(
				    shotName          = CLIP.name,
				    sequenceStartTime = CLIP.sequenceStartTime,# - 1000,
				    sequenceEndTime   = CLIP.sequenceEndTime,# - 1000,
				    #clipZeroOffset    = int(clipIn),
				    # fuck offset, use edit for now TEMP HACK maybe
				    clipZeroOffset    = CLIP.sequenceStartTime,
				    startTime         = CLIP.start,			# Make Maya start/end the same as
				    endTime           = CLIP.end,		# sequence start/end. Maya sequenceStart/end is not transoorted through EDL
				    mute              = (clip_info.get("enabled",True) == False) )
				mayaNode.edit(**args)

				# TODO: write out camera info as meta-data, perhaps??
				if self.MAYA:
					self.maya_createCamera(mayaNode)

				return mayaNode

			mayaNode = createShot()
			#-------------------------------------------------------------------
		else:
			#self.__CREATE_AUDIO = 1; del(self.__CREATE_AUDIO)
			#def maya_createAudio():
			mayaNode = self.maya_createAudio(CLIP, end, clipIn, clip_info, start)
			# end create audio
			#return mayaNode
			#mayaNode = maya_createAudio()

		#-----------------------------------------------------------------------
		# Store the minimum frame of the sequence
		# maybe ask if isVideo here; in case audio overshoots
		if self.minFrameInFile is None or start < self.minFrameInFile:
			self.minFrameInFile = start
		#-----------------------------------------------------------------------


		# Get/set clip source (image plane/audio file)
		if self.MAYA or MAYA_DEBUG:
			if isVideo: # IF isVideo ADD IMAGE PLANE
				self.maya_addClipElement(CLIP, mayaNode, isVideo)
			self.clip_dict[clip] = mayaNode

			# Add xml stuff and some other data (directly to dict to avoid errors in maya)
			mayaNode.update(**{
				'track_num': track_num,
				'_xml_clip':clip,
				'_xml_clip_info':clip_info,
				'_file_info':CLIP.file_info,
				'id': clip_info.get('uuid', clip_info.get('id')),
				'transition': clip_info.get('transition'),
				#'SOURCE_IN': clip_info['in'],  # clipIn
				#'head_in': CLIP.cut_in - clip_info['in'],  # clipIn
				#'SOURCE_OUT': 123456789,
			})

		# rest namespace to root
		if MAYA:
			cmds.namespace(set=':')
			return mayaNode
		return CLIP

	def maya_setNamespace(self, CLIP):
		'''Set namespace before creating any shot nodes'''
		if not pymel.namespace(exists=CLIP.safeName):
			pymel.namespace(set=':')
			try:
				# wtf
				pymel.namespace(add=CLIP.safeName)
			except:
				pass
		pymel.namespace(set=CLIP.safeName)

	def maya_createAudio(self, CLIP, end, clipIn, clip_info, start):
		clipNode = Audio(name='audio', maya=self.MAYA)
		CLIP.audioNode = clipNode
		self.AUDIOS[clipNode] = clipNode

		# Add audio to sequenceManager (not w shots? Theyre prolly always in sequenceManager)
		if self.MAYA:
			cmds.sequenceManager(attachSequencerAudio = clipNode)

		# edit audio values
		clipNode.edit(
	                offset = start,
	                sourceStart = clipIn,
	                sourceEnd = float(clip_info.get("out", 1)),
	                endTime = end,
	                mute = (clip_info.get("enabled",True) == False))
		return clipNode

	def maya_createCamera(self, clipNode):
		# Create camera and add connect shot
		cameraNode = cmds.camera(name='camera')[0]
		clipNode.edit(currentCamera=cameraNode)


	def maya_addClipElement(self, CLIP, clipNode, isVideo):
		'''
		Get path to source footage (movie used in editing project)

		Original Autodesk comment
		TODO: convert from pathurl to an abs path that Maya knows how to read
		Or, just use the file-name and assume it's in the Maya project?
		self.config = {
		   'imageplanes_create': True,
		   'imageplanes_checkVideo': False,
		   'imageplanes_use_movie': False
		}
		'''
		if not MAYA and not MAYA_DEBUG:
			raise Exception('This method can only be used inside Maya')

		# Ensure that file frame rate matches sequence frame rate
		if MAYA and CLIP.file_info: # why is this missing somewhere solan q26
			self.maya_checkFrameRates(CLIP._file_elem, CLIP.file_info)

		if not self.config['imageplanes_create']:
			return

		backgroundMovie = CLIP.clip
		#if "pathurl" in file_info or 'clip' in CLIP:
		if backgroundMovie:
			# create image plane
			# Figure out automatically whether to use image sequence or video
			if isVideo:
				if '.mov' in backgroundMovie.lower() or '.avi' in backgroundMovie.lower():
					# this is flaky. Careful!
					self.maya_createImagePlane_movie(CLIP, clipNode)
				else:
					self.maya_createImagePlane_imseq(CLIP)
			else:
				# add audio
				try:
					url = file_info["pathurl"]
					clipNode.edit(file=url)
				except:
					self.translator.logger.warning("Could not open audio file %s. File not found, or audio format not supported" % file_info["pathurl"])

	def maya_createImagePlane_imseq(self, CLIP):
		if not self.MAYA and not MAYA_DEBUG:
			raise Exception('This method can only be used inside Maya')
		clipNode = CLIP.clipNode
		pung = clipNode.edit(clip=CLIP.clip)

		self.CMDS.setAttr( (clipNode + ".clipDuration"), CLIP.end-CLIP.start+1) # num frames in source footage
		self.CMDS.setAttr( (clipNode + ".clipValid"), 1)
		self.CMDS.setAttr( (clipNode + ".clipScale"), 1) #FCP Speed Effect not supported yet


	def maya_createImagePlane_movie(self, CLIP, clipNode):
		if not self.MAYA:
			raise Exception('This method can only be used inside Maya')
		# query the frameCount. If this raises an error, it could be because
		# the movie format is not supported on this platform
		def python_64bit(): # maya 64 bit query?
			versionData = sys.version.split(' ')
			for i in range(len(versionData)):
				if versionData[i] == 'bit':
					return versionData[i-1] == '64'

		file_info = CLIP.file_info
		movie = CLIP.clip
		if not python_64bit() and '.mov' in movie.lower():
			print 'Quicktime movies are not supported on 64 bit Maya'
			return

		if self.MAYA:
			try:# TODO: Use mediaInfo when standalone? Do we need this?
				frameCount = cmds.movieInfo(movie, frameCount=1)[0] # mediaInfo
			except:
				# self.translator.logger.warning("Could not open video file %s. File could be corrupt, or movie format is not supported on this platform" % movie)
				frameCount = 0

		# if video, check resolution etc. This is slow and should be cached somehwere
		if self.config['imageplanes_checkVideo'] and self.MAYA \
	       and ('.mov' in movie or '.avi' in movie):
			video_height = file_info.get("height", None)
			if video_height is not None:
				cmds.setAttr( (clipNode + ".hResolution"), int(video_height))

			video_width = file_info.get("width", None)
			if video_width is not None:
				self.CMDS.setAttr( (clipNode + ".wResolution"), int(video_width))

		# Set path to the footage used in the edit; will be used as imagePlane
		# When inside Maya, only set the file attr - ie the imagePlane, when we really want to
		if not self.MAYA or self.config['imageplanes_create']: # hmm, outside maya, you say?
			clipNode.edit(clip=movie)

			if self.MAYA:
				self.CMDS.setAttr( (clipNode + ".clipDuration"), frameCount) # num frames in source footage
				self.CMDS.setAttr( (clipNode + ".clipValid"), 1)
				self.CMDS.setAttr( (clipNode + ".clipScale"), 1) #FCP Speed Effect not supported yet

	def maya_setImagePlaneType(self):
		for plane in cmds.ls(type='imagePlane'):
			cmds.setAttr(plane+'.type', 0)

	def maya_applyFrameRate(self):
		timeUnit = self.seq_info.get("framerate", None)
		mayaTimeUnit = iex.mayaFrameRates.get(timeUnit, None)
		if mayaTimeUnit is None:
			if timeUnit is None:
				self.translator.warning("Sequence did not specify frame rate. "
			                            "Using current frame rate")
			else:
				self.translator.error("Maya does not support frame rate: %d" % timeUnit)
		elif cmds.currentUnit(q=1, time=1) != mayaTimeUnit:
			cmds.currentUnit(time=mayaTimeUnit)

	def maya_cleanupNaming(self):
		cameras = [cam.getParent() for cam in pymel.ls('*:camera*', type='camera')]
		[cam.rename(cam.split(':')[0]+':camera') for cam in cameras]

		[node.rename(node.split(':')[0]+':shot') for node in pymel.ls('*:shot*', type='shot')]


##def createShotInfoNode(shots):
##	#shots = extract_data(self.SHOT)
##	for shot in shots:
##		for k, v in shot.items():
##			if not isinstance(v, (basestring, int, float, bool, dict, list, tuple))\
##		       or k.startswith('_') or k=='FUCK':
##				del(data[k])# = (False,False,False,False)
##			if isinstance(v, Path):
##				data[k] = v.str
##	shotInfoNode = p.mel
##	if not pymel.attributeQuery('notes', ex=1, n=cameraNodes[0]):
##		pymel.addAttr(cameraNodes[0], ln='notes', dt='string', sn='nt')
##		pymel.setAttr(cameraNodes[0]+'.notes', pprint.pformat(data), type='string')



def extract_data(shotlist):#
	'''Extracts the main data from an Importer object for use in guis etc.'''
	if not isinstance(shotlist, list):
		raise TypeError('Expected list, got %s' % str(type(shotlist)))
	# Take sHots, not whole importer shit
	data = []
	if not MAYAMAYA:
		for i, shot in enumerate(shotlist):
			extra_data = shot.__dict__.copy()
			# make pickleable
			del(extra_data['_clip_info']) # decrepate
			del(extra_data['file']) # decrepate
			del(extra_data['_file_elem']) # decrepate
			del(extra_data['_translator']) # decrepate
			if extra_data['_file']:
				extra_data['_file'] = extra_data['_file'].copy()
				extra_data['_file'].update(extra_data.pop('file_info'))

			KUK = {
				    'cut_order': i+1,
				    'id': shot.id ,
				    'name': shot.name,
				    'cut_in': int(shot.CUT_IN),
				    'cut_out': int(shot.CUT_OUT),
				    'edit_in': int(shot.sequenceStartTime),
				    'edit_out': int(shot.sequenceEndTime),
				    'source_in': int(shot.SOURCE_IN),
				    'source_out': int(shot.SOURCE_OUT),
				    'global_in': -1,
				    'global_out': -1,
				    'head_in': -1,
				    'tail_out': -1,
				    'xml': -1,
				    'duration': shot.duration,
				    'duration_orig': shot.duration,
				    'transition': shot.transition,
				    'mute': -1,
				    'extra': extra_data,
				    #'clip': shot.file_info.get('pathurl', 'nada'),
				    'zero_offset':-1
			}
			if hasattr(shot, '_file_info'):
				KUK['clip'] = shot.file_info.get('pathurl', 'nada')
			else:
				KUK['clip'] = ''

			data.append(KUK)
	else:
		for i, shotObj in enumerate(shotlist):
			shot = {'extra':{}}
			for k in (shotObj.keys()):
				if k.startswith('_') or k in ('MAYA', 'shotName'):
					continue
				else:
					shot[k] = shotObj[k]
			x = shotObj._xml_clip_info

			shot['xml'] = ('''%s - %s/%s (start - xin/xstart/start),
%s - %s/%s (end - xout/xend)''' \
				% (shotObj.startTime, x['start'], x['in'],
				   shotObj.endTime, x['end'], x['out']))

			shot['source_in'] = int(shotObj.CLIP.SOURCE_IN)
			shot['source_out'] = int(shotObj.CLIP.SOURCE_OUT)

			shot['extra'] = {'clip': shotObj._xml_clip_info.copy()}
			del(shot['extra']['clip']['file'])
			if not isinstance(shot['extra']['clip']['_file'], basestring):# why fail sometimes
				shot['extra']['file'] = shot['extra']['clip'].pop('_file').copy()
			#shot['extra']['file'].update(shotObj._file_info)

	##		dict([(k, v) \
	##		                     for k, v in shotObj._xml_clip_info.items() \
	##		                     if k!='file'])
	##		shot['file_info'] = shotObj._file_info
			shot['name'] = unicode(shot['name'])
			#shot['message'] = ''

			# path may be empty if using placeholders etc
			if shotObj._file_info:
				shot['clip'] = shotObj._file_info.get('pathurl', 'nada')
			else:
				shot['clip'] = 'none'

			shot['cutOrder'] = i+1
			data.append(shot)
	return data

TRANSLATE_KEYS = (
    ('cutOrder',          'cut_order'),
    #('name',              'name'),
    #('startTime',         'cut_in'), #
    ('start',             'cut_in'),
    #('endTime',           'cut_out'),
    ('end',               'cut_out'), #
    ('startTime_orig',    'cut_in_orig'),
    ('endTime_orig',      'cut_out_orig'),
    ('sequenceStartTime', 'edit_in'),
    ('sequenceEndTime',   'edit_out'),
    ('sequenceStartTime_orig', 'edit_in_orig'),
    ('sequenceEndTime_orig',   'edit_out_orig'),
    #('length',            'length'),
    #('mute',              'mute'),
    ('clipZeroOffset',    'zero_offset'),
    #('clip',              'clip'),
    ('clipOrig',          'clip_orig')
)

def translate(key):
	for k1, k2 in TRANSLATE_KEYS:
		#print key, k1, k2
		if key==k1:
			return k2
		if key==k2:
			return k1
	return key

##def translate_dict(data, overrides):
##	translated = {}
##	for maya_key, value in data.items():
##		qckut_key = translate(maya_key)
##		if qckut_key in overrides:
##			setattr(translated, maya_key, overrides[qckut_key])
##		else:
##			setattr(translated, maya_key, value)
##	return translated




def main(fileName, startframe_global=None, startframe_local=None,
             maya=True, minimum_shot_offset=False, imageplanes_create=True, overrides=None):
	"""
	Imports the specified file using the EDL Importer class.
	"""
	kwargs = locals().copy()
	del(kwargs['fileName'])
	fileName = fileName
	importer = Importer(**kwargs)
	importer.doIt(fileName)
	return importer

if __name__=='__main__':
	import qcut
	cutList = main(qcut.xml_fcp,
	                  startframe_global=None,
		              startframe_local=None,
	                  maya=False,
		              minimum_shot_offset=None)
	cutList