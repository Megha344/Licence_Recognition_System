# 🚗 License Recognition System

A web-based **License Plate Recognition System** developed using Python, Flask, EasyOCR, SQLite, HTML and CSS. The system recognizes vehicle registration numbers from uploaded vehicle images and maintains vehicle entry and exit records.

## 📌 Project Overview

The License Recognition System is designed to simplify vehicle entry and exit management in parking areas.

Traditionally, vehicle details are recorded manually, which can be time-consuming and may lead to human errors. This project uses Optical Character Recognition (OCR) to automatically extract the vehicle registration number from an uploaded image.

The application allows users to upload a vehicle image, select the Entry or Exit option, recognize the number plate using EasyOCR, and manage vehicle records in an SQLite database.

## 🎯 Objectives

- To recognize vehicle registration numbers from uploaded images.
- To reduce manual vehicle number entry.
- To maintain vehicle entry and exit records.
- To store vehicle information in an SQLite database.
- To provide a simple and user-friendly web interface.

## 🛠️ Technologies Used

| Technology | Purpose |
|---|---|
| Python 3.11 | Main programming language |
| Flask | Backend web framework |
| EasyOCR | Optical Character Recognition |
| SQLite | Database management |
| HTML | Web page structure |
| CSS | Frontend styling |
| OpenCV | Image processing support |

## ⚙️ System Features

- **Image Upload:** Upload a vehicle image through the web application.
- **Automatic Number Recognition:** EasyOCR extracts text from the uploaded image.
- **Entry Management:** Records the vehicle's entry information.
- **Exit Management:** Processes vehicle exit information.
- **Database Storage:** Stores vehicle records using SQLite.
- **Web Interface:** Provides a simple interface for interacting with the system.

## 🏗️ System Architecture

```text
        USER
          |
          v
   FLASK WEB APPLICATION
          |
          v
     IMAGE UPLOAD
          |
          v
       EASYOCR
          |
          v
  VEHICLE NUMBER EXTRACTION
          |
          v
   ENTRY / EXIT PROCESSING
          |
          v
    SQLITE DATABASE
          |
          v
    DISPLAY RESULTS
```

## 📂 Project Structure

```text
License_Recognition_System/
│
├── app.py
├── templates/
│   └── index.html
│
├── static/
│   └── style.css
│
├── images/
│
├── outputs/
│
├── uploads/
│
├── venv/
│
└── README.md
```

*Note: Adjust the folder structure above if your final project uses different filenames or folders. Do not upload your virtual environment (`venv`) to GitHub.*

## 💻 Installation and Setup

Follow these steps to run the project on your computer.

### 1. Clone the Repository

```bash
git clone YOUR_GITHUB_REPOSITORY_URL
```

### 2. Open the Project Folder

```bash
cd License_Recognition_System
```

### 3. Create a Virtual Environment

```bash
py -3.11 -m venv venv
```

### 4. Activate the Virtual Environment

For Windows PowerShell:

```powershell
Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass
.\venv\Scripts\Activate.ps1
```

### 5. Install Required Libraries

```bash
python -m pip install flask easyocr
```

If your application uses additional packages, install those too.

### 6. Run the Application

```bash
python app.py
```

### 7. Open in Your Browser

Visit:

```text
http://127.0.0.1:5000
```

The License Recognition System should now be accessible in your browser.

## 🔄 Working Process

1. Open the web application.
2. Upload an image containing a vehicle number plate.
3. Select the vehicle operation: Entry or Exit.
4. The application processes the uploaded image using EasyOCR.
5. The recognized vehicle number is processed by the Flask backend.
6. Vehicle entry or exit information is stored in SQLite.
7. The application displays the processing result.

## 📸 Screenshots

Add your actual project screenshots in this section.

### 1. Home Page

<!-- Add your home page screenshot here -->

### 2. Vehicle Image Upload

<!-- Add your image upload screenshot here -->

### 3. OCR Recognition Result

<!-- Add your OCR result screenshot here -->

### 4. Vehicle Entry Record

<!-- Add your entry record screenshot here -->

### 5. Vehicle Exit Record

<!-- Add your exit record screenshot here -->

## ⚠️ Limitations

- Recognition accuracy depends on image quality.
- Blurred or unclear number plates may affect OCR results.
- Poor lighting and different plate angles can reduce recognition accuracy.
- The current system works with uploaded images and does not provide live CCTV recognition.

## 🚀 Future Enhancements

- Integration with live CCTV cameras.
- Improved number plate recognition accuracy.
- Admin login and authentication.
- Automatic parking fee calculation.
- Advanced vehicle search and reporting.
- Deployment on a cloud server.

## 🎓 Project Information

**Project Name:** License Recognition System

**Domain:** Machine Learning / Image Processing

**Programming Language:** Python

**Framework:** Flask

**OCR Library:** EasyOCR

**Database:** SQLite

**Project Type:** Academic Project

## 👩‍💻 Author

**Developed as an academic project using Python and Machine Learning technologies.**

---

⭐ If you find this project useful, consider giving the repository a star!
