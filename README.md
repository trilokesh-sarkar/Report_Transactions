readme_text = """
# 💰 Personal Finance Tracker (Streamlit + PostgreSQL)

A lightweight finance management & expense visualization app that helps track spending, monitor budgets,
forecast future expenses using AI, and export reports — all in one dashboard.

---

## 🚀 Features# 💰 Personal Finance Intelligence Dashboard
AI-powered expense tracking, forecasting & analytics.

A full financial management dashboard built using Streamlit + PostgreSQL + Prophet,
featuring expense logging, insights, forecasting and export options — all inside one UI.

-------------------------------------------------------

🚀 Features

• Store expenses securely in PostgreSQL  
• Google sign-in with an authorized email allowlist
• Add expenses via UI form  
• KPI dashboard (Total Spend, Avg Spend, Txn Count)  
• Filtering by year/month/category/account  
• KPI drilldown with trend charts  
• Category-wise spending distribution  
• Rolling 3-month trend analytics  
• CSV & Excel export  
• 6-month forecast (Prophet)  
• 30-day forecast (daily)  
• Delete transactions from dashboard  
• Royal Black+Gold premium UI theme

-------------------------------------------------------

🧠 Forecasting

Monthly Forecast (6 months) → Requires 3 months of data  
Daily Forecast (30 days) → Requires 7+ days of history  

Both visualized with charts + prediction tables.

-------------------------------------------------------

📦 Tech Stack

• Streamlit (Web UI)  
• PostgreSQL + SQLAlchemy (Database)  
• Prophet (Forecasting AI)  
• Altair (Charts)  
• .env Secrets (Security)

-------------------------------------------------------

📂 Project Structure

finance-tracker/  
│── app.py  
│── kpi_dashboard.py  
│── kpi_drilldown.py  
│── .streamlit/styles.css  
│── requirements.txt  
│── README.md  
│── .env  
│── .gitignore  

-------------------------------------------------------

🔐 .env Configuration

DB_USER=postgres  
DB_PASSWORD=your_password  
DB_HOST=localhost  
DB_PORT=5432  
DB_NAME=finance_db  
ALLOWED_EMAILS=you@example.com

### Google Sign-In Setup

1. Create an OAuth client in Google Cloud Console and add the app callback URL as an authorized redirect URI. For local use, it is `http://localhost:8501/oauth2callback`.
2. Copy `.streamlit/secrets.toml.example` to `.streamlit/secrets.toml` and fill in the Google OAuth client ID, client secret, and a long random cookie secret.
3. Replace `you@example.com` in `allowed_emails` with the Google account permitted to use the dashboard.
4. For Streamlit hosting, add the same TOML settings to the app's deployment secrets and set `redirect_uri` to the deployed app URL ending in `/oauth2callback`.

Never commit `.streamlit/secrets.toml` or OAuth credentials. Streamlit keeps the login in a signed identity cookie, so a page refresh does not require signing in again.

-------------------------------------------------------

▶ How to Run

pip install -r requirements.txt  
streamlit run app.py  

Open browser → http://localhost:8501

-------------------------------------------------------

📥 Export Options

• Download CSV  
• Download Excel  
• Useful for budgeting, tax audit, financial planning

-------------------------------------------------------

🔥 Future Enhancements

• AI Monthly Spending Insights  
• PDF Report + Auto Email  
• WhatsApp Budget Alerts  
• OCR Receipt Scanner  
• Multi-user accounts  
• Investment Portfolio Dashboard

-------------------------------------------------------

Built for personal finance clarity & future planning. 💡📊


| Feature | Status |
|---|---|
| Add & store expenses in PostgreSQL | ✅ |
| Google sign-in with an authorized email allowlist | 🔐 |
| Interactive dashboard with monthly filters | 📊 |
| Export expenses (CSV + Excel) | 📥 |
| Category-wise spend analysis | 🏷 |
| Account usage breakdown | 👥 |
| Monthly spend trends + MoM (%) | 📈 |
| Budget tracking alerts (₹18,000 default) | ⚠ |
| AI-based expense forecasting (Prophet) | 🔮 |

---

## 📦 Tech Stack

| Component | Used |
|---|---|
| Backend | Python, Streamlit |
| Database | PostgreSQL + SQLAlchemy |
| Visualization | Altair Charts |
| AI Forecasting | Prophet |
| Secrets Management | .env |

---

## 📂 Project Structure

finance-tracker/
│── app.py
│── requirements.txt
│── .env
│── .gitignore
│── README.md

---

## 🔐 .env Configuration

DB_USER=postgres
DB_PASSWORD=your_pg_password
DB_HOST=localhost
DB_PORT=5432
DB_NAME=finance_db
ALLOWED_EMAILS=you@example.com

---

## ▶️ Run the App

pip install -r requirements.txt
streamlit run app.py

Visit: http://localhost:8501

---

## 🔮 Forecasting (Prophet Model)

Predicts next 6 months of expenses & warns when you may exceed budget.

pip install prophet

---

## 📥 Export

- Download CSV / Excel
- Great for yearly tax & monthly report tracking.

---

## 🛡 Security

✔ Password protected entry  
✔ Credentials stored in .env  
✔ .gitignore prevents leaks

---

## 🔥 Next Upgrades

| Feature | Can be added |
|---|---|
| AI category forecast | Future spend per category |
| PDF + Email Monthly Report | Export & send automatically |
| WhatsApp Alerts | Budget breach notification |
| Multi-user login | Role-based dashboards |

"""

st.text_area("📄 Project Documentation (README.md)", readme_text, height=600)
