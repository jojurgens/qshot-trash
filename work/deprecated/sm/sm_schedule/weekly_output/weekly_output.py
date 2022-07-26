from __future__ import print_function
import time
from qshot.qsix import range2
tm = time.time()
import os,sys
# ------------------------------------------------------------------------------
if __name__=='__main__':
	import imp; x = os.path.dirname(__file__)
	while os.path.basename(x) != 'qshot': x = os.path.dirname(x)
	imp.load_module('startup', *imp.find_module('startup', [x])).startup()
	del(x,imp)
# ------------------------------------------------------------------------------

from qshot import Path
from qshot.sql.helpers import _sq_exe
HERE = Path(__file__).parent
WEEKS = 47

def query(final):
	if final:
		statuses = "('apr', 'fin')"
	else:
		statuses = "('ip', 'hld')"

	query = """
SELECT Shot.shoot_week AS "Week", FLOOR(SUM(Shot.cut_duration)/24) AS Seconds, COUNT(Shot.id) AS "Shot Count"
FROM `Shot`
INNER JOIN `Task` ON `Shot`.id = `Task`.shot_id
WHERE `Shot`.retired = 0
	AND `Shot`.project_id = 1000
	AND `Task`.status IN %s
	AND Shot.shoot_week IS NOT NULL
	AND Shot.shoot_week>0
	AND Shot.shoot_week!=666
	AND `Task`.step = 'shoot'
	AND `Task`.projectname = 'solan3'
	AND `Task`.link_type = 'Shot'
GROUP BY shoot_week""" % statuses
	result = {}
	for row in _sq_exe(query):
		result[row['Week']] = row
	return result


def get_data(records):
	data = []
	for i in range2(1,WEEKS):
		if i in records:
			row = records[i]
			data.append('{{week:{Week}, y:  {Seconds}, shots: {Shot Count}}},'.format(**row))
		else:
			data.append('{{week:{0}, y:  0, shots: 0}},'.format(i))
	return data


def main():
	finished = query(True)
	in_progress = query(False)
	template = Path(HERE+'/template.htm').read()

	text_finished    = get_data(finished)
	text_in_progress = get_data(in_progress)

	sep = '\n                    '
	html = template.replace('FINISHED',    sep.join(text_finished))\
		           .replace('IN_PROGRESS', sep.join(text_in_progress))
	if qshot.DEV:
		html = html.replace('HERE', 'file:///C:/qvisten_pipeline/qshot-dev/qshot/apps/sm_schedule/weekly_output/')
	else:
		html = html.replace('HERE', 'file:///C:/qvisten_pipeline/qshot/qshot/apps/sm_schedule/weekly_output/')
	outfile = Path(HERE+'/index.htm').write(html)
	return outfile


if __name__=='__main__':
	main()
	print(round(time.time()-tm, 3))
