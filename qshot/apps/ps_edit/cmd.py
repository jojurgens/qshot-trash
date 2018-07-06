import os
import sys
import json
import pprint
HERE = os.path.dirname(__file__)

if __name__=='__main__':
	for f in (HERE+'/1_args.txt', HERE+'/2_json.txt', HERE+'/3_error.txt'):
		if os.path.exists(f):
			os.remove(f)
	try:
		with open(HERE+'/1_args.txt', 'w') as f:
			f.write(str(sys.argv))

		import json
		try:
			data = json.loads(sys.argv[1])
		except:
			data = eval(sys.argv[1])
		with open(HERE+'/2_json.txt', 'w') as f:
			f.write(str(data))

	except Exception as err:
		with open(HERE+'/3_error.txt', 'w') as f:
			f.write(repr(err))

	import create_ps_note
	create_ps_note.main(gallery_item = int(data['galleryId']),
	                    psdfile = data['rawPath'].replace('/s/pipeline/', 'S:/pipeline/'),
	                    pngfile = data['proxyPath'].replace('/s/pipeline/', 'S:/pipeline/'),
	                    note_subject = data['noteTitle'],
	                    note_content = data['noteContent'])