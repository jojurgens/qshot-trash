"""Manages communication between the Qshot gui and the api.
All requests shhould go through here"""
import time
import qshot.sql.model as m
import qshot.api._base as api
import qshot.config as CONFIG
import qshot.sql.helpers as sqh

def resolve(rows):
	if 'sourcedata' in rows[0]:
		entities = [r['sourcedata'] for r in rows]
	else:
		entities = rows
	if not all([e['entity_type']==entities[0]['entity_type'] for e in entities]):
		raise ValueError('More than one entity type')
	records = api.resolve(entities[0]['entity_type'], entities)
	return records

def assetfile_set_show_as_image_sequence(rows):
	#ids = [r['sourcedata']['id'] for r in rows]
	records = resolve(rows)#m.Assetfile.find(m.Assetfile.id.in_(ids))
	for r in records:
		r.format = 'imseq'
	m.Assetfile.commit()
	return [r.extract() for r in records]

def assetfile_remove_entries(rows):
	records = resolve(rows)
	for rec in records:
		if rec.show_in_project_gallery:
			rec.show_in_project_gallery = False
			if rec.link_type=='Project':
				rec.retired = True
		else:
			rec.retired = True
	rec.commit()
	return [r.extract() for r in records]


def	set_value(rows, key, value):
	records = resolve(rows)
	if key not in records[0].columns():
		raise KeyError('%s #85712'%key)
	for rec in records:
		setattr(rec, key, value)
	rec.commit()
	return [r.extract() for r in records]


