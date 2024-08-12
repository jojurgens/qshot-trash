from . import project, version, asset, shot

from .project import resolve_project, split_projectdir
##from .version_2023 import resolve_versiondata
from . import version as _resolve_version_old

if False:
	from . import version_2023 as _resolve_version_new # avpid circular import


_OLD_PATHS = [x for x in (
	'2019 2023_aukrust 2023_sovgodt 23 KT3familievogn Kardemommeby Prod. 2a annonser aquafigure_demo_app arctic_aqua arctic_aqua_screen'
	' aukrust aukrust_elementer aukrust_preshow aukruts_markedsmateriell_23 avia_360_kameraleie bad_bulls bakern bang before_the_sun_disappears_again'
	' bjorneparken bjornpark_markedsmateriell_23 blinckblunk blink_og_blunk_filmer bolla boss_vr brand_licencing_europe bringebaerbrus bruse bukkene'
	' claus detective_downs display_banners dmt dykkervideo elias estragon_sporreskjema etterarbeid eventyrkarakterer fatso filmskolen_finding_frida'
	' frode gallerivalen gamleprosjekter guggen gursjan hakkebakke hanen_stale_label hardangervisitorcentre heltsuper houdiniforedrag indigenous_film_conference'
	' innsalgsfilm johannes jordarundt kajsakavat karakterer kardemommeby knerten4 knerten5 knerten_01 knerten_02 knerten_03 knutsen knutsen2 kurt '
	' kutoppen kutoppen2 kutoppen3 kutoppen_brunost_lisens kutoppen_spill_del_2 lakse_ar lindgren_lystiggjok lotta_film lotta_old madicken mara marintsenter'
	' markedsmateriell23 markedsmateriell_24 mind_the_gap minner minner dupe mocap musikkfabrikken_vr natursenteret_promo natursenteret_trailer newposes'
	' nordlys_pilot nordpeis_konfigurator noroff nrk_prinsessen_forteller nrk_vietnam nye7karakterer odd ondkrake one_call_billigere_mobiler'
	' oslo_poesifestival paneurama paradox_360_opptak parcade pca_tv_270 pelle1 pelle2 pilotoppdrag_kart_1_7 pingvin_ar pitch_reklame prod2 prod3'
	' pusling qore-emil rassegaldu rebellion reklamepuls1 rekorden reven rulletrappen sabel_old sabeltann sabeltann_vr skumledager_snap smaillo'
	' snobarna snowchildren socialmosk solan solan2 solan3 solan_tran_nye_sluttplakater spermageddon spermageddon_admin svein_og_rotta timer tmp'
	' unreal_fellowship_animation uttak vibrobunny virtualproduction vitaminbjorner vrprosjekt vrspill vuojahit_ealu_utvikling'
).split(' ') if x]


def resolve_versiondata(path, sqlalchemy=False, template_version=None, error_callback=None, error_handling='lax'):
	# type: (str, bool, str, callable, str) -> _resolve_version_new.ResolvedVersionData
	from . import version_2023 as _resolve_version_new # avpid circular import

	path = str(path).replace('\\', '/')
	if not template_version:
		if any(['/%s/' % x in path for x in _OLD_PATHS]):
			#[x for x in _OLD_PATHS if ('/%s/' % x) in path]
			template_version = 2020
		else:
			template_version = 2023
	if template_version==2023:
		try:
			return _resolve_version_new.resolve_versiondata(
				path, error_callback, error_handling, quiet=True
			)
		except:
			# Oh noes! The most common reason for this is that we were given a
			# folder path rather than a file path, so try again, with feeling
			# FixMe: This is kind'a redundant now, since resolve_versiondata() retries as long as error_handling is 'lax'
			data = _resolve_version_new.resolve_versiondata(
				path + '/placeholder-filename.xxx', error_callback, error_handling
			)
			data.filename = ''
			data.path_base = data.path_base.replace('/placeholder-filename.xxx', '')
	else:
		return _resolve_version_old.get_versiondata(path, sqlalchemy)

get_versiondata = resolve_versiondata

def resolve_version(path, sqlalchemy=False, data=None, **swallow):
	if not data:
		data = get_versiondata(path)
	return _resolve_version_old.resolve_version(path, sqlalchemy, data)