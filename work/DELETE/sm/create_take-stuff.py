
""" 
Some stuff that's been removed from the main create_take script, as we
don't need audio on Kardemommeby. This was removed from main script after
commit d35a7c356588ee8057521d133a845ad0afb04a48
"""

def create_take():


	if shot.projectname != qshot.KARDEMOMMEBY:
		audio_shot = shot.audio_file
		if audio_shot:
			audio_shot = shot.audio_file.path
		if not audio_shot:
			# paths['audio_shot'] is just them template path; we need to use `cuts` as
			# long as it includes the heasd/tail numbers. Do we actually need that, or
			# should we just use basic filename?
			audio_shot = cut['audio_shot']

		if include_audio is not False \
		   and (audio_shot or shot.has_dialogue) and layer.startswith('anim'):
			include_audio = True

	# ....

	if copy_xsheet:
		# Copy an existing take.xml file into the scene folder. This is usually for cases
		# where a dialogue breakwdown has already been done in a separate Dragon scene
		source = paths['xsheet']
		dest = paths['xml']
		source.copy(dest, overwrite=dconfig.OVERWRITE)
		if paths['audio_shot'].exists():
			# save a backup of the audio to the scene dir. This is mainly useful when
			# doing local shooting and the network goes down
			try:
				paths['audio_shot'].copy_to(paths['scene_dir'])
			except:
				pass
		assert(source.isfile())
		
		
		

def create_audio(projectname, seqname):
	import qshot.programs.dragon.sm_export_audio as sm_export_audio
	sm_export_audio.main(projectname, seqname)



#def _create_shoot_task(shot,

#def _verify_audio_xsheet(

def _verify_xsheet(path, error_callback):
	if not Path(path).exists():
		if error_callback:
			error_callback(("Could not find any X-Sheet take in the expected location:\n%s"
			    "\n\nYou can still create the take by turning off the 'Copy X-Sheet' checkbox,\n"
			    "but you will then have to create any required X-Sheet data in the\n"
			    "actual animation take."
			    "\n\nX-Sheet takes can be created from the 'Cuts' tab in Qshot's Sequence page")% path)
			return False
		else:
			raise OSError('X-Sheet not found')
	return True

def _verify_audio(path, error_callback):
	if not path:
		if error_callback:
			error_callback("No audio file specified")
		else:
			raise ArithmeticError("No audio file specified")

	if not Path(path).exists():
		if error_callback:
			error_callback(("Could not find any audio file in the expected location:\n%s")% path)
##			    "\n\nYou can still create the take by turning off the 'Include Audio' checkbox,\n"
##			    "but you will then have to import any required audio in the\n"
##			    "actual animation take"
##			    "\n\nShot audio files can be created from the 'Cuts' tab in Qshot's Sequence page")% path)
			return False
		else:
			raise OSError('Audio file not found')
	return True