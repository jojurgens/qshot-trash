def cr2_to_dng(sourcedir, overwrite=False):
	files_raw = Path(sourcedir).files('*.cr2') # get cr2 files in source folder
	dest_dir = sourcedir.replace('takes_raw', 'takes_dng') # dng output folder
	files_dng = []
	for i, cr2 in enumerate(files_raw):
		tm = time.time()
		# Adobe writes the dng to source folder.
		# Move output_dng to dest_dng afterwards
		output_dng = cr2.lower().replace('.cr2', '.dng') # adobe writes to sourcefolder; move afterwards
		dirname = Path(output_dng.parent.parent, '.temp')
		dest_dng = dirname / output_dng.name.replace('.cr2', '.dng')

		if dest_dng.exists() and not overwrite:
			# already exists in dest folder (it has been previously converted and moved)
			files_dng.append(dest_dng)
		else:
			process = subprocess.Popen(
				(r'"C:\Program files (x86)\Adobe\Adobe DNG Converter.exe" -c "%s"' % cr2),
				stdout=subprocess.PIPE, stderr=subprocess.PIPE)
			print '    cr2>dng: %i of %i' % (i+1, len(files_raw)), cr2.stem,

			# wait for conversion to finish before moving
			process.communicate()

			# move to destination folder
			output_dng.rename(dest_dng, remove_existing=True)
			files_dng.append(dest_dng)
			print round(time.time()-tm, 3)
	return files_dng