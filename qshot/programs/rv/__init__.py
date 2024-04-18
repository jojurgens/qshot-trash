# Used instead of just using int, fliat, str in a few places, to make debugging easier
# Maybe should use traits for this whole thing
import qshot
from qshot.qsix import unicode

RV_LEGACY_PLAYBACK = [
	'elias', 'elias_animatic', 'hakkebakke_pilot', 'hakkebakke_purgatory', 'kardemomme_pitch',
	'knerten4', 'knerten5', 'knutsen', 'knutsen2', 'knutsen2_pitch', 'kutoppen', 'kutoppen2',
	'morkel', 'pelle2', 'pondus', 'sabel_old', 'sabeltann', 'solan1_textless2', 'solan3']
RV_LEGACY_PLAYBACK = []

def playlist_version(projectname, OPTIONS):
	if projectname in RV_LEGACY_PLAYBACK:
		return 'legacy'
	else:
		return 'funky'

class MuFynkyClass(object):

	def __init__(self, value, hello, **kwargs):
		assert value is not None
		self._hello = hello
		self._value = value
		self._args = kwargs

	def __repr__(self):
		return "<%s '%s' (%s)>" % (self.__class__.__name__,
								   self._value, self._hello)

class _MyString(unicode, MuFynkyClass):
	def __new__(cls, value, hello, **kwargs):
		value = value.replace('\\', '/')
		return unicode.__new__(cls, value)

	def __init__(self, value, hello, **kwargs):
		value = value.replace('\\', '/')
		super(_MyString, self).__init__(value, hello, **kwargs)

	def __repr__(self):
		return "<%s '%s' (%s)>" % (self.__class__.__name__,
								   self._value, self._hello)

	def __nonzero__(self):
		return self._value !=''

class _SourcePath(_MyString):
	def __new__(cls, value, hello, **kwargs):
		value = value.replace('\\', '/')
		if (qshot._MAC or qshot._FAKE_MAC):
			if 'N:/' in value:
				value = value.replace('N:/', '/Volumes/film/')
		return unicode.__new__(cls, value)

class _AudioPath(_SourcePath):
	pass

class _MyFloat(float, MuFynkyClass):
	def __new__(cls, value, hello, **kwargs):
		if value is None:
			qshot.RAISE_HELL('int value is None')
			value = 0
		return float.__new__(cls, value)

	def __repr__(self):
		return '<%s %s (%s)>' % (self.__class__.__name__,
								 float.__repr__(self), self._hello)
	def __str__(self):
		return super(_MyInt, self).__repr__()

class _MyInt(int, MuFynkyClass):
	def __new__(cls, value, hello, **kwargs):
		if value is None:
			qshot.RAISE_HELL('int value is None')
			value = 0
		return int.__new__(cls, value)

	def __repr__(self):
		return '<%s %s (%s)>' % (self.__class__.__name__,
								 int.__repr__(self), self._hello)
	def __str__(self):
		return super(_MyInt, self).__repr__()

class _AudioOffset(_MyFloat):
	pass

class _FrameNumber(_MyInt):
	pass