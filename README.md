# 🎓 Student Dropout Predictor

Student Dropout Predictor is a Machine Learning web application built to help educational institutions and users identify students who might be at risk of dropping out. By taking key academic and demographic details—such as age, course, scholarship status, tuition payment status, and first-semester grades—the app processes the data and instantly gives a risk assessment with a percentage chance of dropout. 

In addition to real-time ML predictions, the app features a full backend database system that automatically saves every calculation. Users can review past student evaluations at any time by clicking the "View Dropout Records" button at the top right of the page. The project is designed with a lightweight frontend using standard web tools and a fast, lightweight Python backend.

---

## 🌟 Key Features

* **Instant Risk Assessment:** Calculates whether a student is high risk or low risk based on their inputs.
* **Probability Output:** Shows the exact percentage probability of dropping out rather than just a simple yes/no answer.
* **Automatic Data Logging:** Saves every user submission into a local SQLite database without needing manual input.
* **Historical Records Viewer:** Includes a top-right popup modal to easily view, inspect, and track all past student evaluations.
* **Simple Interface:** Clean layout that keeps inputs straightforward and user-friendly.

---

## 🛠️ Tech Stack

* **Frontend:** HTML5, CSS3, JavaScript (Fetch API)
* **Backend:** Python, Flask, Flask-CORS, Flask-SQLAlchemy (SQLite)
* **Machine Learning:** Scikit-Learn, Pandas, Joblib

---

## 📁 File Structure

```text
├── app.py                 # Main Flask backend server and database setup
├── index.html             # Web page interface
├── style.css              # Page styling and modal designs
├── script.js              # Frontend logic and API calls
├── model.pkl              # Saved Machine Learning model
├── model_columns.pkl      # Feature column mappings for model input
└── dropout_records.db     # SQLite database (auto-created on first run)
⚙️ How to Setup and Run
1. Prerequisites
Make sure you have Python 3.8 or higher installed on your computer.

2. Install Required Libraries
Open your terminal inside the project directory and install the required packages:

Bash
pip install flask flask-cors flask-sqlalchemy pandas scikit-learn joblib
3. Start the Backend Server
Run the Flask server:

Bash
python app.py
4. Open the Web Application
Open your browser and navigate to http://127.0.0.1:5000/ or use VS Code's Live Server extension on index.html while app.py is running in the background.

🔌 How It Works Under the Hood
User Submits Details: The user fills out the form on the frontend and clicks Predict Risk.

API Request: JavaScript sends the data as a JSON payload to the /predict route in Flask.

ML Processing: The Flask backend formats the inputs, runs them through model.pkl, and calculates the dropout probability.

Database Saving: Flask automatically saves the input values, calculated prediction, probability, and current date into dropout_records.db.

Displaying Results: The frontend receives the response and displays the risk level on screen.

Viewing Past Records: When View Dropout Records is clicked, JavaScript calls the /records route to fetch all saved entries and displays them in a neat pop-up table.

📄 License
This project is open-source and free to use for educational and development purposes.