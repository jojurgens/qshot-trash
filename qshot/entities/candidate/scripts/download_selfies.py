# -*- coding: utf-8-*-

import os, sys
sys.path.append(r'C:\qvisten_pipeline\python')
sys.path.insert(0, r'C:\qvisten_pipeline\qshot_testing\qshot-2.7')
sys.path.append('C:\qvisten_pipeline\qshot')

import qshot
import requests
import shutil

import qshot.thumbnail.create_thumbnail as _cr
from qshot.sql.model import Candidate

def main():
	candidates = Candidate.find(Candidate.selfie!=None, Candidate.selfie!='')

	for c in candidates:
		url =  c.selfie#'http://www.qvistenanimation.no/wp-content/uploads/gravity_forms/1-63443bee68883410d0f9250908c8e623/2018/02/20171027_133343.jpg'
		outfile = r'S:\pipeline\qshot_storage2\misc\candidate_downloads\\'+os.path.basename(url)
		if not os.path.exists(outfile):
			#print outfile
			r = requests.get(url, stream=True)
			if r.status_code == 200:
				with open(outfile, 'wb') as f:
					r.raw.decode_content = True
					shutil.copyfileobj(r.raw, f)
			_cr.create(c, source=outfile)

if __name__=='__main__':
	main()
	print 'Done'