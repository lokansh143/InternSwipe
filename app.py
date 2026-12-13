import os
from flask import Flask, request, jsonify, session
from flask_cors import CORS
from pymongo import MongoClient
from pymongo.errors import DuplicateKeyError
from werkzeug.security import generate_password_hash, check_password_hash
from dotenv import load_dotenv
from bson import ObjectId
from bson.errors import InvalidId

load_dotenv()
app = Flask(__name__)
app.secret_key = os.environ['SECRET_KEY']
CORS(app, origins=['http://localhost:5173'], supports_credentials=True)
db = MongoClient(os.getenv('MONGO_URI', 'mongodb://localhost:27017')).internswipe
db.users.create_index('email', unique=True)
db.actions.create_index([('email', 1), ('internship', 1)], unique=True)

def serialize(doc):
    return {**doc, '_id': str(doc['_id'])}

@app.post('/api/register')
def register():
    data = request.get_json(silent=True) or {}
    email = str(data.get('email', '')).strip().lower()
    name = str(data.get('name', '')).strip()
    password = str(data.get('password', ''))
    if not name or '@' not in email or len(password) < 8:
        return jsonify(error='Enter a name, valid email and password of at least 8 characters'), 400
    try:
        db.users.insert_one(dict(email=email, name=name, password=generate_password_hash(password)))
    except DuplicateKeyError:
        return jsonify(error='Email already registered'), 409
    session['email'] = email
    return jsonify(name=name, email=email), 201

@app.post('/api/login')
def login():
    data = request.get_json(silent=True) or {}
    user = db.users.find_one({'email': str(data.get('email','')).strip().lower()})
    if not user or not check_password_hash(user['password'], str(data.get('password',''))):
        return jsonify(error='Invalid credentials'), 401
    session['email'] = user['email']
    return jsonify(name=user['name'], email=user['email'])

@app.get('/api/me')
def me():
    user = db.users.find_one({'email': session.get('email')}, {'password': 0, '_id': 0})
    return jsonify(user) if user else (jsonify(error='Login required'), 401)

@app.post('/api/logout')
def logout():
    session.clear()
    return jsonify(ok=True)

@app.get('/api/internships')
def internships():
    if not session.get('email'): return jsonify(error='Login required'), 401
    seen = [ObjectId(a['internship']) for a in db.actions.find({'email': session['email']})]
    rows = db.internships.find({'_id': {'$nin': seen}})
    skill = request.args.get('skill','').lower()
    location = request.args.get('location','').lower()
    return jsonify([serialize(r) for r in rows if skill in ' '.join(r['skills']).lower() and location in r['location'].lower()])

@app.post('/api/swipe')
def swipe():
    if not session.get('email'): return jsonify(error='Login required'), 401
    data = request.get_json(silent=True) or {}
    try: oid = ObjectId(str(data.get('id','')))
    except InvalidId: return jsonify(error='Invalid internship'), 400
    action = data.get('action')
    if action not in ('apply','skip') or not db.internships.find_one({'_id':oid}):
        return jsonify(error='Invalid action or internship'), 400
    db.actions.update_one({'email':session['email'], 'internship':str(oid)}, {'$set':{'action':action}}, upsert=True)
    return jsonify(ok=True)

@app.get('/api/applications')
def applications():
    if not session.get('email'): return jsonify(error='Login required'), 401
    ids = [ObjectId(a['internship']) for a in db.actions.find({'email':session['email'], 'action':'apply'})]
    return jsonify([serialize(r) for r in db.internships.find({'_id':{'$in':ids}})])

if __name__ == '__main__':
    app.run(port=5000)
