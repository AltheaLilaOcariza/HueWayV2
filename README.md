# 🎨 HueWay – Color Recognition & Analysis System

**HueWay** is a web-based color recognition and analysis application designed to identify colors from a live camera feed. It allows users to scan colors, view their corresponding color values, analyze recognized colors, and save their scans for future reference.

The application aims to make color identification easier and more accessible through an intuitive and user-friendly interface.

## ✨ Features

- **Color Recognition** – Detect and recognize colors using a camera.
- **Color Analysis** – Analyze detected colors and retrieve their corresponding color information.
- **View Results** – Display recognized colors with their HEX values and visual color previews.
- **Save Scans** – Save recognized color results for future reference.
- **Scan History** – View previously saved color scans.

## 🛠️ Technologies Used

| Technology | Purpose |
|---|---|
| Python | Main programming language |
| Django | Backend web framework |
| PostgreSQL | Database management |
| HTML5 | Web page structure |
| CSS3 | Styling and layout |
| JavaScript | Client-side functionality |
| Supabase | Database hosting |
| Render | Application deployment |

## ⚙️ Installation and Setup

### Prerequisites

Make sure you have the following installed:

- Python
- Git
- PostgreSQL (if using a local database)
- pip

### 1. Clone the Repository

```bash
git clone https://github.com/YOUR-USERNAME/HueWay.git
```

Navigate to the project directory:

```bash
cd HueWay
```

### 2. Create a Virtual Environment

```bash
python -m venv venv
```

Activate the virtual environment.

**Windows:**
```bash
venv\Scripts\activate
```

**Linux / macOS:**
```bash
source venv/bin/activate
```

### 3. Install Dependencies

```bash
pip install -r requirements.txt
```

### 4. Configure Environment Variables

Create a `.env` file in the project root directory and configure the required environment variables.

Example:

```env
SECRET_KEY=your-secret-key
DEBUG=True
DATABASE_URL=your-database-url
```

Make sure to provide the environment variables required by your project's settings.

### 5. Apply Database Migrations

```bash
python manage.py migrate
```

### 6. Run the Development Server

```bash
python manage.py runserver
```

Open your browser and visit:

```text
http://127.0.0.1:8000/
```

## 📂 Project Structure

```text
HueWay/
│
├── manage.py
├── requirements.txt
├── .env
├── .gitignore
│
├── [Django Project Directory]/
│   ├── settings.py
│   ├── urls.py
│   ├── asgi.py
│   └── wsgi.py
│
├── [Application Directories]/
│   ├── models.py
│   ├── views.py
│   ├── urls.py
│   └── ...
│
├── templates/
│
└── static/
```

*Note: Directory names may vary depending on the actual project structure.*

## 🚀 Deployment

HueWay is designed for deployment using:

- **Render** – Hosts the Django web application.
- **Supabase** – Provides the PostgreSQL database.

Deployment requires configuring the appropriate environment variables, installing dependencies, applying database migrations, and collecting static files.

## 🔒 Security

- Keep sensitive credentials in environment variables.
- Never commit your `.env` file.
- Keep `DEBUG=False` in production.
- Configure Django's allowed hosts and security settings appropriately.

## 🎯 Project Objectives

HueWay aims to:

1. Provide an accessible way to recognize colors.
2. Display useful color information for identified colors.
3. Allow users to save and revisit previously recognized colors.
4. Demonstrate the integration of web technologies, image processing, and database management.

## 👩‍💻 Developers

**HueWay** is a software development project built using Python and Django.

---

<p align="center">
  Made with 💜 using Django and Python
</p>