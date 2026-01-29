# Digital Twin Health Assistant

## Project Overview
The **Digital Twin Health Assistant** is an AI-powered system that creates a
virtual representation of a patient's health state. It processes medical
documents, performs health analysis, enables AI-based interaction, and
visualizes health progression securely.

---

## Task Completed
- AI-powered health chat assistant
- Digital health representation and simulation
- Medical PDF and image processing
- OCR-based data extraction
- Health score analysis and visualization
- Secure file handling and scanning
- Local LLM inference using llama.cpp

---

## Main Libraries Used

### Backend Libraries (Python)

#### Core Web Framework
- **FastAPI** – Modern web API framework
- **Uvicorn** – ASGI server
- **Pydantic** – Data validation and settings management

#### AI & Language Models
- **LangChain** – Framework for building AI applications
- **LangGraph** – AI agent workflows
- **Agno** – AI agent framework
- **Google Generative AI** – AI model integration
- **OpenAI (via llama.cpp)** – Local LLM inference

#### Data Processing & OCR
- **PyMuPDF** – PDF text extraction
- **Pillow** – Image processing
- **Pytesseract** – Optical Character Recognition (OCR)

#### Database & Data Analysis
- **SQLModel** – SQL ORM
- **SQLAlchemy** – Database toolkit
- **Pandas** – Data manipulation
- **NumPy** – Numerical computing

#### Web Scraping & Search
- **httpx** – HTTP client
- **BeautifulSoup4** – HTML parsing
- **DuckDuckGo Search** – Web search
- **Readability-lxml** – Content extraction
- **Trafilatura** – Web scraping

#### Security & File Handling
- **Clamd** – Virus scanning
- **Python-magic** – File type detection

#### Machine Learning
- **TensorFlow** – ML framework (custom chatbot)

#### Utilities
- **Python-dotenv** – Environment variables
- **orjson** – Fast JSON processing
- **Requests** – HTTP client
- **gTTS** – Text-to-Speech

---

### Frontend Libraries (JavaScript / TypeScript)

#### Core Framework
- **React**
- **React DOM**
- **TypeScript**

#### Charts & Visualization
- **Chart.js**
- **React Chart.js 2**

#### PDF & Image Handling
- **html2canvas**
- **jsPDF**

#### Text Processing
- **React Markdown**
- **Remark GFM**

#### Development Tools
- **Vite**
- **ESLint**
- **TypeScript ESLint**

---

## External Dependency

### llama.cpp
- Local LLM inference engine written in C++
- Enables AI chat without cloud dependency
- Model files are excluded from this repository

---

## Key Technology Categories
- **AI/ML:** LangChain, TensorFlow, llama.cpp
- **Web:** FastAPI, React, Chart.js
- **Data:** Pandas, NumPy, SQLModel
- **OCR/PDF:** PyMuPDF, Pytesseract, Pillow
- **Search:** DuckDuckGo, BeautifulSoup, Trafilatura
- **Security:** Clamd, Python-magic

---

## Data Privacy Note
Medical, demo, and report files are excluded from this repository to ensure
data privacy and security.
