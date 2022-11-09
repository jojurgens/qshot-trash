from __future__ import print_function
import qshot
import qshot.thumbnail.paths as tpaths
from qshot import Path
from qshot.lib.helpers import str_safe
import qshot.sql.model as m
from qshot.qsix import map2


IDS = [97230, 97231, 97273, 97274, 97314, 97277, 97233, 97278, 97279, 97280, 97281, 97282, 97283, 97284, 97319, 97285, 97286, 97287, 97288, 97289, 97290, 97291, 97292, 97293, 97294, 97295, 97296, 97298, 97299, 97300, 97301, 97310, 97311, 97313, 97315, 97316, 97317, 97318, 97320, 97321, 97322, 98021, 97323, 97324, 97325, 97326, 97327, 97329, 97328, 97331, 97333, 97334, 97335, 97336, 97337, 97338, 97339, 97341, 97342, 97343, 97344, 97345, 97473, 97474, 97472, 97475, 97618, 97619, 98524, 98530, 98531, 98528, 98532, 98768, 98769, 98770, 98771, 98772, 99035, 99037, 99042, 99412, 99647, 99648, 99316, 99649, 99650, 99651, 99631, 99652, 99653, 99658, 99659, 99655, 99656, 99654, 99657, 99660, 99661, 99662, 99663, 99665, 99669, 99664, 99666, 99667, 99670, 99668, 99775, 99682, 99686, 99701, 99706, 99716, 99724, 99725, 99730, 99726, 99727, 99728, 99729, 99731, 99746, 99757, 99772, 99748, 99761, 99751, 99755, 99753, 99774, 99776, 99759, 99749, 99750, 99752, 99754, 99756, 99758, 99760, 99762, 99763, 99764, 99765, 99766, 99767, 99768, 99769, 99781, 99773, 99797, 99799, 99800, 99803, 99816, 99817, 99867, 99814, 99868, 99869, 99870, 99780, 99871, 99872, 99798, 99804, 99771, 99925, 99924, 99935, 99952, 99953, 99954, 99955, 99956, 99957, 99958, 99959, 99960, 99961, 99962, 99963, 99964, 113155, 99965, 99770, 99967, 99968, 99969, 99987, 99815, 99970, 99971, 99966, 99972, 99973, 99974, 99975, 99976, 99977, 99978, 99979, 99980, 99981, 99982, 99983, 99984, 99986, 100012, 100071, 113156, 100073, 100069, 100015, 100017, 100068, 113157, 100074, 100072, 100070, 100119, 100099, 100114, 100115, 100117, 100116, 100118, 100100, 100120, 100126, 100140, 100141, 100127, 100128, 100135, 100137, 100138, 100134, 100133, 100142, 100144, 100145, 100146, 100148, 100150, 100151, 100016, 100136, 100172, 100149, 100173, 100175, 100178, 100179, 100184, 100185, 100186, 100187, 100182, 100197, 100199, 100198, 100200, 100201, 100181, 100202, 100203, 100183, 100204, 100205, 100206, 100207, 100208, 100209, 100210, 100211, 100212, 100213, 100214, 100215, 100216, 100217, 100218, 100219, 100220, 100221, 100222, 100223, 100224, 100225, 100226, 100227, 100228, 100229, 100230, 100231, 100232, 100234, 100236, 100233, 100235, 100077, 100241, 100260, 100261, 100262, 100267, 100269, 100268, 100265, 100266, 100264, 100304, 100305, 100306, 100307, 100309, 100308, 100638, 100357, 100361, 100363, 100364, 100414, 100415, 100416, 100417, 100298, 100418, 100545, 100420, 100419, 100431, 100645, 100647, 100425, 100424, 100423, 100642, 100422, 100644, 100421, 100584, 100585, 100587, 100588, 100586, 100590, 100591, 100593, 100542, 100594, 100595, 100596, 100589, 100597, 100615, 100622, 100649, 100598, 100643, 100648, 100646, 100630, 100631, 100747, 100685, 100686, 100687, 100592, 100689, 100690, 100691, 100692, 100693, 100694, 100695, 100696, 100697, 100698, 100699, 100629, 100628, 100739, 100627, 100776, 100780, 100781, 100782, 100786, 100944, 100936, 100941, 100934, 100938, 100946, 100932, 100933, 100935, 100639, 100937, 100939, 100942, 100945, 100947, 100948, 100949, 100950, 100952, 101069, 100954, 100955, 100990, 100957, 100963, 100968, 100969, 100970, 100971, 100972, 100973, 100974, 100966, 100975, 100967, 100976, 100977, 100978, 100979, 100964, 100965, 100981, 101035, 101036, 101037, 101038, 101039, 101041, 101043, 101044, 101027, 101046, 101047, 101048, 101029, 101033, 101031, 101032, 101030, 101034, 101050, 101052, 101053, 101055, 101056, 101057, 101058, 101059, 101060, 101061, 101062, 101063, 101065, 101066, 101067, 101068, 101070, 101071, 101229, 101235, 101233, 101237, 101079, 101082, 101083, 101084, 101028, 101093, 101045, 101092, 101265, 101095, 101094, 101096, 101186, 101187, 101188, 101189, 101190, 101191, 101192, 101193, 101194, 101195, 101196, 101197, 101198, 101246, 101199, 101200, 101201, 101202, 101203, 101204, 101205, 101206, 101207, 101208, 101209, 101210, 101211, 101212, 101213, 101214, 101215, 101216, 101217, 101218, 101219, 101221, 101220, 101222, 101223, 101224, 101225, 101226, 101227, 101228, 101230, 101231, 101232, 101234, 101236, 101238, 101244, 101248, 101431, 101436, 101438, 101439, 101440, 101441, 101442, 101443, 101444, 101445, 101447, 101448, 101450, 101452, 101455, 101459, 101419, 101471, 100180, 101472, 101473, 101474, 101475, 101476, 101485, 101480, 101484, 101486, 101479, 101437, 101482, 101487, 101483, 101481, 101489, 101497, 101498, 101499, 101500, 101501, 101502, 101503, 101504, 101508, 101507, 101510, 101509, 101496, 100640, 101535, 107852, 101538, 100787, 101929, 101553, 101554, 100302, 101555, 101557, 101558, 101559, 101556, 101580, 101578, 107853, 101669, 101581, 101667, 101668, 101714, 101666, 101245, 101713, 101664, 101665, 101663, 101661, 101660, 101662, 101659, 101642, 101657, 101658, 101656, 101643, 101654, 101651, 101655, 101652, 101678, 101653, 101679, 101680, 101838, 101729, 101708, 101682, 101681, 101913, 101912, 101961, 101962, 101963, 101964, 101965, 101691, 101692, 101693, 101694, 101695, 101696, 101734, 101731, 101718, 101735, 101730, 101732, 101709, 101736, 101741, 101744, 101743, 101766, 101733, 101727, 101745, 101728, 101738, 101722, 101742, 101737, 101751, 101740, 101739, 101726, 101749, 101764, 101750, 101767, 101768, 101769, 101770, 101771, 101792, 101791, 101793, 101789, 101788, 101790, 101773, 101774, 101775, 101776, 101777, 101778, 101765, 101779, 101780, 101781, 101782, 101783, 101787, 101892, 101891, 101890, 101836, 101906, 101835, 101796, 101908, 101830, 101944, 101784, 101843, 101893, 101785, 101969, 101834, 101970, 101786, 101902, 101931, 101903, 101904, 101905, 101907, 101956, 101909, 101943, 101910, 101914, 101915, 101916, 101917, 101918, 101919, 101920, 101506, 101921, 101488, 101922, 101923, 101991, 101925, 101926, 101927, 101928, 101930, 102168, 101934, 101932, 101933, 101945, 101951, 101952, 101946, 101950, 101936, 101937, 101938, 101939, 101940, 101941, 101942, 101966, 101967, 101968, 101947, 101949, 101957, 101954, 101953, 101958, 101972, 101935, 101955, 102145, 102147, 101973, 102163, 102152, 101987, 101988, 101989, 101992, 102161, 101993, 101997, 102165, 101990, 102174, 102169, 102177, 102000, 102204, 101998, 101999, 102001, 102002, 102003, 102004, 102005, 102006, 102007, 102008, 102009, 102010, 102011, 102012, 102013, 102014, 102015, 102016, 102017, 102018, 101832, 102020, 102026, 102027, 102028, 102022, 102029, 102066, 102063, 102062, 102071, 102034, 102035, 102036, 102037, 102038, 102039, 102040, 102041, 102042, 102043, 102044, 102045, 102046, 102047, 102048, 102049, 102050, 102051, 102052, 102267, 102053, 102033, 102061, 102024, 102030, 102032, 102054, 102055, 102056, 102057, 102031, 102265, 102064, 102065, 102067, 102068, 102069, 102072, 102073, 102074, 102075, 102076, 101911, 102077, 102249, 102253, 102251, 102258, 102256, 102202, 102260, 102185, 102187, 102269, 102079, 102080, 102081, 102082, 102083, 102084, 102085, 102086, 102087, 102088, 102089, 102090, 102091, 102092, 102093, 102095, 102097, 102098, 102099, 102100, 102101, 102103, 102104, 102094, 102105, 102106, 102268, 102111, 102107, 102110, 102108, 102109, 102128, 102142, 102140, 102143, 102025, 102205, 102146, 102148, 102149, 102150, 102151, 102153, 102156, 102157, 102159, 102206, 102160, 102141, 102155, 102162, 102164, 102166, 102167, 102170, 102171, 102172, 102173, 102175, 102176, 102178, 102179, 102180, 102181, 102183, 102184, 102188, 102189, 102191, 102194, 102195, 102207, 101833, 102246, 102241, 102243, 102247, 102254, 102203, 102288, 102289, 102290, 102291, 102351, 102350, 102301, 102302, 102353, 102304, 102305, 102306, 102307, 102308, 102309, 102310, 102311, 102312, 102313, 102314, 102315, 102316, 102317, 102318, 102319, 102320, 102321, 102322, 102323, 102324, 102244, 102328, 102329, 102245, 102330, 102331, 102332, 102333, 102355, 102346, 102356, 102357, 102358, 102359, 102360, 102361, 102362, 102363, 102364, 102365, 102367, 102368, 102369, 102385, 102386, 102387, 102389, 102391, 102392, 102393, 102394, 102395, 102396, 102201, 102266, 102398, 102397, 102399, 102400, 102264, 102252, 102257, 102402, 102403, 102255, 102250, 102263, 102262, 102404, 102259, 102405, 102158, 102021, 102597, 102349, 102409, 102411, 102354, 102422, 102435, 102436, 102594, 102690, 102688, 102693, 102692, 102687, 102686, 102689, 102691, 102684, 102685, 102682, 102683, 102429, 102428, 102430, 102431, 102432, 102434, 102443, 102446, 102261, 102462, 102463, 102470, 102478, 102515, 102493, 102681, 102494, 102496, 102502, 102492, 102499, 102501, 102504, 102505, 102508, 102507, 102509, 102680, 102495, 102510, 102503, 102511, 102500, 102506, 102512, 102513, 102514, 102531, 102532, 102248, 102667, 102571, 102572, 102573, 102577, 102023, 102574, 102575, 102576, 102579, 102582, 102578, 102583, 102585, 102586, 102587, 102588, 102590, 102591, 102592, 102593, 102595, 102596, 102598, 102599, 102580, 102601, 102603, 102600, 102605, 102610, 102612, 102614, 102617, 102581, 102620, 102584, 102616, 102627, 102631, 102639, 102642, 102644, 102645, 102646, 102649, 102652, 102651, 102657, 102663, 113397, 102672, 102676, 102675, 102671, 102352, 102677, 102710, 102725, 102726, 102720, 102727, 102724, 102723, 102730, 102732, 102731, 102733, 102734, 102722, 102735, 102721, 102736, 102737, 102738, 102740, 102746, 102747, 102741, 102744, 102745, 102742, 102743, 102759, 102760, 102762, 102764, 102763, 102765, 102766, 102768, 102769, 102770, 102767, 102771, 102784, 102786, 102772]
VERSIONS = m.Version.find(m.Version.id.in_(IDS))
for i, v in enumerate(VERSIONS):
	thumb = v.thumbnail
	thumb.pop('filmstrip',None)
	thumb.pop('thumbnail',None)
	newpaths = tpaths.get_thumbnail_paths('Version', v.projectname, v.id, source='',
	                                      filename='', annotated=False)
	id_folder = int(round(v.id, -3))
	if id_folder==v.id:
		print('oh noes')
		continue
	thumbdir = Path(thumb['thumbnail_path']).parent
	if 'sabeltann/Version/%i' % v.id in thumbdir:
		new_dir = Path('S:/pipeline/qshot_storage2/thumbnails/sabeltann/Version/%i/%i'
		               % (id_folder, v.id))
		print('%i of %i' % (i+1, len(VERSIONS)), thumbdir,'\n', new_dir)
		thumb['thumbnail_path'] = str(Path(new_dir, Path(thumb['thumbnail_path']).name).normpath().fslash)
		thumb['filmstrip_path'] = str(Path(new_dir, Path(thumb['filmstrip_path']).name).normpath().fslash)
		print(thumb['thumbnail_path'], '\n', thumb['filmstrip_path'], '\n')
		# S:/pipeline/qshot_storage2/thumbnails/sabeltann/Version/102000/102030

		try:
			thumbdir.rename(new_dir)

			if thumb['filmstrip_framenums']:
				thumb['filmstrip_framenums'] = ','.join(map2(str, thumb['filmstrip_framenums']))
			if thumb['ext']:
				thumb['ext'] = str(thumb['ext'])
			if thumb['source']:
				thumb['source'] = str(thumb['source'])
			if thumb['source_in']:
				thumb['source_in'] = int(thumb['source_in'])
			if thumb['source_out']:
				thumb['source_out'] = int(thumb['source_out'])

			v._thumbnail = str(thumb)
		except Exception as err:
			print(err)
			v.commit()
	if i % 100 == 0:
		v.commit()
v.commit()

"""
mysql://Qshot_root:<password>qman.qvisten.no:3306/qshot4
S:/pipeline/qshot_storage2/thumbnails/sabeltann/Version/97230
S:/pipeline/qshot_storage2/thumbnails/sabeltann/Version/97000/97230
S:/pipeline/qshot_storage2/thumbnails/sabeltann/Version/97000/97230/q005.0_s001.0_thumbnail_%i.jpg
S:/pipeline/qshot_storage2/thumbnails/sabeltann/Version/97000/97230/q005.0_s001.0_filmstrip_%i.jpg

S:/pipeline/qshot_storage2/thumbnails/sabeltann/Version/97311
S:/pipeline/qshot_storage2/thumbnails/sabeltann/Version/97000/97311
S:/pipeline/qshot_storage2/thumbnails/sabeltann/Version/97000/97311/q005.0_s001.0_thumbnail_%i.jpg
S:/pipeline/qshot_storage2/thumbnails/sabeltann/Version/97000/97311/q005.0_s001.0_filmstrip_%i.jpg

S:/pipeline/qshot_storage2/thumbnails/sabeltann/Version/101027
S:/pipeline/qshot_storage2/thumbnails/sabeltann/Version/101000/101027
S:/pipeline/qshot_storage2/thumbnails/sabeltann/Version/101000/101027/q005.0_s001.0_thumbnail_%i.jpg
S:/pipeline/qshot_storage2/thumbnails/sabeltann/Version/101000/101027/q005.0_s001.0_filmstrip_%i.jpg

S:/pipeline/qshot_storage2/thumbnails/sabeltann/Version/102028
S:/pipeline/qshot_storage2/thumbnails/sabeltann/Version/102000/102028
S:/pipeline/qshot_storage2/thumbnails/sabeltann/Version/102000/102028/q005.0_s001.0_thumbnail_%i.jpg
S:/pipeline/qshot_storage2/thumbnails/sabeltann/Version/102000/102028/q005.0_s001.0_filmstrip_%i.jpg

S:/pipeline/qshot_storage2/thumbnails/sabeltann/Version/102693
S:/pipeline/qshot_storage2/thumbnails/sabeltann/Version/103000/102693
S:/pipeline/qshot_storage2/thumbnails/sabeltann/Version/103000/102693/q005.0_s001.0_thumbnail_%i.jpg
S:/pipeline/qshot_storage2/thumbnails/sabeltann/Version/103000/102693/q005.0_s001.0_filmstrip_%i.jpg

S:/pipeline/qshot_storage2/thumbnails/sabeltann/Version/97231
S:/pipeline/qshot_storage2/thumbnails/sabeltann/Version/97000/97231
S:/pipeline/qshot_storage2/thumbnails/sabeltann/Version/97000/97231/q005.0_s003.0_thumbnail_%i.jpg
S:/pipeline/qshot_storage2/thumbnails/sabeltann/Version/97000/97231/q005.0_s003.0_filmstrip_%i.jpg

S:/pipeline/qshot_storage2/thumbnails/sabeltann/Version/97310
S:/pipeline/qshot_storage2/thumbnails/sabeltann/Version/97000/97310
S:/pipeline/qshot_storage2/thumbnails/sabeltann/Version/97000/97310/q005.0_s003.0_thumbnail_%i.jpg
S:/pipeline/qshot_storage2/thumbnails/sabeltann/Version/97000/97310/q005.0_s003.0_filmstrip_%i.jpg

S:/pipeline/qshot_storage2/thumbnails/sabeltann/Version/101030
S:/pipeline/qshot_storage2/thumbnails/sabeltann/Version/101000/101030
S:/pipeline/qshot_storage2/thumbnails/sabeltann/Version/101000/101030/q005.0_s003.0_thumbnail_%i.jpg
S:/pipeline/qshot_storage2/thumbnails/sabeltann/Version/101000/101030/q005.0_s003.0_filmstrip_%i.jpg

S:/pipeline/qshot_storage2/thumbnails/sabeltann/Version/102027
S:/pipeline/qshot_storage2/thumbnails/sabeltann/Version/102000/102027
S:/pipeline/qshot_storage2/thumbnails/sabeltann/Version/102000/102027/q005.0_s003.0_thumbnail_%i.jpg
S:/pipeline/qshot_storage2/thumbnails/sabeltann/Version/102000/102027/q005.0_s003.0_filmstrip_%i.jpg

S:/pipeline/qshot_storage2/thumbnails/sabeltann/Version/102692
S:/pipeline/qshot_storage2/thumbnails/sabeltann/Version/103000/102692
S:/pipeline/qshot_storage2/thumbnails/sabeltann/Version/103000/102692/q005.0_s003.0_thumbnail_%i.jpg
S:/pipeline/qshot_storage2/thumbnails/sabeltann/Version/103000/102692/q005.0_s003.0_filmstrip_%i.jpg

S:/pipeline/qshot_storage2/thumbnails/sabeltann/Version/97233
S:/pipeline/qshot_storage2/thumbnails/sabeltann/Version/97000/97233
S:/pipeline/qshot_storage2/thumbnails/sabeltann/Version/97000/97233/q005.0_s005.0_thumbnail_%i.jpg
S:/pipeline/qshot_storage2/thumbnails/sabeltann/Version/97000/97233/q005.0_s005.0_filmstrip_%i.jpg

S:/pipeline/qshot_storage2/thumbnails/sabeltann/Version/97325
S:/pipeline/qshot_storage2/thumbnails/sabeltann/Version/97000/97325
S:/pipeline/qshot_storage2/thumbnails/sabeltann/Version/97000/97325/q005.0_s005.0_thumbnail_%i.jpg
S:/pipeline/qshot_storage2/thumbnails/sabeltann/Version/97000/97325/q005.0_s005.0_filmstrip_%i.jpg

S:/pipeline/qshot_storage2/thumbnails/sabeltann/Version/101084
S:/pipeline/qshot_storage2/thumbnails/sabeltann/Version/101000/101084
S:/pipeline/qshot_storage2/thumbnails/sabeltann/Version/101000/101084/q005.0_s005.0_thumbnail_%i.jpg
S:/pipeline/qshot_storage2/thumbnails/sabeltann/Version/101000/101084/q005.0_s005.0_filmstrip_%i.jpg

S:/pipeline/qshot_storage2/thumbnails/sabeltann/Version/102029
S:/pipeline/qshot_storage2/thumbnails/sabeltann/Version/102000/102029
S:/pipeline/qshot_storage2/thumbnails/sabeltann/Version/102000/102029/q005.0_s005.0_thumbnail_%i.jpg
S:/pipeline/qshot_storage2/thumbnails/sabeltann/Version/102000/102029/q005.0_s005.0_filmstrip_%i.jpg

S:/pipeline/qshot_storage2/thumbnails/sabeltann/Version/102691
S:/pipeline/qshot_storage2/thumbnails/sabeltann/Version/103000/102691
S:/pipeline/qshot_storage2/thumbnails/sabeltann/Version/103000/102691/q005.0_s005.0_thumbnail_%i.jpg
S:/pipeline/qshot_storage2/thumbnails/sabeltann/Version/103000/102691/q005.0_s005.0_filmstrip_%i.jpg

S:/pipeline/qshot_storage2/thumbnails/sabeltann/Version/101265
S:/pipeline/qshot_storage2/thumbnails/sabeltann/Version/101000/101265
S:/pipeline/qshot_storage2/thumbnails/sabeltann/Version/101000/101265/q005.0_s006.5_thumbnail_%i.jpg
S:/pipeline/qshot_storage2/thumbnails/sabeltann/Version/101000/101265/q005.0_s006.5_filmstrip_%i.jpg

S:/pipeline/qshot_storage2/thumbnails/sabeltann/Version/102690
S:/pipeline/qshot_storage2/thumbnails/sabeltann/Version/103000/102690
S:/pipeline/qshot_storage2/thumbnails/sabeltann/Version/103000/102690/q005.0_s006.5_thumbnail_%i.jpg
S:/pipeline/qshot_storage2/thumbnails/sabeltann/Version/103000/102690/q005.0_s006.5_filmstrip_%i.jpg

S:/pipeline/qshot_storage2/thumbnails/sabeltann/Version/101048
S:/pipeline/qshot_storage2/thumbnails/sabeltann/Version/101000/101048
S:/pipeline/qshot_storage2/thumbnails/sabeltann/Version/101000/101048/q005.0_s007.5_thumbnail_%i.jpg
S:/pipeline/qshot_storage2/thumbnails/sabeltann/Version/101000/101048/q005.0_s007.5_filmstrip_%i.jpg

S:/pipeline/qshot_storage2/thumbnails/sabeltann/Version/102430
S:/pipeline/qshot_storage2/thumbnails/sabeltann/Version/102000/102430
S:/pipeline/qshot_storage2/thumbnails/sabeltann/Version/102000/102430/q005.0_s007.5_thumbnail_%i.jpg
S:/pipeline/qshot_storage2/thumbnails/sabeltann/Version/102000/102430/q005.0_s007.5_filmstrip_%i.jpg

S:/pipeline/qshot_storage2/thumbnails/sabeltann/Version/101047
S:/pipeline/qshot_storage2/thumbnails/sabeltann/Version/101000/101047
S:/pipeline/qshot_storage2/thumbnails/sabeltann/Version/101000/101047/q005.0_s008.5_thumbnail_%i.jpg
S:/pipeline/qshot_storage2/thumbnails/sabeltann/Version/101000/101047/q005.0_s008.5_filmstrip_%i.jpg

S:/pipeline/qshot_storage2/thumbnails/sabeltann/Version/102689
S:/pipeline/qshot_storage2/thumbnails/sabeltann/Version/103000/102689
S:/pipeline/qshot_storage2/thumbnails/sabeltann/Version/103000/102689/q005.0_s008.5_thumbnail_%i.jpg
S:/pipeline/qshot_storage2/thumbnails/sabeltann/Version/103000/102689/q005.0_s008.5_filmstrip_%i.jpg

S:/pipeline/qshot_storage2/thumbnails/sabeltann/Version/97273
S:/pipeline/qshot_storage2/thumbnails/sabeltann/Version/97000/97273
S:/pipeline/qshot_storage2/thumbnails/sabeltann/Version/97000/97273/q005.0_s010.0_thumbnail_%i.jpg
S:/pipeline/qshot_storage2/thumbnails/sabeltann/Version/97000/97273/q005.0_s010.0_filmstrip_%i.jpg

S:/pipeline/qshot_storage2/thumbnails/sabeltann/Version/97313
S:/pipeline/qshot_storage2/thumbnails/sabeltann/Version/97000/97313
S:/pipeline/qshot_storage2/thumbnails/sabeltann/Version/97000/97313/q005.0_s010.0_thumbnail_%i.jpg
S:/pipeline/qshot_storage2/thumbnails/sabeltann/Version/97000/97313/q005.0_s010.0_filmstrip_%i.jpg

S:/pipeline/qshot_storage2/thumbnails/sabeltann/Version/101028
S:/pipeline/qshot_storage2/thumbnails/sabeltann/Version/101000/101028
S:/pipeline/qshot_storage2/thumbnails/sabeltann/Version/101000/101028/q005.0_s010.0_thumbnail_%i.jpg
S:/pipeline/qshot_storage2/thumbnails/sabeltann/Version/101000/101028/q005.0_s010.0_filmstrip_%i.jpg

S:/pipeline/qshot_storage2/thumbnails/sabeltann/Version/102033
S:/pipeline/qshot_storage2/thumbnails/sabeltann/Version/102000/102033
S:/pipeline/qshot_storage2/thumbnails/sabeltann/Version/102000/102033/q005.0_s010.0_thumbnail_%i.jpg
S:/pipeline/qshot_storage2/thumbnails/sabeltann/Version/102000/102033/q005.0_s010.0_filmstrip_%i.jpg

S:/pipeline/qshot_storage2/thumbnails/sabeltann/Version/102688
S:/pipeline/qshot_storage2/thumbnails/sabeltann/Version/103000/102688
S:/pipeline/qshot_storage2/thumbnails/sabeltann/Version/103000/102688/q005.0_s010.0_thumbnail_%i.jpg
S:/pipeline/qshot_storage2/thumbnails/sabeltann/Version/103000/102688/q005.0_s010.0_filmstrip_%i.jpg

S:/pipeline/qshot_storage2/thumbnails/sabeltann/Version/97314
S:/pipeline/qshot_storage2/thumbnails/sabeltann/Version/97000/97314
S:/pipeline/qshot_storage2/thumbnails/sabeltann/Version/97000/97314/q005.0_s011.0_thumbnail_%i.jpg
S:/pipeline/qshot_storage2/thumbnails/sabeltann/Version/97000/97314/q005.0_s011.0_filmstrip_%i.jpg

S:/pipeline/qshot_storage2/thumbnails/sabeltann/Version/97315
S:/pipeline/qshot_storage2/thumbnails/sabeltann/Version/97000/97315
S:/pipeline/qshot_storage2/thumbnails/sabeltann/Version/97000/97315/q005.0_s011.0_thumbnail_%i.jpg
S:/pipeline/qshot_storage2/thumbnails/sabeltann/Version/97000/97315/q005.0_s011.0_filmstrip_%i.jpg

S:/pipeline/qshot_storage2/thumbnails/sabeltann/Version/101045
S:/pipeline/qshot_storage2/thumbnails/sabeltann/Version/101000/101045
S:/pipeline/qshot_storage2/thumbnails/sabeltann/Version/101000/101045/q005.0_s011.0_thumbnail_%i.jpg
S:/pipeline/qshot_storage2/thumbnails/sabeltann/Version/101000/101045/q005.0_s011.0_filmstrip_%i.jpg

S:/pipeline/qshot_storage2/thumbnails/sabeltann/Version/102032
S:/pipeline/qshot_storage2/thumbnails/sabeltann/Version/102000/102032
S:/pipeline/qshot_storage2/thumbnails/sabeltann/Version/102000/102032/q005.0_s011.0_thumbnail_%i.jpg
S:/pipeline/qshot_storage2/thumbnails/sabeltann/Version/102000/102032/q005.0_s011.0_filmstrip_%i.jpg

S:/pipeline/qshot_storage2/thumbnails/sabeltann/Version/102687
S:/pipeline/qshot_storage2/thumbnails/sabeltann/Version/103000/102687
S:/pipeline/qshot_storage2/thumbnails/sabeltann/Version/103000/102687/q005.0_s011.0_thumbnail_%i.jpg
S:/pipeline/qshot_storage2/thumbnails/sabeltann/Version/103000/102687/q005.0_s011.0_filmstrip_%i.jpg

S:/pipeline/qshot_storage2/thumbnails/sabeltann/Version/97274
S:/pipeline/qshot_storage2/thumbnails/sabeltann/Version/97000/97274
S:/pipeline/qshot_storage2/thumbnails/sabeltann/Version/97000/97274/q005.0_s012.0_thumbnail_%i.jpg
S:/pipeline/qshot_storage2/thumbnails/sabeltann/Version/97000/97274/q005.0_s012.0_filmstrip_%i.jpg

S:/pipeline/qshot_storage2/thumbnails/sabeltann/Version/98021
S:/pipeline/qshot_storage2/thumbnails/sabeltann/Version/98000/98021
S:/pipeline/qshot_storage2/thumbnails/sabeltann/Version/98000/98021/q005.0_s012.0_thumbnail_%i.jpg
S:/pipeline/qshot_storage2/thumbnails/sabeltann/Version/98000/98021/q005.0_s012.0_filmstrip_%i.jpg

S:/pipeline/qshot_storage2/thumbnails/sabeltann/Version/102031
S:/pipeline/qshot_storage2/thumbnails/sabeltann/Version/102000/102031
S:/pipeline/qshot_storage2/thumbnails/sabeltann/Version/102000/102031/q005.0_s012.0_thumbnail_%i.jpg
S:/pipeline/qshot_storage2/thumbnails/sabeltann/Version/102000/102031/q005.0_s012.0_filmstrip_%i.jpg

S:/pipeline/qshot_storage2/thumbnails/sabeltann/Version/102686
S:/pipeline/qshot_storage2/thumbnails/sabeltann/Version/103000/102686
S:/pipeline/qshot_storage2/thumbnails/sabeltann/Version/103000/102686/q005.0_s012.0_thumbnail_%i.jpg
S:/pipeline/qshot_storage2/thumbnails/sabeltann/Version/103000/102686/q005.0_s012.0_filmstrip_%i.jpg

S:/pipeline/qshot_storage2/thumbnails/sabeltann/Version/97279
S:/pipeline/qshot_storage2/thumbnails/sabeltann/Version/97000/97279
S:/pipeline/qshot_storage2/thumbnails/sabeltann/Version/97000/97279/q005.0_s015.0_thumbnail_%i.jpg
S:/pipeline/qshot_storage2/thumbnails/sabeltann/Version/97000/97279/q005.0_s015.0_filmstrip_%i.jpg

S:/pipeline/qshot_storage2/thumbnails/sabeltann/Version/97326
S:/pipeline/qshot_storage2/thumbnails/sabeltann/Version/97000/97326
S:/pipeline/qshot_storage2/thumbnails/sabeltann/Version/97000/97326/q005.0_s015.0_thumbnail_%i.jpg
S:/pipeline/qshot_storage2/thumbnails/sabeltann/Version/97000/97326/q005.0_s015.0_filmstrip_%i.jpg

S:/pipeline/qshot_storage2/thumbnails/sabeltann/Version/102030
S:/pipeline/qshot_storage2/thumbnails/sabeltann/Version/102000/102030
S:/pipeline/qshot_storage2/thumbnails/sabeltann/Version/102000/102030/q005.0_s015.0_thumbnail_%i.jpg
S:/pipeline/qshot_storage2/thumbnails/sabeltann/Version/102000/102030/q005.0_s015.0_filmstrip_%i.jpg

"""