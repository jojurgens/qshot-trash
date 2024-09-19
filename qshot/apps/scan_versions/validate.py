import os
import re

def extract_framenumbers(files: list) -> list[int]:
	"""
	Given a list of file paths, extract frame numbers (assumed to be at the end of filenames before the extension).
	Returns a sorted list of unique frame numbers.
	"""
	framenums = []
	for f in files:
		fname = os.path.basename(f)
		match = re.search(r'\d+', fname)
		if match:
			framenums.append(int(match.group()))
	return sorted(set(framenums))

def group_ranges(frames: list[int]) -> list[list[int]]:
	"""
	Groups a list of integers into ranges.
	For example, [1, 2, 3, 5, 6] becomes [[1, 2, 3], [5, 6]].
	"""
	if not frames:
		return []
	
	ranges = [[frames[0]]]
	for f in frames[1:]:
		if f == ranges[-1][-1] + 1:
			ranges[-1].append(f)
		else:
			ranges.append([f])
	return ranges

def range_str(ranges: list[list[int]]) -> str:
	"""
	Formats a list of ranges into a string.
	For example, [[1, 2, 3], [5, 6]] becomes '1-3, 5-6'.
	"""
	return ', '.join(f'{r[0]}-{r[-1]}' if len(r) > 1 else f'{r[0]}' for r in ranges)

def detect_missing_frames(files: list) -> tuple[bool, str]:
	"""
	Detect missing frames in a list of image sequences.
	Returns True and a message if missing frames are found.
	"""
	framenums = extract_framenumbers(files)
	if not framenums:
		return False, ''
	
	start, end = framenums[0], framenums[-1]
	existing_frames = list(range(start, end + 1))
	missing_frames = [f for f in existing_frames if f not in framenums]

	if missing_frames:
		missing_ranges = group_ranges(missing_frames)
		return True, f'#0:Missing frames {range_str(missing_ranges)}'
	return False, ''

def detect_version_mismatch(files: list) -> tuple[bool, str]:
	"""
	Detect version mismatch in image sequence filenames.
	Returns True and a message if a mismatch is found.
	"""
	versions = set()
	for f in files:
		match = re.search(r'v(\d{3})', f)
		if match:
			versions.add(match.group(1))
	if len(versions) > 1:
		return True, '#1:Version number mismatch'
	return False, ''

def detect_fullres_proxy_length_mismatch(fullres_files: list, proxy_files: list) -> tuple[bool, str]:
	"""
	Check if the number of fullres and proxy files are different.
	Returns True and a message if a mismatch is found.
	"""
	if len(fullres_files) != len(proxy_files):
		return True, f'#1:Fullres/proxy different lengths ({len(fullres_files)}/{len(proxy_files)})'
	return False, ''

def detect_filetype_mismatch(files: list) -> tuple[bool, str]:
	"""
	Check for mismatched file types in the image sequence.
	Returns True and a message if a mismatch is found.
	"""
	filetypes = set(os.path.splitext(f)[-1] for f in files)
	if len(filetypes) > 1:
		return True, f'#2:Filetype mismatch {", ".join(filetypes)}'
	return False, ''

def detect_errors(files: list, fullres_files: list = [], proxy_files: list = []) -> list[str]:
	"""
	Main function to detect all errors by calling the individual detection functions.
	Returns a list of error messages.
	"""
	errors = []

	# Detect missing frames
	missing_frames_error = detect_missing_frames(files)
	if missing_frames_error[0]:
		errors.append(missing_frames_error[1])

	# Detect version mismatch
	version_mismatch_error = detect_version_mismatch(files)
	if version_mismatch_error[0]:
		errors.append(version_mismatch_error[1])

	# Detect fullres/proxy length mismatch if both are provided
	if fullres_files and proxy_files:
		length_mismatch_error = detect_fullres_proxy_length_mismatch(fullres_files, proxy_files)
		if length_mismatch_error[0]:
			errors.append(length_mismatch_error[1])

	# Detect filetype mismatch
	filetype_mismatch_error = detect_filetype_mismatch(files)
	if filetype_mismatch_error[0]:
		errors.append(filetype_mismatch_error[1])

	# Return sorted list of unique errors
	return sorted(set(errors))
