# 🏛️ Civic Resolve

**Civic Resolve** is an advanced, AI-driven platform designed to modernize and streamline the management of civic complaints. By bridging the gap between citizens and government authorities, the platform ensures transparency, efficiency, and accountability in municipal and national governance.

## 🚀 Key Features

- **Multi-Tiered Dashboards:** Tailored interfaces for Citizens, Local Officers, District Admins, State Officials, and Central Government.
- **🤖 AI & Machine Learning Integrations:**
  - **NLP & Spam Detection:** Auto-categorizes complaints and filters out spam automatically.
  - **Fraud Detection:** Identifies duplicate or anomalous complaint patterns to save time for review.
  - **Image Analysis:** Automatically analyzes uploaded media for validity and context extraction.
  - **Predictive Engine:** Forecasts future civic issues based on historical clustering and demographic trends.
- **🗺️ Geo-Location & Smart Routing:** Utilizes India-specific location mapping to autonomously route complaints to the appropriate local authorities.
- **📈 Resolution Roadmaps:** Generates step-by-step resolution plans (`resolution_roadmap.py`) with ETA predictions using AI.
- **📄 Automated Reporting:** Generates downloadable PDF reports consolidating civic data for authorities.
- **🔐 Secure Authentication:** Secured authentication scopes, data crypto handling, and role-based access control (RBAC).

## 🏗️ Tech Stack

- **Backend:** Python (Application Controller), AI Engine, Predictive & Clustering algorithms.
- **Frontend:** HTML5, CSS3, JavaScript, TypeScript (Angular-style components).
- **Analytics & ML:** Scikit-learn, NLP modules, Vision capabilities.
- **Database:** SQLite / Configurable via `backend/database.py`.

## 📂 Project Structure

```text
Civic_Resolve/
├── app.py                   # Main application entry point
├── config.py                # Environment and app configurations
├── run.bat                  # Batch script for easy OS-level startup
├── seed_mock_data.py        # Database seeder for initializing sample data
├── backend/                 # Core backend logic and AI modules
│   ├── ai_engine.py         # Primary AI coordination model
│   ├── fraud_detection.py   # Anomaly and discrepancy detection
│   ├── image_analysis.py    # Computer vision processing handlers
│   └── nlp.py               # Natural language processing rules
├── components/              # Frontend TypeScript components
├── static/                  # Static assets (CSS, JS, Charts integration)
└── templates/               # HTML templates (Dashboards, Auth, Citizen UX)
```

## ⚙️ Installation & Setup

1. **Clone the repository:**
   ```bash
   git clone https://github.com/navvv29/Civic_Resolve.git
   cd Civic_Resolve
   ```

2. **Set up a virtual environment (Recommended):**
   ```bash
   python -m venv venv
   # On Windows:
   venv\Scripts\activate
   # On macOS/Linux:
   source venv/bin/activate
   ```

3. **Install dependencies:**
   ```bash
   pip install -r requirements.txt
   ```

4. **Initialize Database & Mock Data:**
   ```bash
   python seed_mock_data.py
   ```

5. **Run the application:**
   ```bash
   python app.py
   # OR run the provided batch script on Windows:
   run.bat
   ```

6. **Access the application:**
   Open your preferred web browser and navigate to the local server host, usually `http://127.0.0.1:5000`.

## 💡 Usage Workflow

- **Citizens** can create secured accounts, submit regional complaints with evidence (images/documents), and track real-time resolution statuses.
- **Authorities** log into tailored tiered dashboards to monitor clustered issues, evaluate AI-generated resolution roadmaps, and transition complaint life cycles efficiently.

## 🤝 Contributing
Contributions, issue registrations, and feature requests are welcome! Ensure you follow conventional commit guidelines when pushing changes.
