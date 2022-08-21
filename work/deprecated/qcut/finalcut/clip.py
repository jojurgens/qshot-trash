from qshot.lib.dicts import sdict
from . import autodesk.importExport as iex

##TRANSLATE_KEYS = (
##    ('cutOrder',          'cut_order'),
##    #('name',              'name'),
##    #('startTime',         'cut_in'), #
##    ('start',             'cut_in'),
##    #('endTime',           'cut_out'),
##    ('end',               'cut_out'), #
##    ('startTime_orig',    'cut_in_orig'),
##    ('endTime_orig',      'cut_out_orig'),
##    ('sequenceStartTime', 'edit_in'),
##    ('sequenceEndTime',   'edit_out'),
##    ('sequenceStartTime_orig', 'edit_in_orig'),
##    ('sequenceEndTime_orig',   'edit_out_orig'),
##    #('length',            'length'),
##    #('mute',              'mute'),
##    ('clipZeroOffset',    'zero_offset'),
##    #('clip',              'clip'),
##    ('clipOrig',          'clip_orig')
##)
##
##def translate(key):
##	for k1, k2 in TRANSLATE_KEYS:
##		#print key, k1, k2
##		if key==k1:
##			return k2
##		if key==k2:
##			return k1
##	return key
##print translate('cut_in')
##
####def translate_dict(data, overrides):
####	translated = {}
####	for maya_key, value in data.items():
####		qckut_key = translate(maya_key)
####		if qckut_key in overrides:
####			setattr(translated, maya_key, overrides[qckut_key])
####		else:
####			setattr(translated, maya_key, value)
####	return translated
##
##class Clip(object):
##	def __init__(self, start, end, clip_info, translator, overrides, isVideo, in_adjustment):
##		self._clip_info = clip_info
##		self._overrides = overrides
##		self._translator = translate
##		self._clip_info = clip_info
##
##		self.__dict__.update(clip_info)
##
##		self.__dict__.update({
##		    'clip': self._overrides.get('clip'),
##		    'sequenceStartTime': self._get_sequenceStartTime(),
##		    'sequenceEndTime': self._get_sequenceEndTime(),
##		    'name': self.get_name(isVideo),
##		    'start': int(self._overrides.get('cut_in', start)),
##		    'end': self._overrides.get('cut_out', int(self.end)-1)
##		})
##		self.get_fileInfo()
##
##	def get_name(self, isVideo):
##		clip_name = self._overrides.get("name", self._clip_info.get('name', ''))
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
##
##
##	def _get_sequenceStartTime(self):
##		if 'edit_in' in self._overrides:
##			return int(self._overrides['edit_in'])
##		else:
##			return int(self.start)
##
##	def _get_sequenceEndTime(self):
##		if 'edit_out' in self._overrides:
##			return self._overrides['edit_out']
##		else:
##			end = int(self.end)
##			return end - 1
##
##	def get_fileInfo(self, clip_info):
##		self.file_elem = self._clip_info.get("file", None)
##		if not self.file_elem:
##			self.file_info = None
##		else:
##			self.file_info = self.file_elem and self._translator.getFile(file_elem)
##		self.
##		return file_elem, file_info
##
##
####	def _get_end(self):
####		#if 'cut_out' in self._overrides:
####		return self._overrides.get('cut_out', int(self.end)-1)
####		#else:
####		#	end = int(self.end)
####		#	return end - 1
##
####		for maya_key, value in clip_info.items():
####			qckut_key = translate(maya_key)
####			if qckut_key in overrides:
####				setattr(self, maya_key, overrides[qckut_key])
####			else:
####				setattr(self, maya_key, value)
##		#print self.cut_in
##		1
##
####	def __getattr__(self, key):
####		translate_key = translate(key)
####		if translate_key in self.__dict__:
####			return self.__dict__[translate_key]
####		raise KeyError(key)
##
##	def iterkeys(self):
##		'''An iterator over sorted keys. This skips private attributes
##		(``_clip_info`` and ``_overrides``), so any dict-like functionality will
##		not return those. For example, ``clip.values(), clip.items(), clip.keys()``
##		will only return the public data.'''
##		return iter(sorted([k for k in self.__dict__.keys() \
##		                    if k not in ('_clip_info', '_overrides')]))