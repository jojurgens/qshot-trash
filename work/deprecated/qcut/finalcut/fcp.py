from __future__ import print_function
from .autodesk.translator import *
import xml.etree.cElementTree as ET

from . import autodesk.fcp


def extract_all(item, result):
	if item is None:
		return None
	children = item.getchildren()
	if children:
		result[item.tag] = {}
		for child in children:
			extract_all(child, result[item.tag])
	else:
		result[item.tag] = item.text
	return result


class FCP(autodesk.fcp.FCP):
	'''
	Extensively modified version of AutoDesk Maya's script for parsing
	FinalCut XML files. For copyright reasons, this only contains the modified
	methods - so the class will *not* work unless you have the original AutoDesk
	scripts as well. If  you do, just copy them from the Maya application dir to
	the autodesk folder in this package's dir.
	'''
	def __init__(self, fileName):
		self.orphan_clips = []
		self.unknown_children = []
		self.sequences_all = []
		# Add project name, in case the xml represents an entire project
		self.project_name = ''
		super(FCP, self).__init__(fileName)

	# def formatErrorElement(self, cur_elem):
	# def _getRate(self, rate_elem):
	# def _getTimecode(self, timecode_elem):
	# def _getSampleCharacteristics(self, sample_elem):
	# def _getFormat(self, format_elem):
	# def _isValidFileElement(self, file_elem):

##	def __getstate__(self):
##		return self.__dict__
##
##	def __setstate__(self, memo):
##		self.__dict__.update(memo)

	def readFromFile(self):
		"""
		Reads XML file and populates an ElementTree hierarchy
		"""
		super(FCP, self).readFromFile()
		try:
			super(FCP, self).readFromFile()
		except SyntaxError as err:
			# Premiere is such a piece of shit
			raise SyntaxError(
		        'The XML file is incomplete. Save a copy of the Premiere '
		        'project, then try a a new export\n(%s)'%str(err))
		except Exception as err:
			raise err


	def getMasterClips(self):
		"""
		Read the <bin> tag and all master clip and file information. Will
		populate the self.master_clips dictionary.
		"""
		# jj -------------------------------------------------------------------
		bin_or_projectroot = self.root.find("bin")
		if bin_or_projectroot is None:
			# jj: Maybe some stupid monkey left the master clips lying around
			# in the project root, rather than putting them in a bin.
			bin_or_projectroot = self.root.find("project")

		if bin_or_projectroot is None:
			return

		children_elem = bin_or_projectroot.find("children")
		# /jj ------------------------------------------------------------------

		if children_elem is None:
			return

		for clip in children_elem:
			if clip.tag == "clip":
				# process the master clip
				id = clip.get("id", None)
				if id is not None:
					self.master_clips[id] = { "clipitems":[] }
					for item in clip:
						if item.tag in ("name", "duration", "start", "end"):
							self.master_clips[id][item.tag] = item.text
						elif item.tag == "rate":
							self.master_clips[id]["framerate"] = self._getRate(item)
						elif item.tag == "media":
							for media_type in item:
								if media_type.tag in ("audio", "video"):
									for track in media_type:
										# note: audio tags can have in/out in addition to track as children
										if track.tag == "track":
											track_info = self.getTrack(track)
											if "clip_list" in track_info:
												self.master_clips[id]["clipitems"].extend( track_info["clip_list"] )
									# end for track
							# end for media_type
					# end for item

					# For each clipitem, pull all the files into the
					# global file_ids dictionary
					for clipitem in self.master_clips[id]["clipitems"]:
						clip_info = self.getClip(clipitem)
						if "file" in clip_info:
							file_elem = clip_info["file"]
							fid = file_elem.get("id", None)
							if fid is not None and fid not in self.file_ids:
								self.file_ids[fid] = file_elem##	def getTracks_yes_seriously(self):
##		# Premiere only?
##		for root_item in self.root:
##				if root_item.tag == 'project':
##					for project_item in root_item:
##						if project_item.tag == 'children':
##							for child_item in project_item:
##								if child_item.tag == 'sequence':
##									seq_name = child_item.text
##									sequences[seq_name] = child_item


##	def getTracks_yes_seriously(self):
##		# Premiere only?
##		for root_item in self.root:
##				if root_item.tag == 'project':
##					for project_item in root_item:
##						if project_item.tag == 'children':
##							for child_item in project_item:
##								if child_item.tag == 'sequence':
##									seq_name = child_item.text
##									sequences[seq_name] = child_item

	def getSequences_all(self):
		sequences = []

		# if only single sequence in xml, the root element is sequence
		for root_item in self.root:
			if root_item.tag == "sequence":
				sequences = [root_item]
		if not sequences:
			# look for multiple sequences
			for root_item in self.root:
				if root_item.tag == 'project':
					for project_item in root_item:
						if project_item.tag == 'children':
							for child_item in project_item:
								if child_item.tag == 'sequence':
									seq_name = child_item.text
									sequences[seq_name] = child_item
			return sequences

	def getSequence(self, seq_index=0, seq_name=''):
		"""
		Read the sequence information from a Final Cut Pro XML hierarchy.
		Assumes that XML has already been parsed with readFromFile method.

		If there are multiple sequences in the original edit file, uses the
		one specified by seq_index (default 0)

		Returns dictionary containing the following:

		name			= name of the sequence
		duration 		= duration in frames
		framerate 		= in frames per second
		timecode		= timecode string
		video_tracks 	= list of video track SubElements. Use getTrack to
						  read the contents
		audio_tracks	= list of audio track SubElements. use getTrack to
						  read the contents
		"""

		if self.root is None:
			self.logger.error("No root for FCP XML hierarchy found. Could not getSequence")
			return {}

		if self.sequence is None:
			# if only single sequence in xml, the root element is the sequence
			# jj:
			for root_item in self.root:
				if( root_item.tag == "sequence"):
					self.sequence = root_item
					break
			# /jj

		# ----------------------------------------------------------------------
		# jj modifications:

		# Silly Autodesk never considered that someone may export an xml containing
		# the whole project (possibly with multiple sequences), rather than just a
		# single sequence - OR that Premiere always does that.

		if self.sequence is None:
			# sequences = self.getSequences_all()
			for root_item in self.root:
				if root_item.tag == 'project':
					for project_item in root_item:
						if project_item.tag == 'name':
							self.project_name = root_item.text
						elif project_item.tag == 'children':
							for child_item in project_item:
								if child_item.tag == 'clip':
									self.orphan_clips.append(child_item)
								elif child_item.tag == 'sequence':
									self.sequences_all.append(child_item)
								else:
									self.unknown_children.append(child_item)

		if not self.sequence and not self.sequences_all:
			message = "No sequence found in file \n(%s)" % self.fileName
			self.logger.error(message)
			raise XmlError(message)

		if not self.sequence:
			if len(self.sequences_all)>1:
				message = "Found %i sequences in file \n(%s)" \
					% (len(self.sequences_all), self.fileName)
				self.logger.error(message)
				print(message)

				# If more than one sequence, use which ever was specified. Default is first
				self.sequence = self.sequences_all[seq_index]# HACK
				#raise XmlError(message)
			else:
				# Single sequence in project. Go ahead and party
				self.sequence = self.sequences_all[0]

		# /jj
		# ----------------------------------------------------------------------

		self.cur_elem = self.sequence
		seq_info = {}

		for item in self.sequence:
			if item.tag == "name" or item.tag == "duration":
				seq_info[item.tag] = item.text
			elif item.tag == "rate":
				seq_info["framerate"] = self._getRate(item)
			elif item.tag == "timecode":
				timecode_info = self._getTimecode(item)

				if "string" in timecode_info:
					seq_info["timecode"] = timecode_info["string"]

			elif item.tag == "media":
				for media in item:
					track_list = []
					if media.tag == "video" or media.tag == "audio":
						for child in media:
							if child.tag == "track":
								track_list.append(child)
								self.parent_pointers[child] = self.sequence
							elif child.tag == "format":
								seq_info.update( self._getFormat(child) )
						if media.tag == "video":
							seq_info["video_tracks"] = track_list
						else:
							seq_info["audio_tracks"] = track_list
					elif media.tag == "format":
						seq_info.update( self._getFormat(media) )
		return seq_info

	def getTrack(self, track_elem):
		"""
		Given a track element (which is returned by getSequence), read the
		relevant information.

		Returns dictionary containing the following:

		locked 		= True/False
		enabled 	= True/False
		width		= width in pixels (if specified)
		height		= height in pixels (if specified)

		clip_list 	= list of clipitem SubElements that are a part of this track.
					  To read data from the clips, use getClip
		"""

		if not ET.iselement(track_elem) or track_elem.tag != "track":
			self.logger.error("FCP.getTrack must be given a <track> item")
			return {}
		#print 'TRACK', track_elem[0][1].text

		self.cur_elem = track_elem
		track_info = { "clip_list" : [] }

		for item in track_elem:
			if item.tag == "clipitem" or item.tag == "transitionitem":
				track_info["clip_list"].append(item)
				self.parent_pointers[item] = track_elem
##				if item.find('link'):
##					track_info['trackindex'] = item.find('link').find('trackindex').text
##					track_info['linkclipref'] = item.find('link').find('linkclipref').text
##				else:
##					track_info['trackindex'] = None
##					track_info['linkclipref'] = None
##
##				print track_info['trackindex']
##				for tag in item:
##					if tag == 'trackindex':
##						 = tag.text
##					if tag == 'name':
##						track_info['name'] = tag.text
			elif item.tag == "locked":
				# TODO: determine if FCP XML is case-sensitive about its boolean values
				track_info["locked"] = (item.text.upper() == "TRUE")
# jj
			elif item.tag == "trackindex":
				track_info["trackindex"] = item.text
# /jj
			elif item.tag == "enabled":
				track_info["enabled"] = (item.text.upper() == "TRUE")
			elif item.tag == "format":
				track_info.update( self._getFormat(item) )
		return track_info

	def getClip(self, clip_elem):
		"""
		Given a clip element or transition item (which is returned by getTrack),
		return a dictionary with the following information:
		id			= id of the clip. Will be used for linking, referencing clips in the
					  browser etc.
		name 		= name of the clip item
		duration	= in frames
		enabled 	= True/False
		start/end 	= define placement of clip in the sequence
		in/out		= define start/end frames of the clip in source media
		file		= eTree SubElement for the <file> tag. Use getFile method to read contents
		transition  = indicates if the clip is a transition, will be True is the clip is a transition item= True
		alignment	= define the placement of a transition, not present for clips
					  according to FCP/XML doc, valid values are center, start, end, start-black and end-black
		"""

		if not ET.iselement(clip_elem) or ( clip_elem.tag != "clipitem" and clip_elem.tag != "transitionitem"):
			self.logger.warning("FCP.getClip must be called on a <clipitem> or a <transitionitem> element")
			return

		self.cur_elem = clip_elem
		link_index = None

		id = clip_elem.get("id", None)
		if id is not None:
			self.clip_ids[id] = clip_elem

		clip_info = { "id" : id, 'unsupported': {}} # jj: 'unsupported': {}

		if clip_elem.tag == "transitionitem":
			clip_info["transition"] = True
		else:
			clip_info["transition"] = False

		FUCK = {} # jj

		for item in clip_elem:
			if item.tag in ("name", "duration", "start", "end", "in", "out", "alignment" ):
				clip_info[item.tag] = item.text
				# jj
				if item.tag=='name':
					FUCK['NAME'] = item.text
				# /jj
			elif item.tag == "timecode":
				# TODO: remember to fill this in!
				pass
			elif item.tag == "masterclipid":
				# Load the master clip info. Choose which parts to
				# pull from the master clip. We'll start with the
				# framerate.
				# TODO: determine which framerate should take precedence.
				# The one on the masterclip or the one on the clipitem

				FUCK["masterclipid"] = clip_info["masterclipid"] = item.text

				if item.text not in self.master_clips:
					#self.logger.warning("masterclipid %s not found FOR FUCKS SAKE" % item.text)
					pass # todo: enable warning!
				elif "framerate" in self.master_clips[item.text]:
					clip_info["framerate"] = self.master_clips[item.text]["framerate"]
			elif item.tag == "file":
				clip_info["file"] = item
				self.parent_pointers[item] = clip_elem
			elif item.tag == "enabled":
				clip_info["enabled"] = (item.text.upper() == "TRUE")
			elif item.tag == "rate" and "framerate" not in clip_info:
				clip_info["framerate"] = self._getRate(item)
			elif item.tag == "link":
				# all links from this clip should be added to the same group?
				if link_index is None:
					link_index = len(self.links)
					self.links.append([])

				#print clip_info['name'], clip_info[tag]

				for child in item:
					if child.tag == "linkclipref":
						self.links[link_index].append(child.text)
					# jj ---------------------------------------------
					for tag in ('linkclipref', 'mediatype', 'trackindex', 'clipindex'):
						if child.tag == tag:
							FUCK[tag] = child.text
					# /jj --------------------------------------------

		#print FUCK

		# jj: Add rest of shot xml data not originally supported by AutoDesk fcp
		clip_info = self.getClip_moreInfo(clip_elem, clip_info)

##		FUCK_YEAH = extract_all(clip_elem, {})
##		clip_info['FUCK_YEAH'] = FUCK_YEAH
		return clip_info # jj

	# jj -----------------------------------------------------------------------
	def getClip_moreInfo(self, clip_elem, clip_info):
		#raise DeprecationWarning, 'nono'

		def extract(name, item):
			if item is None:
				return None
			data = {}
			for subItem in item:
				#try:
				#	data[subItem.tag] = extract(subItem.tag
				data[subItem.tag] = subItem.text
			if name:
				clip_info[name] = data
			return data

		for item in clip_elem:
			if item.tag in clip_info:
				continue
			if item.tag == 'itemhistory':
				#data = extract(name, item)
				clip_info['unsupported']['itemhistory'] = {}
				for subItem in item:
					if subItem.tag=='uuid':
						clip_info['uuid'] = subItem.text
					else:
						clip_info['unsupported']['itemhistory'][item.tag] = item.history
			elif item.tag == 'logginginfo':
				extract('logginginfo', item)
			elif item.tag == 'comments':
				extract('comments', item)
			elif item.tag == 'rate':
				extract('rate', item)
			elif item.tag == 'labels':
				extract('labels', item)
			elif item.tag == 'sourcetrack':
				extract('sourcetrack', item)
			elif item.tag == 'link': # premiere only?
				extract('link', item)
			elif item.tag == 'masterclipid': # premiere only?
				extract('masterclipid', item)
			else:
				clip_info['unsupported'][item.tag] = item.text

##		if 'uuid' not in clip_info:
##			# Premiere XMLs dont contain a uuid, which is pretty annoying since it
##			# makes it harder to have a unique identifier for each cut. Construct one
##			# from various shot data that *hopefully* will be unique.
##			# Maybe we dont need this
##			clip_info['uuid'] = '%s-%s
		for k in ('logginginfo', 'comments', 'rate', 'labels', 'link',
		          'sourcetrack', 'masterclipid'):
			if k not in clip_info:
				clip_info[k] = -666
# wtf
##		try:
##			clip_info['_file2'] = self.getFile(clip_elem.find('file'))
##		except:
##			clip_info['_file2'] = -666

		# UGLY HACK WARNING: importer already saves the 'file' entry as xml
		# elements. The original xml data is used by getFile(). Just save the data
		# here to an extra dict item, so we can look at it in the IDE
		if 1:
			#extract('_file', clip_elem.find('file'))
			clip_info.setdefault('_file', {}) # Todo: _file is probably only set here, but check

			try:
				media = clip_elem.find('file').find('media')
			except:
				# clip appearently has no file data - may be nested sequence
				clip_info['_file'] = None
				clip_info['file'] = None  # 2013 premiere
				return clip_info
			allBANG = extract_all(media, {})
			allBANG = allBANG or {}
			#allBANG['YEAH'] = 1
			clip_info['_file'] = allBANG

##			#for item in media.getchildren():
##
##			if media:
##				clpinf_media = clip_info['_file']['media'] = extract(None, media)
##				clpinf_media['video'] = video = media.find('video')
##				clpinf_media['audio'] = audio = extract(None, media.find('audio'))
##
##				if video:
##					clpinf_media['video'] = video
##					clpinf_media['video']['samplecharacteristics'] = \
##					    extract(None, video.find('samplecharacteristics'))
##				else:
##					clpinf_media['video'] = {}
##				audio = media.find('audio')
##				if audio:
##					clpinf_media['audio']['samplecharacteristics'] = extract(None,
##		                                clip_elem.find('file').find('media').find('audio').find('samplecharacteristics'))
##			else:
##				clip_info['_file']['media'] = {}
##
##			clip_info['_file']['rate'] = extract(None, clip_elem.find('file').find('rate'))
		#except:
		#	clip_info['_file'] = 'FAIL'

		return clip_info

	def getFile(self, file_elem):
		"""
		Given a file element (returned by getClip), return a dictionary with the following
		information:

		id			= id of the clip. Can be used to reference a file that's already been
					  defined somewhere else
		name		= name of file
		pathurl 	= path to file (i.e. file://)

		"""
		if not ET.iselement(file_elem) or file_elem.tag != "file":
			self.logger.error("FCP.getFile must be called with a <file> element")
			return {}


		id = file_elem.get("id", None)
		if id is not None:
			# check if we're referencing a pre-defined file.
			# If not, add this to the list
			if id in self.file_ids and self._isValidFileElement(self.file_ids[id]):
				file_elem = self.file_ids[id]
			else:
				self.file_ids[id] = file_elem

		self.cur_elem = file_elem
		file_info = { "id" : id }
		keys = [item for item in file_elem] # jj
		1
		for item in file_elem:
			if item.tag == "pathurl":
				path = item.text
				# FCP will sometimes tack on 'localhost', but the rest of the path
				# string is a valid full path. So try to strip that out first.
				path = path.replace("file://localhost", "", 1)

				# FCP spec says it can generate both file:/// and file://, but in practice,
				# I have only been able to get file://. In fact, searching for file:///
				# strips away the leading "/" on Mac and Linux.
				path = path.replace("file://", "", 1)

				# Maya does not automaticaly replace %20 with spaces when dealing with file name
				# immediately replace these replacement characters
				path = path.replace("%20", " ")

				# jj -----------------------------------------------------------
				# If this is from Premiere on Windows with colon in path
				# todo: unc paths
				if '%3a' in path:
					path = path.replace('%3a', ':')
					if path.startswith('/'):
						path = path[1:]
				# /jj -----------------------------------------------------------


				file_info[item.tag] = path
			elif item.tag == "name" or item.tag == "duration":
				file_info[item.tag] = item.text
			elif item.tag == "rate":
				file_info["framerate"] = self._getRate(item)
			elif item.tag == "media":
				for type in item:
					if type.tag == "video" or type.tag == "audio":
						for child in type:
							if child.tag == "samplecharacteristics":
								file_info.update( self._getSampleCharacteristics(child) )
							elif child.tag == "format":
								# TODO: determine if this is possible, a <video><format> tag inside <file>
								file_info.update( self._getFormat(child) )

		if "pathurl" not in file_info and "name" not in file_info:
			#fileFuck = {}
			#for shit in self.file
			self.logger.warning("Neither pathurl nor file name were specified for %s", self.formatErrorElement(self.cur_elem) )

		return file_info