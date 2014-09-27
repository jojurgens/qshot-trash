from qshot.sql.model import Take

takes = Take.find(Take.projectname=='solan2', Take.status=='Shoot Done', joinedload=['versions'])
for t in takes:

tits