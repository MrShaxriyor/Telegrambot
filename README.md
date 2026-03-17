# 🚀 Internship Application Telegram Bot

A professional Telegram bot built with **Aiogram 3**, designed to automate internship application collection and management.

The bot allows users to submit internship applications step-by-step and sends the collected data to:

* 📢 Telegram Channel (for HR review)
* 🐘 PostgreSQL Database (main storage)
* 📊 Google Sheets (live dashboard)

It also includes an **Admin Panel inside Telegram** for managing applications and exporting data.

---

## ✨ Features

### 👤 User Side

* Interactive FSM application form
* Contact button for phone number
* Internship direction selection
* Technology stack input
* Portfolio / GitHub link submission
* Automatic submission confirmation

### 📢 HR & Automation

* Application sent to Telegram channel
* Username or profile link included
* Data saved in PostgreSQL
* Real-time Google Sheets synchronization

### 📊 Admin Panel (Telegram)

* Bot statistics (total users & applications)
* View last 5 applications
* Delete application via inline button
* Export all applications to Excel

---

## 🧠 Tech Stack

* **Python 3.10+**
* **Aiogram 3**
* **PostgreSQL**
* **asyncpg**
* **Google Sheets API**
* **gspread**
* **openpyxl**

---

## ⚙️ Installation

### 1️⃣ Clone repository

```bash
git clone https://github.com/MrShaxriyor/Telegrambot.git
```

### 2️⃣ Install dependencies

```bash
pip install -r requirements.txt
```

### 3️⃣ Configure environment

Edit inside `bot.py`:

* Telegram Bot Token
* PostgreSQL connection URL
* Admin Telegram ID
* Google credentials JSON

### 4️⃣ Run bot

```bash
python bot.py
```

---

## 🗄 Database Tables

### users

Stores all users who started the bot.

### applications

Stores submitted internship applications.

---

## 📊 Google Sheets Integration

Applications are automatically appended to a Google Spreadsheet for HR monitoring.

Required:

* Google Cloud project
* Sheets API enabled
* Drive API enabled
* Service account JSON

---

## 🔐 Security Note

Do not publish:

* Bot token
* Database password
* Google credentials JSON

Use environment variables in production.

---

## 📌 Future Improvements

* Application status system (Accepted / Rejected)
* Broadcast messaging to users
* Pagination in admin panel
* Docker deployment
* Web admin dashboard

---

## 👨‍💻 Author

Developed as an internship task project demonstrating backend, bot automation, database integration, and admin tooling skills.
