# 🇮🇳 Aadhaar Societal Trends Analysis

> **UIDAI Data Hackathon 2026** - Unlocking societal trends in Aadhaar enrollment and verification data

[![Python](https://img.shields.io/badge/Python-3.11+-blue.svg)](https://python.org)
[![Next.js](https://img.shields.io/badge/Next.js-15-black.svg)](https://nextjs.org)
[![FastAPI](https://img.shields.io/badge/FastAPI-0.109+-green.svg)](https://fastapi.tiangolo.com)
[![LangChain](https://img.shields.io/badge/LangChain-0.1+-orange.svg)](https://langchain.com)

## 🎯 Overview

This application analyzes ~5 million Aadhaar records across:
- **1.86M** Biometric verification records
- **2.07M** Demographic verification records  
- **1.01M** Enrollment records

Covering all Indian states, districts, and PIN codes to uncover societal trends in digital inclusion.

## 🚀 Features

### 📊 Dashboard
- Real-time KPIs: Total enrollments, verifications, coverage metrics
- Age distribution analysis
- Top/bottom performing states
- AI-generated executive summary

### 📈 Analytics
- **Digital Divide Analysis**: Urban vs Rural enrollment gaps
- **Vulnerability Index**: Districts requiring priority intervention
- **Age Group Patterns**: Demographic distribution across states

### 🗺️ Geographic Analysis
- State and district-level enrollment data
- Hotspot/Coldspot detection
- Interactive data exploration

### ⏱️ Temporal Analysis
- Daily enrollment trends
- Day-of-week patterns
- Trend direction analysis

### 🤖 AI Insights (LangChain + Gemini)
- Natural language queries about the data
- Auto-generated key findings
- Policy recommendations

### 🔮 Forecasting
- 30-day enrollment predictions
- At-risk district identification
- Confidence intervals

## 🛠️ Tech Stack

### Backend
- **FastAPI** - High-performance async API
- **Pandas** - Data processing
- **LangChain + Google Gemini** - AI-powered insights
- **Prophet** (optional) - Time series forecasting

### Frontend
- **Next.js 15** - React framework with App Router
- **TypeScript** - Type safety
- **Tailwind CSS** - Styling
- **Recharts** - Data visualization
- **React Query** - Server state management

## 📦 Installation

### Prerequisites
- Python 3.11+
- Node.js 18+
- npm or yarn

### Backend Setup

```bash
# Navigate to backend
cd backend

# Create virtual environment (or use existing one)
python -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# Copy environment file
cp .env.example .env

# Add your Google API key (optional, for AI features)
# Edit .env and add: GOOGLE_API_KEY=your_key_here

# Start the server
uvicorn app.main:app --reload --port 8000
```

### Frontend Setup

```bash
# Navigate to frontend
cd frontend

# Install dependencies
npm install

# Start development server
npm run dev
```

### Access the Application

- **Frontend**: http://localhost:3000
- **Backend API**: http://localhost:8000
- **API Docs**: http://localhost:8000/docs

## 📁 Project Structure

```
aadhaar-societal-analysis/
├── backend/
│   ├── app/
│   │   ├── main.py              # FastAPI application
│   │   ├── config.py            # Configuration
│   │   ├── routers/             # API endpoints
│   │   │   ├── dashboard.py
│   │   │   ├── analytics.py
│   │   │   ├── geographic.py
│   │   │   ├── temporal.py
│   │   │   ├── ai_insights.py
│   │   │   └── forecasting.py
│   │   ├── services/            # Business logic
│   │   │   ├── data_loader.py
│   │   │   ├── analytics_service.py
│   │   │   ├── geographic_service.py
│   │   │   ├── temporal_service.py
│   │   │   ├── ai_service.py
│   │   │   └── forecast_service.py
│   │   └── models/              # Pydantic schemas
│   └── requirements.txt
│
├── frontend/
│   ├── src/
│   │   ├── app/                 # Next.js pages
│   │   │   ├── page.tsx         # Dashboard
│   │   │   ├── analytics/
│   │   │   ├── geographic/
│   │   │   ├── temporal/
│   │   │   ├── insights/
│   │   │   └── forecast/
│   │   ├── components/          # React components
│   │   │   ├── ui/
│   │   │   ├── charts/
│   │   │   └── layout/
│   │   ├── lib/                 # API client & utilities
│   │   └── types/               # TypeScript types
│   └── package.json
│
└── dataset/                     # CSV data files
    ├── api_data_aadhar_biometric/
    ├── api_data_aadhar_demographic/
    └── api_data_aadhar_enrolment/
```

## 📊 API Endpoints

| Endpoint | Description |
|----------|-------------|
| `GET /api/dashboard/kpis` | Dashboard KPIs |
| `GET /api/dashboard/summary` | Summary statistics |
| `GET /api/analytics/digital-divide` | Urban-rural gap analysis |
| `GET /api/analytics/vulnerability-index` | Vulnerable districts |
| `GET /api/analytics/age-distribution` | Age group breakdown |
| `GET /api/geographic/state-enrollment` | State-wise data |
| `GET /api/geographic/hotspots` | Hot/cold spots |
| `GET /api/temporal/daily-trend` | Daily trends |
| `POST /api/insights/query` | Natural language query |
| `GET /api/insights/auto-generate` | Auto-generated insights |
| `GET /api/forecast/enrollment` | Enrollment forecast |
| `GET /api/forecast/at-risk` | At-risk districts |

## 🎨 Screenshots

The application features a modern dark theme with:
- Glassmorphism UI elements
- Gradient accents
- Interactive charts
- Responsive design

## 📈 Key Insights Discovered

1. **Digital Divide**: Urban areas lead enrollment by X% nationally
2. **Vulnerable Populations**: Northeast states require priority intervention
3. **Age Demographics**: Adults (18+) constitute majority of enrollments
4. **Temporal Patterns**: Weekday enrollments exceed weekends

## 🏆 Recommendations

1. Deploy mobile enrollment camps in rural areas
2. Focus on top 5 vulnerable districts
3. Implement targeted awareness campaigns
4. Increase enrollment center capacity

## 👥 Team

UIDAI Data Hackathon 2026 Entry

## 📄 License

MIT License

---

*Built with ❤️ for Digital India*
