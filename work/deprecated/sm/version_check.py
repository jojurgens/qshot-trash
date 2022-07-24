from __future__ import print_function
import imp, os, sys
x = os.path.dirname(__file__)
while os.path.basename(x) != 'qshot':
	x = os.path.dirname(x)
startup = imp.load_module('startup', *imp.find_module('startup', [x]))
startup.startup()
del(imp, startup)

import qshot
from qshot.api.find import fancyfind

"""
CHECK
q039.0_s006.0  (old man conform)
q009.0_s013.5 (extra shot)
q124.0_s002.0 wrong take
"""
ERRORS = {
    'denoise': [],
    'denoise_ignore': [],
    'comp_ignore': [],
    'comp': [],
    'dupes': [],
}

def _get_versions_by_step(t):
	shoot    = [v for v in t['versions'] if v['step'] == 'shoot']
	if not shoot:
		if t['status'] not in ('omt','rdy'):
			if t['status'] not in ('planned','Planned'):
				print('NO SHOOT', t['code']) # breakpoint
			return [],[],[],[],[]
		return [],[],[],[],[]

	anim = None # anim take
	if 'anim' in t.code:
		anim = sorted(shoot, key=lambda x: x['length'])
		if not anim:
			print('NO ANIM', t.code, [x.code for x in t.versions])

	cleanup =  [v for v in t['versions'] if v['step'].lower() == 'cleanup']
	denoised = [v for v in t['versions'] if v['step'].lower() == 'denoise']
	comped   = [v for v in t['shots'][0].versions if v.step.lower() == 'comp']
	comped = sorted(comped, key=lambda v: v.code)
	return shoot, anim, denoised, cleanup, comped

def do_shotBANG(t):
	if t['code'].startswith('q20'): # need to implement ignore column on shot
		return

	# arrange all versions on given take by step
	shoot, anim, denoised, cleanup, comped = _get_versions_by_step(t)

	if not t['shots']:
		print('TAKE > SHOT ERROR', t['code'])
		return  # breakpoint

	shot_length = t['shots'][0]['cut_duration']

	if len(shoot)>1:
		# each take should have only one shoot version, but sometimes we get two - one for Smunit and one for Qfile
		print('DUPE SHOOT VERSIONS', t['code']) # breakpoint
		ERRORS['dupes'].append(t['code'])

	if len(denoised)>1:
		# each take should have only one denoise version - dont know if this has ever happened, but we'll see
		print('DUPE DENOISE VERSIONS', t['code']) # breakpoint
		ERRORS['dupes'].append(t['code'])

	if shoot and denoised:
		shoot, denoised = shoot[0], denoised[0]

		if shoot['length'] != denoised['length']:
			# shoot and denoise should always be the same length
			comment = (' (%s)' % shoot['comment'] if shoot['comment'] else '')
			message = '%s - shoot/denoise: %s/%s%s' \
			      % (t['code'].ljust(17), shoot['length'], denoised['length'], comment)

			if comment == ' (1 frame diff)':
				ERRORS['denoise_ignore'].append(message)
			else:
				ERRORS['denoise_ignore'].append(message)

		elif shoot['source_in'] != denoised['source_in']:

			print('IN', t['code'], shoot['source_in'] != denoised['source_in'])
		elif shoot['source_out'] != denoised['source_out']:

			print('OUT', t['code'], shoot['source_in'] != denoised['source_in'])

	if anim and comped:
		# this is kind'a clunbky, since we may be checking the wrong anima version,
		# but deal with that on hakkebakke
		if t.code in ('q002.0_s018.0_anim2_t1','q009.0_s005.0'):
			return
		anim = anim[0]
		comp = comped[-1]
		if anim['length'] != comp['length']:

			comment = (' (%s)' % comp['comment'] if comp['comment'] else '')
			message = '%s - %s/%s%s' % (t['code'], anim['length'],
			                            comp['length'], comment)
			if 'ignore' in comment:
				# if errors have already been identified as not critical, you can write
				# something nice in the Version comment column that imcludes the word
				# 'ignore'. For example 'ignore length diff'
				ERRORS['comp_ignore'].append(message)
			else:

				ERRORS['comp'].append(message)

		elif anim['source_in'] != comp['source_in']:

			print('COMP IN   : %s - %s/%s' % (t['code'], anim['source_in'], comp['source_in']))
			t
		elif anim['source_out'] != comp['source_out']:

			print('COMP OUT  : %s - %s/%s' % (t['code'], anim['source_out'], comp['source_out']))
			t

##			if 'anim' in t['layer']:
##				if shoot['length']-20 < shot_length:
##					print 'TAKE TOO SHORT', t['code'], shot_length, shoot['length']
##				elif shoot['length'] < shot_length:
##					print 'TAKE MUCH TOO SHORT', t['code'], shot_length, shoot['length']

'status!=planned,project_id=409'
def check_version_length():
	# Fetch shots and versions, then run do_shotBANG() on each one
	import qshot.sql.model as m
##	takes = fancyfind('Take',
##	                  [['status','is_not','planned'],
##	                   ['project_id', 'is', 409]],
##	                  joinedload=['versions','shots'])
	takes = m.Take.find(m.Take.project_id==409,
	                    m.Take.status.notin_(['omt','rej']),
	                    joinedload=['versions','shots'])
	shots = m.Shot.find(m.Shot.project_id==409,
	                    joinedload=['versions'],
	                    precommit=qshot.NOCOMMIT)
	for t in takes:
		do_shotBANG(t)

	for k in ('dupes', 'denoise', 'comp', 'denoise_ignore', 'comp_ignore'):
		print('-'*80)
		print(k+':')
		if ERRORS[k]:
			print('\t'+'\n\t'.join(ERRORS[k]))
		else:
			print('None')
			
def check_version_length2():
	takes = api.find('Take', projectname='solan2', joinedload=['versions','shots'])
	for t in takes.data:
		shoot    = [v for v in t['versions'] if v['step'] == 'shoot']
		denoised = [v for v in t['versions'] if v['step'].lower() == 'denoise']
		if not t['shots']:
			print('TAKE > SHOT ERROR', t['code'])
			continue
		shot_length = t['shots'][0]['cut_duration']
		if len(shoot)>1:
			print('DUPE', t['code'])
	##	if len(denoised)>1:
	##		t
		if shoot and denoised:
			shoot, denoised = shoot[0], denoised[0]
			if shoot['length'] != denoised['length']:
				print('LENGTH', t['code'])
			elif shoot['source_in'] != denoised['source_in']:
				print('IN', t['code'], shoot['source_in'] != denoised['source_in'])
			elif shoot['source_out'] != denoised['source_out']:
				print('OUT', t['code'], shoot['source_in'] != denoised['source_in'])
				t
			if 'anim' in t['layer']:
				if shoot['length']-20 < shot_length:
					print('TAKE TOO SHORT', t['code'], shot_length, shoot['length'])
				elif shoot['length'] < shot_length:
					print('TAKE MUCH TOO SHORT', t['code'], shot_length, shoot['length'])