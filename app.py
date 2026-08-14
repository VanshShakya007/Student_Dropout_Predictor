from flask import Flask, request, jsonify, send_from_directory
from flask_cors import CORS
from flask_sqlalchemy import SQLAlchemy
from datetime import datetime
import joblib
import pandas as pd

app = Flask(__name__, static_folder='.')
CORS(app, resources={r"/*": {"origins": "*"}})

# 1. Configure SQLite Database
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///dropout_records.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
db = SQLAlchemy(app)

# 2. Define Database Model Table
class StudentRecord(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    age = db.Column(db.Float, nullable=False)
    course = db.Column(db.Integer, nullable=False)
    scholarship = db.Column(db.Integer, nullable=False)
    tuition = db.Column(db.Integer, nullable=False)
    grade = db.Column(db.Float, nullable=False)
    prediction = db.Column(db.String(20), nullable=False)
    probability = db.Column(db.Float, nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

# Create database file and tables automatically
with app.app_context():
    db.create_all()

# Load ML Artifacts
model = joblib.load('model.pkl')
model_columns = joblib.load('model_columns.pkl')

@app.route('/')
def home():
    return send_from_directory('.', 'index.html')

@app.route('/predict', methods=['POST'])
def predict():
    try:
        data = request.get_json()

        age = float(data.get('age', 20))
        course = int(data.get('course', 171))
        scholarship = int(data.get('scholarship', 0))
        tuition = int(data.get('tuition', 1))
        grade = float(data.get('grade', 12.0))

        # Prepare input data for ML model
        input_dict = {
            'Age at enrollment': age,
            'Scholarship holder': scholarship,
            'Tuition fees up to date': tuition,
            'Curricular units 1st sem (grade)': grade
        }
        input_df = pd.DataFrame([input_dict])

        for col in model_columns:
            if col.startswith('Course_'):
                try:
                    course_num = int(col.replace('Course_', ''))
                    input_df[col] = 1 if course_num == course else 0
                except ValueError:
                    input_df[col] = 0

        input_df = input_df.reindex(columns=model_columns, fill_value=0)

        prediction_val = int(model.predict(input_df)[0])
        prob_val = round(float(model.predict_proba(input_df)[0][1]) * 100, 2)
        prediction_str = 'Dropout' if prediction_val == 1 else 'Not Dropout'

        # Save student record into SQLite database
        record = StudentRecord(
            age=age,
            course=course,
            scholarship=scholarship,
            tuition=tuition,
            grade=grade,
            prediction=prediction_str,
            probability=prob_val
        )
        db.session.add(record)
        db.session.commit()

        return jsonify({
            'status': 'success',
            'prediction': prediction_str,
            'dropout_probability': prob_val
        })

    except Exception as e:
        print("Backend Error:", str(e))
        return jsonify({'status': 'error', 'message': str(e)}), 500

# Route to fetch all saved records from the database
@app.route('/records', methods=['GET'])
def get_records():
    records = StudentRecord.query.order_by(StudentRecord.created_at.desc()).all()
    results = []
    for r in records:
        results.append({
            'id': r.id,
            'age': r.age,
            'course': r.course,
            'scholarship': 'Yes' if r.scholarship == 1 else 'No',
            'tuition': 'Yes' if r.tuition == 1 else 'No',
            'grade': r.grade,
            'prediction': r.prediction,
            'probability': r.probability,
            'date': r.created_at.strftime('%Y-%m-%d %H:%M:%S')
        })
    return jsonify(results)

# --- NEW DELETION ENDPOINTS ---

# 1. Clear All Records
@app.route('/clear-records', methods=['DELETE'])
def clear_records():
    try:
        db.session.query(StudentRecord).delete()
        db.session.commit()
        return jsonify({'status': 'success', 'message': 'All records cleared successfully!'}), 200
    except Exception as e:
        db.session.rollback()
        return jsonify({'status': 'error', 'message': str(e)}), 500

# 2. Delete Single Record by ID
@app.route('/delete-record/<int:record_id>', methods=['DELETE'])
def delete_record(record_id):
    try:
        record = StudentRecord.query.get(record_id)
        if record:
            db.session.delete(record)
            db.session.commit()
            return jsonify({'status': 'success', 'message': f'Record {record_id} deleted.'}), 200
        else:
            return jsonify({'status': 'error', 'message': 'Record not found.'}), 404
    except Exception as e:
        db.session.rollback()
        return jsonify({'status': 'error', 'message': str(e)}), 500

# 3. Delete Selected Records (Multiple IDs)
@app.route('/delete-multiple', methods=['POST'])
def delete_multiple():
    try:
        data = request.get_json()
        ids = data.get('ids', [])
        
        if not ids:
            return jsonify({'status': 'error', 'message': 'No record IDs provided.'}), 400

        StudentRecord.query.filter(StudentRecord.id.in_(ids)).delete(synchronize_session=False)
        db.session.commit()

        return jsonify({'status': 'success', 'message': f'{len(ids)} records deleted successfully.'}), 200
    except Exception as e:
        db.session.rollback()
        return jsonify({'status': 'error', 'message': str(e)}), 500

if __name__ == '__main__':
    app.run(host='127.0.0.1', port=5000, debug=True)