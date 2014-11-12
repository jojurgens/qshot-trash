
from qshot.api.find import fancyfind

def shot_shots():
	LINKED_ARGS = {'Task': {'conditions': [{'conditions': [['step', 'is', 'shoot'],
		                                                   ['status', 'is',  ['apr', 'hld', 'fin']],
		                                                   ['projectname', 'is', u'solan2'],
		                                                   ['link_type', 'is', 'Shot']],
		                                     'operator': 'and'}],
		                        'operator': 'all'}}

	shots = fancyfind('Shot',
		              linked=LINKED_ARGS,
	                  joinedload=['takes','versions'])
	return shots

shots = shot_shots()
shots

for s in shots.records:
	takes, versions = {},{}
	for t in s.takes:
		takes[(t.layer, t.takenum)