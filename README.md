# 🌱 Soil Suitability & Crop Recommendation System

A comprehensive AI-powered application that analyzes soil data (NPK and pH levels) and provides intelligent crop suitability recommendations with farmer-friendly fertilizer guidance.

## 📖 Overview

The **Soil Suitability & Crop Recommendation System** is designed to help farmers make data-driven decisions about crop selection and fertilizer application. Using strict domain logic and intelligent algorithms, it:

1. **Parses Soil Data** - Ingests CSV files with NPK (Nitrogen, Phosphorus, Potassium) and pH levels
2. **Calculates Suitability Scores** - Uses a hard-coded logic engine to determine crop suitability (0-100%)
3. **Generates AI Insights** - Provides non-technical, farmer-friendly explanations
4. **Visualizes Results** - Color-coded dashboard for easy interpretation

### Target Crops Supported
- 🍅 **Tomato** (pH: 6.0-7.0, Key: Potassium)
- 🌾 **Wheat** (pH: 6.0-7.5, Key: Nitrogen)
- 🍚 **Rice** (pH: 5.0-6.5, Key: Phosphorus)
- 🌽 **Maize** (pH: 5.8-7.0, Key: Nitrogen)

---

## ✨ Features

### Core Functionality
- ✅ **CSV File Upload** - Support for standardized soil data format
- ✅ **Real-time Analysis** - Instant soil suitability scoring
- ✅ **Multiple Crop Support** - Analysis for Tomato, Wheat, Rice, Maize
- ✅ **Nutrient Deficiency Detection** - Identifies missing nutrients
- ✅ **Fertilizer Recommendations** - Specific, actionable fertilizer plans
- ✅ **AI-Generated Explanations** - Easy-to-understand insights for non-technical users

### User Interface
- ✅ **Modern Web Dashboard** - Built with Streamlit
- ✅ **Color-Coded Results** - Optimal (Green), Deficient (Yellow), Critical (Red)
- ✅ **Interactive Cards** - Expandable detail sections
- ✅ **Summary Statistics** - Overview metrics and trends
- ✅ **JSON Export** - Download analysis results

### Data Handling
- ✅ **Input Validation** - Comprehensive CSV validation
- ✅ **Error Handling** - User-friendly error messages
- ✅ **Batch Processing** - Analyze multiple soil samples
- ✅ **Metadata Tracking** - Detailed deficiency analysis

---

## 🎯 Domain Logic

### Universal Nutrient Thresholds (All Crops)

| Nutrient | Deficiency Threshold | Required Action |
|----------|---------------------|-----------------|
| **Nitrogen (N)** | < 20 mg/kg | Apply Urea Fertilizer |
| **Phosphorus (P)** | < 15 mg/kg | Apply DAP (Diammonium Phosphate) |
| **Potassium (K)** | < 150 mg/kg | Apply MOP (Muriate of Potash) |

### Crop-Specific Ideal Ranges & Key Nutrients

| Crop | Ideal pH Range | Key Nutrient | Key Threshold |
|------|----------------|--------------|---------------|
| **TOMATO** | 6.0 – 7.0 | Potassium (K) | < 200 mg/kg |
| **WHEAT** | 6.0 – 7.5 | Nitrogen (N) | < 30 mg/kg |
| **RICE** | 5.0 – 6.5 | Phosphorus (P) | < 25 mg/kg |
| **MAIZE** | 5.8 – 7.0 | Nitrogen (N) | < 35 mg/kg |

### Health Status Classification

| Score Range | Status | Color | Recommendation |
|-------------|--------|-------|-----------------|
| ≥ 90% | **Optimal** | 🟢 Green | No intervention needed |
| 75-89% | **Deficient** | 🟡 Yellow | Targeted fertilizer application |
| < 75% | **Critical** | 🔴 Red | Immediate intervention required |

---


## 💻 Usage

### Running the Application

```bash
streamlit run app.py
```

The application will start on `http://localhost:8501` by default.

### Basic Workflow

1. **Open the Dashboard**
   - Navigate to the application URL in your browser
   - You'll see the Soil Suitability Dashboard

2. **Select a Crop**
   - Choose from: Tomato, Wheat, Rice, or Maize
   - The crop specifications will be displayed

3. **Upload CSV File**
   - Click "Upload Soil Data (.csv)"
   - Select a CSV file with required headers:
     - `soil_id` - Unique identifier
     - `nitrogen` - Nitrogen level (mg/kg)
     - `phosphorus` - Phosphorus level (mg/kg)
     - `potassium` - Potassium level (mg/kg)
     - `ph_level` - pH level (0-14 scale)

4. **Process & Analyze**
   - Click "Process & Analyze"
   - The system will calculate scores and generate recommendations

5. **Review Results**
   - Color-coded soil cards with health status
   - Expandable sections for detailed analysis
   - Fertilizer recommendations
   - AI-generated explanations

6. **Export Data**
   - Download JSON results
   - Download sample CSV for reference

---

## 📁 Project Structure

```
soil-crop-recommendation/
├── app.py                           # Main Streamlit application
├── requirements.txt                 # Python dependencies
├── requirements-dev.txt             # Development dependencies
├── README.md                        # Project documentation
├── .gitignore                       # Git ignore rules
├── .streamlit/
│   └── config.toml                  # Streamlit configuration
├── data/
│   ├── sample_soil_data.csv         # Sample dataset
│   ├── comprehensive_soil_data.csv  # Complete test dataset
│   ├── tomato_soil_data.csv         # Tomato-specific data
│   ├── wheat_soil_data.csv          # Wheat-specific data
│   ├── rice_soil_data.csv           # Rice-specific data
│   ├── maize_soil_data.csv          # Maize-specific data
│   ├── edge_cases_test_data.csv     # Edge case testing
│   ├── validation_test_data.csv     # Validation testing
│   ├── performance_test_data.csv    # Performance testing
│   ├── real_world_scenario_data.csv # Real-world farm data
│   └── mixed_crops_test_data.csv    # Multi-crop testing
├── docs/
│   ├── API_SCHEMA.md                # JSON schema documentation
│   ├── DOMAIN_LOGIC.md              # Detailed domain logic
│   └── TEST_CASES.md                # Test case documentation
├── tests/
│   ��── test_scoring.py              # Unit tests for scoring
│   ├── test_csv_parsing.py          # CSV parsing tests
│   └── test_ai_explanations.py      # AI explanation tests
└── scripts/
    └── generate_sample_data.py      # Sample data generation script
```

---

## 📋 API Schema

### Input CSV Format

```csv
soil_id,nitrogen,phosphorus,potassium,ph_level
SOIL_001,25,20,180,6.5
SOIL_002,12,18,160,6.2
```

### Output JSON Schema (Mandatory)

```json
{
  "soil_id": "SOIL_001",
  "target_crop": "TOMATO",
  "health_metrics": {
    "overall_health": "Optimal",
    "critical_deficiencies": []
  },
  "recommendation": {
    "fertilizer_plan": "No fertilizer application needed.",
    "suitability_score": 100.0
  },
  "ai_explanation": "✅ Excellent news! Your soil has optimal nutrient levels...",
  "_metadata": {
    "deficiency_details": [],
    "nitrogen_mg_kg": 25,
    "phosphorus_mg_kg": 20,
    "potassium_mg_kg": 180,
    "ph_level": 6.5
  }
}
```

### Output Field Descriptions

| Field | Type | Description |
|-------|------|-------------|
| `soil_id` | String | Unique identifier for soil sample |
| `target_crop` | String | Selected crop for analysis |
| `overall_health` | String | "Optimal", "Deficient", or "Critical" |
| `critical_deficiencies` | Array | List of nutrient deficiencies found |
| `fertilizer_plan` | String | Actionable fertilizer recommendations |
| `suitability_score` | Float | Score 0-100% |
| `ai_explanation` | String | Farmer-friendly explanation |

---

## 📊 Test Data

### Sample CSV Files Available

1. **`sample_soil_data.csv`** - Basic 5-sample dataset
2. **`comprehensive_soil_data.csv`** - 20 diverse samples
3. **`tomato_soil_data.csv`** - Tomato-specific (15 samples: 5 Optimal, 5 Deficient, 5 Critical)
4. **`wheat_soil_data.csv`** - Wheat-specific (15 samples)
5. **`rice_soil_data.csv`** - Rice-specific (15 samples)
6. **`maize_soil_data.csv`** - Maize-specific (15 samples)
7. **`edge_cases_test_data.csv`** - Boundary condition testing
8. **`validation_test_data.csv`** - Data validation scenarios
9. **`performance_test_data.csv`** - 30-sample performance test
10. **`real_world_scenario_data.csv`** - Realistic farm data

### Quick Test

```bash
# 1. Run the app
streamlit run app.py

# 2. In the browser:
# - Select: TOMATO
# - Upload: tomato_soil_data.csv
# - Click: Process & Analyze
```

---

### Sample Analysis

**Input:**
```csv
soil_id,nitrogen,phosphorus,potassium,ph_level
SOIL_001,25,20,180,6.5
```

**Output (for TOMATO):**
```json
{
  "soil_id": "SOIL_001",
  "target_crop": "TOMATO",
  "health_metrics": {
    "overall_health": "Optimal",
    "critical_deficiencies": []
  },
  "recommendation": {
    "fertilizer_plan": "No fertilizer application needed.",
    "suitability_score": 100.0
  },
  "ai_explanation": "✅ Excellent news! Your soil has optimal nutrient levels for growing tomato..."
}
```

---


### Manual Testing

```bash
# Test with Tomato dataset
streamlit run app.py
# Upload: data/tomato_soil_data.csv
# Select: TOMATO

# Test with edge cases
# Upload: data/edge_cases_test_data.csv
# Select: WHEAT
```

---

## 📈 Performance Considerations

- **Single Soil Sample:** < 100ms
- **Batch Processing (30 samples):** < 500ms
- **CSV Parsing:** < 200ms
- **UI Rendering:** < 1000ms total

---

## 🛠️ Configuration

### Streamlit Configuration (`.streamlit/config.toml`)

```toml
[theme]
primaryColor = "#22657a"
backgroundColor = "#ffffff"
secondaryBackgroundColor = "#f8fafb"
textColor = "#333333"
font = "sans serif"

[client]
showErrorDetails = true

[logger]
level = "info"
```

### Environment Variables (Optional)

Create a `.env` file:
```env
STREAMLIT_SERVER_PORT=8501
STREAMLIT_SERVER_HEADLESS=true
```

---

#### 1. **CSV File Not Found**
```bash
# Ensure CSV is in the correct directory
# Headers must match exactly:
soil_id, nitrogen, phosphorus, potassium, ph_level
```
#### 2. **Invalid CSV Format**
- Ensure headers are lowercase: `soil_id, nitrogen, phosphorus, potassium, ph_level`
- Check for extra spaces or special characters
- Verify numeric values are properly formatted

---

## 📚 Documentation

- **[API Schema](./docs/API_SCHEMA.md)** - Detailed JSON schema documentation
- **[Domain Logic](./docs/DOMAIN_LOGIC.md)** - In-depth explanation of scoring algorithm
- **[Test Cases](./docs/TEST_CASES.md)** - Comprehensive test case documentation

---

## 🚀 Deployment

### Local Deployment
```bash
streamlit run app.py
```

### Streamlit Cloud Deployment
```bash
# 1. Push to GitHub
git push origin main

# 2. Go to https://share.streamlit.io
# 3. Deploy: main / app.py
```

### Docker Deployment

**Dockerfile:**
```dockerfile
FROM python:3.9-slim
WORKDIR /app
COPY requirements.txt .
RUN pip install -r requirements.txt
COPY app.py .
EXPOSE 8501
CMD ["streamlit", "run", "app.py"]
```

**Build and Run:**
```bash
docker build -t soil-recommendation .
docker run -p 8501:8501 soil-recommendation
```

---

## 📝 CSV Format Guide

### Required Headers (Case-Sensitive)
```
soil_id,nitrogen,phosphorus,potassium,ph_level
```

### Valid Values
- **soil_id:** Any string (e.g., SOIL_001, FARM_A_01)
- **nitrogen:** Float 0-1000 (mg/kg)
- **phosphorus:** Float 0-1000 (mg/kg)
- **potassium:** Float 0-1000 (mg/kg)
- **ph_level:** Float 0-14

### Example Data
```csv
soil_id,nitrogen,phosphorus,potassium,ph_level
SOIL_001,25,20,180,6.5
SOIL_002,12,18,160,6.2
SOIL_003,35,22,220,6.8
```

---

### Code Standards
- Use **Black** for code formatting
- Follow **PEP 8** guidelines
- Add unit tests for new features
- Update documentation

---

## 📄 License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

---

## 👥 Authors

**Developer:** qubit  
**Project:** Soil Suitability & Crop Recommendation System  
**Created:** 2026

---



## 🔗 References

- [Streamlit Documentation](https://docs.streamlit.io/)
- [Pandas Documentation](https://pandas.pydata.org/docs/)
- [Python JSON Schema](https://python-jsonschema.readthedocs.io/)

---

## 🎯 Roadmap

- [ ] Machine learning-based crop recommendation
- [ ] Multi-language support (Hindi, Spanish, Chinese)
- [ ] Mobile app (React Native)
- [ ] Real-time weather integration
- [ ] Crop rotation suggestions
- [ ] Cost analysis module
- [ ] Historical trend analysis
- [ ] Integration with IoT soil sensors

--

deployment on vercel - https://agripulse-beryl.vercel.app/