# AaharYog - Barcode Health Scanner

A Django web application that helps users make informed decisions about food products based on their health profile by scanning product barcodes.

## Features

- 🔐 User Authentication (Customer & Admin)
- 👤 Health Profile Management
- 📷 Barcode Scanning
- 🧠 Product Health Analysis
- 📊 Admin Dashboard
- 🗃️ Product Database Management

## Setup Instructions

1. Create a virtual environment:
```bash
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

2. Install dependencies:
```bash
pip install -r requirements.txt
```

3. Set up environment variables:
Create a `.env` file in the project root with:
```
DEBUG=True
SECRET_KEY=your-secret-key
DATABASE_URL=postgresql://user:password@localhost:5432/aaharyog
```

4. Run migrations:
```bash
python manage.py migrate
```

5. Create superuser:
```bash
python manage.py createsuperuser
```

6. Run the development server:
```bash
python manage.py runserver
```

## System Requirements

- Python 3.8+
- PostgreSQL
- Webcam (for barcode scanning)
- Modern web browser with camera access

## Note

For barcode scanning functionality, you need to install system dependencies:
- Windows: No additional dependencies required
- Linux: `sudo apt-get install libzbar0`
- macOS: `brew install zbar` 