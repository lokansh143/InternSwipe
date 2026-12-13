from app import db
for title, company, location, skills in [
    ('Python Developer Intern','Demo Labs','Hyderabad',['Python','Flask']),
    ('Frontend Intern','Sample Studio','Remote',['React','CSS']),
    ('AI/ML Intern','Example Analytics','Bengaluru',['Python','Machine Learning']),
    ('Full Stack Intern','Demo Systems','Hyderabad',['React','MongoDB','Python'])]:
    db.internships.update_one({'title':title,'company':company},{'$set':{'location':location,'skills':skills,'description':'Sample internship for demonstrating the platform.'}},upsert=True)
print('Demo internships seeded.')
