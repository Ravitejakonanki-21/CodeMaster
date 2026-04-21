# 🎓 CodeMaster Academy

CodeMaster Academy is a premium, full-stack educational EdTech platform designed for learners to master coding logically. It comes equipped with structured learning paths (Python, DSA, SQL, Django), theory chapters, MCQ practice exams, a built-in interactive coding challenge module, gamification (XP, streaks, and badges), and personalized progress racking dashboards.

## 🌟 Key Features

* **Structured Tracks:** Step-by-step topic-oriented curriculums ensuring sequential learning.
* **Smart Practice Center:** Interactive Multiple Choice Question (MCQ) systems that assess and give instant explanations and tracking.
* **Code Editor Simulator:** Simulated coding challenges (Basic through Advanced) running within Python environments, backed by specific test cases.
* **Gamified Ecosystem:** Learners earn real-time accomplishments including badges like "Code Ninja", streak days, and XP to compete on a global leaderboard. 
* **Dynamic Dashboards:** Analytics dashboards breaking down subject progress vs accuracy. 
* **Premium SaaS Design:** Built out with clean, modern glassmorphism aesthetics, dynamic SVG hover effects, and a highly responsive unified light-mode layout.

## 🛠 Tech Stack

* **Backend:** Python + Django (v4.2+)
* **Database:** SQLite (Relational structure holding relationships for Topics, Progress, Badges)
* **Frontend:** Bootstrap 5.3 + Premium Custom CSS Palette + HTML5 Templates
* **Version Control:** Git

## 🚀 Installation & Setup

1. **Clone the configuration**
   ```bash
   git clone https://github.com/Ravitejakonanki-21/CodeMaster.git
   cd CodeMaster
   ```

2. **Create a Python Virtual Environment**
   ```bash
   python -m venv venv
   source venv/bin/activate  # On macOS/Linux
   # OR
   venv\Scripts\activate   # On Windows
   ```

3. **Install Dependencies**
   ```bash
   pip install django
   ```

4. **Initialize and Seed Database**
   By default, you can bootstrap the required SQLite schemas and instantly populate premium learning datasets:
   ```bash
   python manage.py makemigrations
   python manage.py migrate
   
   # Populate dummy learning subjects, tests, MCQs, and badges!
   python seed_data.py
   ```

5. **Start Development Server**
   ```bash
   python manage.py runserver
   ```
   Navigate to `http://127.0.0.1:8000/` in your browser. 

---
*Built with ❤️ for passionate learners looking to transition into a Software Engineering career smoothly.*
