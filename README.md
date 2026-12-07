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
• Password-protected access  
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
APP_PASSWORD=your_dashboard_login_password  
APP_SESSION_SECRET=generate_a_long_random_secret

Generate `APP_SESSION_SECRET` with `python -c "import secrets; print(secrets.token_urlsafe(48))"`. The “Remember this device for 24 hours” checkbox is enabled and checked by default when this secret is configured.

For Streamlit Community Cloud, add these values under **App settings → Secrets** (replace the placeholders):

```toml
APP_PASSWORD = "choose-a-strong-login-password"
APP_SESSION_SECRET = "paste-a-long-random-secret-here"
GITHUB_TOKEN = "github-token-with-repository-contents-access"
```

The GitHub owner, repository, branch, and file paths have defaults in the app. Add `GITHUB_OWNER`, `GITHUB_REPO`, `GITHUB_BRANCH`, or `GITHUB_FILE_PATH` only if your setup differs. GitHub settings can be read from Streamlit secrets or environment variables.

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
| Password-protected input access | 🔐 |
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
APP_PASSWORD=your_secret_password_here
APP_SESSION_SECRET=generate_a_long_random_secret

For the 24-hour device session, set a strong random `APP_SESSION_SECRET` locally and in deployment secrets. In Streamlit Cloud, also provide `APP_PASSWORD` and `GITHUB_TOKEN` in **App settings → Secrets**. The remember-device checkbox is checked by default once `APP_SESSION_SECRET` is available.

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
