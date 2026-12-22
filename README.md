<img width="1861" height="883" alt="Screenshot 2026-12-23 002254" src="https://github.com/user-attachments/assets/31c631e5-cd14-4e1d-8b92-a7a9ecfaac94" />

<img width="1896" height="943" alt="Screenshot 2026-12-23 001828" src="https://github.com/user-attachments/assets/a3588b33-aad5-4dfb-a848-3c24331edfe4" />
# 🎓 CampusConnect AI
### Your Smart College Information Assistant

**Making college information easier to find, one question at a time.**

CampusConnect AI is an AI-powered college information chatbot designed to help students quickly access important college information through a simple conversational interface.

Instead of searching through multiple documents or repeatedly contacting college staff, students can ask questions and receive relevant answers from FAQs and official college PDF documents.

---

## 🚀 Key Features

- 💬 **Smart FAQ Chatbot** – Answers common college-related questions.
- 📄 **PDF Question Answering** – Finds relevant information from college PDF documents.
- 🌐 **Multilingual FAQ Support** – Supports English and Telugu FAQ questions.
- 🔐 **Admin Dashboard** – Secure administrator login.
- 📝 **FAQ Management** – Add, edit and delete FAQ entries.
- ⭐ **Student Feedback** – Collects feedback on chatbot answers.
- 📊 **Analytics Dashboard** – Tracks total questions, FAQ answers, PDF answers and unanswered questions.
- 📌 **Source References** – Displays PDF filename and page number with document-based answers.

---

## 🛠️ Technology Stack

| Technology | Purpose |
|---|---|
| Python | Main programming language |
| Flask | Backend framework |
| HTML | Webpage structure |
| CSS | User interface design |
| JavaScript | Frontend interactions |
| SQLite | Database |
| scikit-learn | Text similarity and FAQ matching |
| PyMuPDF | PDF text extraction |
| Git & GitHub | Version control |

---

## ⚙️ How It Works

1. Student enters a question.
2. Flask receives the question.
3. The system searches the FAQ collection.
4. If no suitable FAQ is found, it searches extracted PDF text.
5. The relevant answer and source are displayed.
6. Question activity is recorded in the analytics database.

---

## 📂 Project Structure

```text
CampusConnect-AI/
│
├── app.py
├── faqs.json
├── pdf_reader.py
├── pdf_search.py
├── requirements.txt
├── .gitignore
│
├── documents/
│
├── templates/
│   ├── index.html
│   └── admin.html
│
└── static/
    ├── style.css
    ├── script.js
    └── admin.js
```

---

## 💻 Installation and Setup

**Step 1: Clone the repository**

```bash
git clone https://github.com/koushik1804-always/CampusConnect-AI.git
```

**Step 2: Open the project folder**

```bash
cd CampusConnect-AI
```

**Step 3: Create a virtual environment**

```bash
python -m venv venv
```

**Step 4: Activate the environment (Windows)**

```powershell
venv\Scripts\activate
```

**Step 5: Install dependencies**

```bash
python -m pip install -r requirements.txt
```

**Step 6: Configure the admin password**

```powershell
$env:ADMIN_PASSWORD="ChooseYourOwnStrongPassword"
```

**Step 7: Prepare college PDF documents**

Place approved college PDF files inside the `documents` folder, then run:

```bash
python pdf_reader.py
```

This generates the PDF text data used by the chatbot.

**Step 8: Start the application**

```bash
python app.py
```

Open your browser:

```text
http://127.0.0.1:5000
```

---

## 🎯 Project Objectives

- Make college information easily accessible.
- Reduce repeated basic queries.
- Improve the student information experience.
- Help administrators manage FAQs efficiently.
- Understand student information needs through analytics.

---

## 🔮 Future Enhancements

- Voice-based question answering.
- Improved multilingual conversations.
- OCR support for scanned PDF documents.
- Mobile-friendly application.
- Deployment to a cloud platform.
- Integration with official college portals.

---

## 👨‍💻 Developed By

**Project:** CampusConnect AI  
**Event:** IGNITE 2026  
**Developer:** [koushik,satyachaitanya,sriram surya , akshay]  
**College:** [RAGHU ENGINEERING COLLEGE]

---

## ❤️ Acknowledgement

Built as a hackathon project with the goal of making college information more accessible, organized and student-friendly.

**CampusConnect AI – Connecting Students with Information.**
