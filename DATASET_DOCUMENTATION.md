# UIDAI Aadhaar Dataset Documentation

## Overview

This document provides comprehensive information about the UIDAI Aadhaar dataset, which contains data related to Aadhaar biometric verification, demographic verification, and enrolment statistics across various states, districts, and PIN codes in India.

**Dataset Location:** `d:\UIDAI_DATA\dataset\`

**Last Updated:** January 18, 2026

---

## Dataset Structure

The dataset is organized into three main categories:

1. **Biometric Data** (`api_data_aadhar_biometric/`)
2. **Demographic Data** (`api_data_aadhar_demographic/`)
3. **Enrolment Data** (`api_data_aadhar_enrolment/`)

---

## 1. Biometric Data (`api_data_aadhar_biometric/`)

### Description

Contains biometric verification data for Aadhaar authentication, broken down by age groups across different geographical locations.

### Files

| File Name                                       | Records       | Size (KB)     | Date Range |
| ----------------------------------------------- | ------------- | ------------- | ---------- |
| `api_data_aadhar_biometric_0_500000.csv`        | 500,000       | 21,805.25     | 01-03-2025 |
| `api_data_aadhar_biometric_500000_1000000.csv`  | 500,000       | 21,576.46     | 01-03-2025 |
| `api_data_aadhar_biometric_1000000_1500000.csv` | 500,000       | 21,573.60     | 01-03-2025 |
| `api_data_aadhar_biometric_1500000_1861108.csv` | 361,108       | 15,551.83     | 01-03-2025 |
| **Total**                                       | **1,861,108** | **80,507.14** |            |

### Data Schema

| Column         | Data Type          | Description                                                |
| -------------- | ------------------ | ---------------------------------------------------------- |
| `date`         | Date (DD-MM-YYYY)  | Date of the biometric verification                         |
| `state`        | String             | State name in India                                        |
| `district`     | String             | District name within the state                             |
| `pincode`      | Integer (6 digits) | Postal Index Number (PIN) code                             |
| `bio_age_5_17` | Integer            | Number of biometric verifications for age group 5-17 years |
| `bio_age_17_`  | Integer            | Number of biometric verifications for age group 18+ years  |

### Sample Data

```csv
date,state,district,pincode,bio_age_5_17,bio_age_17_
01-03-2025,Haryana,Mahendragarh,123029,280,577
01-03-2025,Bihar,Madhepura,852121,144,369
01-03-2025,Jammu and Kashmir,Punch,185101,643,1091
01-03-2025,Bihar,Bhojpur,802158,256,980
01-03-2025,Tamil Nadu,Madurai,625514,271,815
```

### Key Statistics

- **Total Records:** 1,861,108
- **Date Range:** March 1, 2025
- **Geographic Coverage:** Multiple states and districts across India
- **Age Groups:**
  - Children/Youth (5-17 years)
  - Adults (18+ years)

---

## 2. Demographic Data (`api_data_aadhar_demographic/`)

### Description

Contains demographic verification data for Aadhaar authentication, tracking age-based verification statistics across different locations.

### Files

| File Name                                         | Records       | Size (KB)     | Date Range |
| ------------------------------------------------- | ------------- | ------------- | ---------- |
| `api_data_aadhar_demographic_0_500000.csv`        | 500,000       | 21,612.93     | 01-03-2025 |
| `api_data_aadhar_demographic_500000_1000000.csv`  | 500,000       | 21,562.50     | 01-03-2025 |
| `api_data_aadhar_demographic_1000000_1500000.csv` | 500,000       | 21,602.01     | 01-03-2025 |
| `api_data_aadhar_demographic_1500000_2000000.csv` | 500,000       | 21,582.58     | 01-03-2025 |
| `api_data_aadhar_demographic_2000000_2071700.csv` | 71,700        | 3,104.64      | 01-03-2025 |
| **Total**                                         | **2,071,700** | **89,464.66** |            |

### Data Schema

| Column          | Data Type          | Description                                                  |
| --------------- | ------------------ | ------------------------------------------------------------ |
| `date`          | Date (DD-MM-YYYY)  | Date of the demographic verification                         |
| `state`         | String             | State name in India                                          |
| `district`      | String             | District name within the state                               |
| `pincode`       | Integer (6 digits) | Postal Index Number (PIN) code                               |
| `demo_age_5_17` | Integer            | Number of demographic verifications for age group 5-17 years |
| `demo_age_17_`  | Integer            | Number of demographic verifications for age group 18+ years  |

### Sample Data

```csv
date,state,district,pincode,demo_age_5_17,demo_age_17_
01-03-2025,Uttar Pradesh,Gorakhpur,273213,49,529
01-03-2025,Andhra Pradesh,Chittoor,517132,22,375
01-03-2025,Gujarat,Rajkot,360006,65,765
01-03-2025,Andhra Pradesh,Srikakulam,532484,24,314
01-03-2025,Rajasthan,Udaipur,313801,45,785
```

### Key Statistics

- **Total Records:** 2,071,700
- **Date Range:** March 1, 2025
- **Geographic Coverage:** Comprehensive coverage across Indian states and Union Territories
- **Age Groups:**
  - Children/Youth (5-17 years)
  - Adults (18+ years)

---

## 3. Enrolment Data (`api_data_aadhar_enrolment/`)

### Description

Contains Aadhaar enrolment data showing new registrations categorized by age groups across different locations.

### Files

| File Name                                       | Records       | Size (KB)     | Date Range               |
| ----------------------------------------------- | ------------- | ------------- | ------------------------ |
| `api_data_aadhar_enrolment_0_500000.csv`        | 500,000       | 22,270.60     | 02-03-2025 to 15-03-2025 |
| `api_data_aadhar_enrolment_500000_1000000.csv`  | 500,000       | 22,267.58     | Multiple dates           |
| `api_data_aadhar_enrolment_1000000_1006029.csv` | 6,029         | 269.71        | Multiple dates           |
| **Total**                                       | **1,006,029** | **44,807.89** |                          |

### Data Schema

| Column           | Data Type          | Description                                   |
| ---------------- | ------------------ | --------------------------------------------- |
| `date`           | Date (DD-MM-YYYY)  | Date of the enrolment                         |
| `state`          | String             | State name in India                           |
| `district`       | String             | District name within the state                |
| `pincode`        | Integer (6 digits) | Postal Index Number (PIN) code                |
| `age_0_5`        | Integer            | Number of enrolments for age group 0-5 years  |
| `age_5_17`       | Integer            | Number of enrolments for age group 5-17 years |
| `age_18_greater` | Integer            | Number of enrolments for age group 18+ years  |

### Sample Data

```csv
date,state,district,pincode,age_0_5,age_5_17,age_18_greater
02-03-2025,Meghalaya,East Khasi Hills,793121,11,61,37
09-03-2025,Karnataka,Bengaluru Urban,560043,14,33,39
09-03-2025,Uttar Pradesh,Kanpur Nagar,208001,29,82,12
09-03-2025,Uttar Pradesh,Aligarh,202133,62,29,15
09-03-2025,Karnataka,Bengaluru Urban,560016,14,16,21
```

### Key Statistics

- **Total Records:** 1,006,029
- **Date Range:** March 2-15, 2025 (multiple dates)
- **Geographic Coverage:** Pan-India coverage including metropolitan and rural areas
- **Age Groups:**
  - Infants/Toddlers (0-5 years)
  - Children/Youth (5-17 years)
  - Adults (18+ years)

---

## Overall Dataset Summary

### Total Dataset Statistics

| Metric                  | Value                                   |
| ----------------------- | --------------------------------------- |
| **Total Files**         | 12 CSV files                            |
| **Total Records**       | 4,938,837 records                       |
| **Total Size**          | ~214.78 MB (214,779.69 KB)              |
| **Date Coverage**       | March 1-15, 2025                        |
| **Geographic Coverage** | All Indian states and Union Territories |

### Record Distribution

```
Biometric Data:     1,861,108 records (37.7%)
Demographic Data:   2,071,700 records (41.9%)
Enrolment Data:     1,006,029 records (20.4%)
```

---

## Data Characteristics

### Geographic Coverage

The dataset includes data from the following states and Union Territories:

- **Northern States:** Uttar Pradesh, Bihar, Haryana, Punjab, Rajasthan, Delhi, Himachal Pradesh, Uttarakhand, Jammu and Kashmir
- **Southern States:** Karnataka, Tamil Nadu, Andhra Pradesh, Telangana, Kerala
- **Eastern States:** West Bengal, Odisha, Assam, Jharkhand, Tripura
- **Western States:** Maharashtra, Gujarat, Goa
- **Northeastern States:** Meghalaya, Arunachal Pradesh, Assam, Tripura
- **Central States:** Madhya Pradesh

### Time Period

- **Primary Date:** March 1, 2025 (Biometric and Demographic data)
- **Extended Period:** March 2-15, 2025 (Enrolment data)

### Data Granularity

- **Geographic Level:** PIN code level (6-digit postal codes)
- **Administrative Levels:** State → District → PIN code
- **Temporal Granularity:** Daily data

---

## Data Quality Observations

### Completeness

- All files contain header rows with properly defined column names
- Data appears to be complete with no apparent missing values in the samples reviewed
- Consistent formatting across all files

### Format Consistency

- Date format: DD-MM-YYYY (e.g., 01-03-2025)
- Numeric fields: Integer values for all count fields
- Geographic identifiers: Consistent naming conventions for states and districts

### Data Structure

- **Biometric & Demographic:** 6 columns each
- **Enrolment:** 7 columns (includes additional age group 0-5)
- All datasets share common geographic dimensions (date, state, district, pincode)

---

## Use Cases

This dataset can be used for:

1. **Geographic Analysis**
   - State-wise and district-wise Aadhaar adoption patterns
   - Urban vs. rural enrolment trends (based on PIN codes)
   - Regional disparities in authentication usage

2. **Demographic Analysis**
   - Age-group specific trends in Aadhaar usage
   - Youth vs. adult authentication patterns
   - Enrolment patterns across different age groups

3. **Temporal Analysis**
   - Daily trends in authentication and enrolment
   - Time-series analysis of Aadhaar adoption
   - Growth patterns over the March 2025 period

4. **Comparative Analysis**
   - Biometric vs. demographic verification preferences
   - State-wise comparison of authentication methods
   - District-level performance metrics

5. **Policy and Planning**
   - Infrastructure planning based on usage patterns
   - Resource allocation for Aadhaar centers
   - Digital inclusion initiatives

---

## Data Dictionary Summary

### Common Fields Across All Datasets

| Field      | Type    | Format     | Description             |
| ---------- | ------- | ---------- | ----------------------- |
| `date`     | Date    | DD-MM-YYYY | Transaction/record date |
| `state`    | String  | Text       | Indian state or UT name |
| `district` | String  | Text       | District name           |
| `pincode`  | Integer | 6 digits   | Postal code             |

### Dataset-Specific Fields

#### Biometric Data

- `bio_age_5_17`: Count of biometric verifications (age 5-17)
- `bio_age_17_`: Count of biometric verifications (age 18+)

#### Demographic Data

- `demo_age_5_17`: Count of demographic verifications (age 5-17)
- `demo_age_17_`: Count of demographic verifications (age 18+)

#### Enrolment Data

- `age_0_5`: Count of enrolments (age 0-5)
- `age_5_17`: Count of enrolments (age 5-17)
- `age_18_greater`: Count of enrolments (age 18+)

---

## File Naming Convention

All files follow a consistent naming pattern:

```
api_data_aadhar_{category}_{start_record}_{end_record}.csv
```

Where:

- `{category}`: biometric, demographic, or enrolment
- `{start_record}`: Starting record number (0-indexed)
- `{end_record}`: Ending record number

Example: `api_data_aadhar_biometric_0_500000.csv` contains biometric records 0 through 500,000.

---

## Technical Specifications

### File Format

- **Format:** CSV (Comma-Separated Values)
- **Encoding:** UTF-8 (assumed)
- **Line Terminator:** Standard CSV line breaks
- **Delimiter:** Comma (`,`)
- **Header Row:** Yes (first row contains column names)

### Data Types

- **Dates:** String format (DD-MM-YYYY)
- **Geographic Names:** String (UTF-8 text)
- **Numeric Counts:** Integer values
- **PIN Codes:** 6-digit integers

---

## Notes and Considerations

1. **Data Privacy:** This dataset contains aggregated statistics and does not include personally identifiable information (PII).

2. **Age Group Definitions:**
   - **0-5 years:** Infants and young children (only in enrolment data)
   - **5-17 years:** School-age children and teenagers
   - **18+ years:** Adults

3. **Record Counts:** The record counts exclude the header row in each file.

4. **File Splits:** Large datasets are split into multiple files for manageability, with each file containing approximately 500,000 records (except the last file in each category).

5. **Date Coverage Variation:**
   - Biometric and Demographic data primarily covers March 1, 2025
   - Enrolment data spans March 2-15, 2025

6. **Geographic Scope:** The dataset provides comprehensive coverage of India's geographic hierarchy from state level down to PIN code level.

---

## Contact and Support

For questions or issues related to this dataset, please refer to the UIDAI (Unique Identification Authority of India) official channels.

---

**Document Version:** 1.0  
**Generated:** January 18, 2026  
**Data Period:** March 2025
