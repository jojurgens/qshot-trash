from qshot.sql.model import Shot,Note

notes = Note.find(Note.projectname=='solan2_animatic2', Note.linked_entity_type=='Shot')
shots = Shot.find(Shot.projectname=='solan2')
notes_by_shot = {}
for n in notes:
	notes_by_shot.setdefault(n.link_code)
shots = dict((s.oldname, s) for s in shots)
notes