# 🔍 How the System Detects Legal vs Illegal Construction

## Overview

The system uses a **Risk Scoring Algorithm** to determine if a construction is Legal, Illegal, or Requires Inspection.

---

## 📊 Risk Scoring System

Each construction gets a **Risk Score (0-100)**:

| Risk Score | Status | Color |
|------------|--------|-------|
| **70-100** | 🔴 ILLEGAL | Red |
| **30-69** | 🟡 REQUIRES INSPECTION | Yellow |
| **0-29** | 🟢 LEGAL | Green |

---

## ⚖️ How Risk Score is Calculated

The system checks **4 factors**:

### 1. 🚫 Prohibited Zone Check (Critical - 100 points)
If construction is in these zones → **IMMEDIATELY ILLEGAL**:
```
- protected_area
- forest_reserve  
- national_park
- wildlife_sanctuary
- heritage_site
- floodplain
- coastal_regulation_zone
- airport_security_zone
- military_area
- railway_buffer
```

### 2. 🏗️ Encroachment Check (50 points)
If building overlaps restricted land → **IMMEDIATELY ILLEGAL**

### 3. 📐 Zoning Violation (30 points)
If construction is in wrong zone type → Add 30 points

### 4. 📏 Irregular Shape (20 points)  
If building shape is unusual → Add 20 points

---

## 💻 Code Example - Step by Step

### Step 1: Receive Construction Data
```
python
# From KML file or Satellite AI detection
construction = {
    'name': 'Building A',
    'coordinates': '80.1234,13.0827',  # longitude, latitude (Chennai)
    'description': 'Residential building'
}
```

### Step 2: Check Zone Type
```
python
# GIS Service checks if location is in prohibited zone
zone_type = gis_service.get_zone_for_point(lat, lng)
# Returns: 'residential', 'commercial', 'protected_area', etc.
```

### Step 3: Calculate Risk Score

```
python
def analyze_single_object(obj, gis_service):
    risk_score = 0
    risk_factors = []
    
    # 1. Check prohibited zones
    if zone_type in prohibited_zones:
        risk_score = 100  # IMMEDIATE ILLEGAL
        risk_factors.append(f"Construction in PROHIBITED zone: {zone_type}")
    
    # 2. Check encroachment
    is_encroachment, reason = gis_service.check_restricted_overlap(coords)
    if is_encroachment:
        risk_score = 100  # IMMEDIATE ILLEGAL
        risk_factors.append(reason)
    
    # 3. Check zoning violation
    if zone_type not in ['residential', 'commercial']:
        risk_score += 30
        risk_factors.append(f"Non-standard zone usage")
    
    # 4. Check irregular shape
    if building_shape_is_irregular:
        risk_score += 20
        risk_factors.append("Irregular shape suggests informal construction")
    
    # Cap at 100
    risk_score = min(risk_score, 100)
    
    return risk_score
```

### Step 4: Determine Status

```
python
if risk_score >= 70:
    status = 'illegal'        # 🔴 RED
elif risk_score >= 30:
    status = 'requires_inspection'  # 🟡 YELLOW
else:
    status = 'legal'          # 🟢 GREEN
```

---

## 📋 Real Example

### Example 1: Building in Forest Reserve
```
Input: Building at coordinates in "forest_reserve" zone

Calculation:
- Prohibited zone check: FOUND → risk_score = 100

Result: 🔴 ILLEGAL (Risk Score: 100)
```

### Example 2: Regular Residential Building
```
Input: Building in "residential" zone, normal shape

Calculation:
- Prohibited zone: Not found → 0
- Encroachment: None → 0
- Zoning: residential (allowed) → 0
- Shape: normal → 0

Result: 🟢 LEGAL (Risk Score: 0)
```

### Example 3: Building in Agricultural Zone
```
Input: Building in "agricultural" zone

Calculation:
- Prohibited zone: Not found → 0
- Encroachment: None → 0
- Zoning: agricultural (not residential/commercial) → +30
- Shape: normal → 0

Result: 🟡 REQUIRES INSPECTION (Risk Score: 30)
```

---

## 🔧 Current Limitations (For Your Project)

### What the System CAN Detect:
- ✅ Buildings in protected zones (forest, national parks)
- ✅ Buildings on restricted land (military, railway)
- ✅ Irregular shaped structures
- ✅ Wrong zone usage

### What the System CANNOT Detect:
- ❌ Building height violations (no 3D data)
- ❌ Real permit status (no government database)
- ❌ Building code violations (no inspection data)
- ❌ Ownership disputes (no land records)

---

## 📝 For Your Research Paper

**How to Explain the Detection Logic:**

> "The system uses a risk-based scoring algorithm. Each detected construction is analyzed against spatial zoning data. If found in a prohibited zone (forest, protected land), it's immediately flagged as illegal. Otherwise, risk points are added for zoning violations and irregular shapes. A score of 70+ indicates likely illegal construction requiring manual verification."

**Limitation to Mention:**

> "This system cannot verify actual building permits as this data is not publicly available in India. The detection is based on spatial zoning rules only."

---

## 🎯 Summary

```
LEGAL DETECTION = 
    Prohibited Zone Check
    + Encroachment Check  
    + Zoning Violation Check
    + Shape Analysis
    = Risk Score (0-100)
    
IF Score >= 70 → ILLEGAL
IF Score >= 30 → REQUIRES INSPECTION  
ELSE → LEGAL
```

This is a **rule-based system** - it follows predefined rules, not actual government data.
