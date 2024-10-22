
# Qshot doesn't normally use the Studio package, so each time one
# of these commands are run, we will init a temporary studio
# environment in order to import required modules from their
# default locations.

from studio.environment.temp_env import StudioEnv
from qshot import api2

def write_qshot_metadata(shots):
	# type: (list[dict]) -> list[str]
	with StudioEnv('houdini', shots[0]['project']['code'], qsd='dev'):
		import qsd.builders.metadata.write_qshot_metadata as write # type: ignore
		filepaths = []
		#shots = api2.find('Shot', id=[s['id'] for s in shots], map_entity=True)
		for s in shots:
			shot_outfiles = write.write_data(s['code'])
			filepaths.extend(shot_outfiles)
		return filepaths

def write_usd_metadata(projectcode, houdini_data, qsd_version=''):
	# Not in use yet
	with StudioEnv('houdini', projectcode, qsd='dev'):
		import qsd.builders.metadata.write_usd_metadata as wum # type: ignore
		filepaths = wum.write_data('cfx', houdini_data)
		return filepaths


# FUCK:
"""

shots = qshot_api.find_omne('Shot', project='fullgass', seqname='q004.5', code='q004.5_s006.0')
shots.assets
"""
from sqlalchemy import pool

# fucking ugly
def my_funky_function(my_thing, boo_boo_poo_, hey, ho, foo, fiff,
					  keyword_arg1=123, keyword_arg2='boing', keyword_arg3='balle'):
	"""Comment"""
	foo()

# black
def my_funky_function(
	my_thing,
	boo_boo_poo_,
	hey,
	ho,
	foo,
	fiff,
	keyword_arg1=123,
	keyword_arg2='boing',
	keyword_arg3='balle',
):
	"""Comment"""
	foo()

# joju style:
def my_funky_function(
        my_thing, boo_boo_poo_, hey, ho, foo, fiff,
        keyword_arg1 = 123,
        keyword_arg2 = 'boing',
        keyword_arg3 = 'balle'
    ):
	"""Comment"""
	foo()
