from __future__ import print_function, absolute_import, division
import os, sys
import tempfile
try:
	import win32file
except ImportError:
	# NOt really important, so let's keep mum about it
	pass

def samefile(filename1, filename2):
	def get_read_handle(filename):
		if os.path.isdir(filename):
			dwFlagsAndAttributes = win32file.FILE_FLAG_BACKUP_SEMANTICS
		else:
			dwFlagsAndAttributes = 0
		return win32file.CreateFile(filename, win32file.GENERIC_READ,
		                            win32file.FILE_SHARE_READ, None,
		                            win32file.OPEN_EXISTING, dwFlagsAndAttributes, None)

	def get_unique_id(hFile):
		(attributes, created_at, accessed_at, written_at,
		 volume, file_hi, file_lo, n_links, index_hi, index_lo) \
			= win32file.GetFileInformationByHandle (hFile)
		return volume, index_hi, index_lo

	def files_are_equal(filename1, filename2):
		hFile1 = get_read_handle(filename1)
		hFile2 = get_read_handle(filename2)
		are_equal = (get_unique_id(hFile1) == get_unique_id (hFile2))
		hFile2.Close ()
		hFile1.Close ()
		return are_equal
	return files_are_equal(filename1, filename2)

def hardlink(this, other):
	"""Create `other` as a hard link to this file."""
	if os.path.exists(other):
		raise OSError('Target file already exists')
	import win32file
	win32file.CreateHardLink(other, this)
	return other

##def symlink(source, target):
##	# pywintypes.error: (1314, 'CreateSymbolicLink', 'A required privilege is not held by the client.')
##	x = win32file.CreateSymbolicLink(source, target, 1)
##
##symlink(r"E:\_sync\N\x", "E:\_sync\N\y")

##def test_samefile():
##	# Tim Golden:
##	# This bit of the example will only work on Win2k+; it
##	#  was the only way I could reasonably produce two different
##	#  files which were the same file, without knowing anything
##	#  about your drives, network etc.
##	#
##	filename1 = sys.executable
##	filename2 = tempfile.mktemp(".exe")
##	win32file.CreateHardLink(filename2, filename1, None)
##	print(filename1 +' '+ filename2 +'\n' + samefile(filename1, filename2))
##
##	filename1 = r"N:\knutsen2\OutPuT\comp\q008.0\shots\q008.0_s003.0\v001\q008.0_s003.0_comp_v001.03001.jpg"
##	filename2 = r"E:\_sync\N\knutsen2\OutPuT\comp\q008.0\shots\q008.0_s003.0\v001\q008.0_s003.0_comp_v001.03001.jpg"
##	print(filename1+' '+filename2 + '\n' + samefile(filename1, filename2))
##
##	#filename2 = r"\\joju\N\knutsen2\OutPuT\comp\q008.0\shots\q008.0_s003.0\v001\q008.0_s003.0_comp_v001.03001.jpg"
##	filename2 = r"\\qfile02\knutsen2\OutPuT\comp\q008.0\shots\q008.0_s003.0\v001\q008.0_s003.0_comp_v001.03001.jpg"
##	print(filename1+' '+filename2 + '\n' + samefile(filename1, filename2))
##
##def test_hardlink():
##	source = tempfile.NamedTemporaryFile(prefix='qpath-test-', mode='w', delete=False)
##	source.write('hellasasdasdos')
##	source.close()
##	hardlink(source.name, source.name+'-LINK')
##
##	try:
##		hardlink(source.name, source.name+'-LINK')
##		raise Exception('This should have raised OSError')
##	except OSError:
##		pass
##
##if __name__=='__main__':
##	test_samefile()
##	test_hardlink()