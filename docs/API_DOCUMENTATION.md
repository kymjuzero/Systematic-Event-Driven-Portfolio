# BAI Funds Financial Analytics Dashboard - API Documentation

## Overview

The BAI Funds Financial Analytics Dashboard provides a comprehensive REST API for accessing portfolio analytics, risk metrics, and performance data. This document details all available endpoints, request/response formats, and usage examples.

## Base URL

```
Production: https://financial-dashboard.bai-funds.ca/api
Development: http://localhost:5000/api
```

## Authentication

Currently, the API does not require authentication. In production environments, consider implementing:
- API key authentication
- OAuth 2.0
- JWT tokens

## Rate Limiting

API requests are rate-limited to prevent abuse:
- General endpoints: 100 requests per minute
- Upload endpoints: 10 requests per minute
- Burst allowance: 20 requests

## Response Format

All API responses follow a consistent JSON structure:

### Success Response
```json
{
  "data": {
    // Response payload
  },
  "status": "success",
  "timestamp": "2024-01-01T12:00:00Z",
  "version": "1.0.0"
}
```

### Error Response
```json
{
  "error": {
    "message": "Error description",
    "code": "ERROR_CODE",
    "details": {}
  },
  "status": "error",
  "timestamp": "2024-01-01T12:00:00Z"
}
```

## Endpoints

### System Endpoints

#### Health Check
Check the health status of the application.

**Endpoint:** `GET /health`

**Response:**
```json
{
  "status": "healthy",
  "timestamp": "2007-12-31 00:00:00",
  "version": "1.0.0"
}
```

**Status Codes:**
- `200 OK`: Service is healthy
- `503 Service Unavailable`: Service is unhealthy

---

### Portfolio Endpoints

#### Get Portfolio Overview
Retrieve high-level portfolio metrics and summary information.

**Endpoint:** `GET /portfolio/overview`

**Response:**
```json
{
  "data": {
    "total_value": "$247.2B",
    "expected_return": "6.2%",
    "risk_level": "12.5%",
    "sharpe_ratio": "0.85",
    "factor_allocation": [
      {
        "name": "Growth",
        "value": 0.35,
        "allocation": 35
      },
      {
        "name": "Real Rates",
        "value": 0.25,
        "allocation": 25
      },
      {
        "name": "Inflation",
        "value": 0.20,
        "allocation": 20
      },
      {
        "name": "Credit",
        "value": 0.20,
        "allocation": 20
      }
    ],
    "asset_performance": [
      {
        "name": "US Equity - Large Cap",
        "weight": 0.28,
        "beta": 0.045,
        "alpha": 0.015,
        "total": 0.060
      }
      // ... more assets
    ]
  }
}
```

#### Get Portfolio Metrics
Retrieve detailed portfolio calculations and metrics.

**Endpoint:** `GET /portfolio/metrics`

**Response:**
```json
{
  "data": {
    "expected_returns": {
      "total_portfolio": 0.062,
      "systematic_component": 0.046,
      "idiosyncratic_component": 0.016
    },
    "risk_metrics": {
      "portfolio_volatility": 0.125,
      "sharpe_ratio": 0.85,
      "max_drawdown": -0.082,
      "beta_to_market": 0.72
    },
    "factor_exposures": {
      "growth": 0.35,
      "real_rates": 0.25,
      "inflation": 0.20,
      "credit": 0.20
    }
  }
}
```

---

### Factor Analysis Endpoints

#### Get Factor Analysis
Retrieve factor analysis data with optional sensitivity adjustment.

**Endpoint:** `GET /factor/analysis`

**Query Parameters:**
- `sensitivity` (optional): Sensitivity multiplier (default: 1.0)

**Example:** `GET /factor/analysis?sensitivity=1.5`

**Response:**
```json
{
  "data": {
    "factor_loadings": [
      {
        "name": "US Equity - Large Cap",
        "weight": 0.28,
        "beta": 0.045,
        "alpha": 0.015,
        "total": 0.060
      }
      // ... more assets
    ],
    "factor_sensitivity": [
      {
        "name": "Growth",
        "value": 0.35,
        "allocation": 35,
        "adjusted_allocation": 52.5
      }
      // ... more factors
    ],
    "factor_returns": [
      {
        "period": "2020",
        "systematic": 0.045,
        "idiosyncratic": 0.015,
        "total": 0.060
      }
      // ... more periods
    ]
  }
}
```

#### Get Factor Loadings
Retrieve the factor loadings matrix for all assets.

**Endpoint:** `GET /factor/loadings`

**Response:**
```json
{
  "data": {
    "factor_loadings_matrix": [
      {
        "asset": "US Equity - Large Cap",
        "Growth": 0.75,
        "Real Rates": 0.23,
        "Inflation": 0.15,
        "Credit": 0.42
      }
      // ... more assets
    ],
    "factors": ["Growth", "Real Rates", "Inflation", "Credit"],
    "assets": ["US Equity - Large Cap", "Non-US Equity - Developed", ...]
  }
}
```

---

### Asset Allocation Endpoints

#### Get Asset Allocation
Retrieve detailed asset allocation breakdown and analysis.

**Endpoint:** `GET /asset/allocation`

**Response:**
```json
{
  "data": {
    "allocation_table": [
      {
        "name": "US Equity - Large Cap",
        "weight": 0.28,
        "beta": 0.045,
        "alpha": 0.015,
        "total": 0.060
      }
      // ... all assets
    ],
    "allocation_breakdown": [
      {
        "name": "US Equity - Large Cap",
        "weight": 0.28,
        "beta": 0.045,
        "alpha": 0.015,
        "total": 0.060
      }
      // ... top 8 assets
    ],
    "return_components": [
      {
        "name": "US Equity - Large Cap",
        "weight": 0.28,
        "beta": 0.045,
        "alpha": 0.015,
        "total": 0.060
      }
      // ... top 6 assets
    ]
  }
}
```

---

### Risk Management Endpoints

#### Get Risk Metrics
Retrieve comprehensive risk assessment data.

**Endpoint:** `GET /risk/metrics`

**Response:**
```json
{
  "data": {
    "risk_summary": [
      {
        "metric": "Portfolio Volatility",
        "value": "12.5%",
        "change": "+0.2%"
      },
      {
        "metric": "Sharpe Ratio",
        "value": "0.85",
        "change": "+0.05"
      },
      {
        "metric": "Max Drawdown",
        "value": "-8.2%",
        "change": "-0.3%"
      },
      {
        "metric": "Beta to Market",
        "value": "0.72",
        "change": "+0.01"
      }
    ],
    "risk_decomposition": [
      {
        "name": "US Equity - Large Cap",
        "weight": 0.28,
        "beta": 0.045,
        "alpha": 0.015,
        "total": 0.060
      }
      // ... top 8 assets
    ]
  }
}
```

---

### Performance Analysis Endpoints

#### Get Performance Attribution
Retrieve historical performance attribution analysis.

**Endpoint:** `GET /performance/attribution`

**Response:**
```json
{
  "data": {
    "performance_breakdown": [
      {
        "period": "2020",
        "systematic": 0.045,
        "idiosyncratic": 0.015,
        "total": 0.060
      },
      {
        "period": "2021",
        "systematic": 0.052,
        "idiosyncratic": 0.018,
        "total": 0.070
      }
      // ... more periods
    ],
    "rolling_performance": [
      {
        "period": "2020",
        "systematic": 0.045,
        "idiosyncratic": 0.015,
        "total": 0.060
      }
      // ... same structure as performance_breakdown
    ],
    "performance_summary": {
      "5_year_average": "6.2%",
      "systematic_component": "4.6%",
      "alpha_component": "1.6%",
      "information_ratio": "0.42"
    }
  }
}
```

---

### Data Management Endpoints

#### Upload Files
Upload financial data files for analysis.

**Endpoint:** `POST /upload`

**Content-Type:** `multipart/form-data`

**Request Body:**
- `files`: One or more files (Excel or CSV format)

**File Requirements:**
- Maximum file size: 50MB
- Supported formats: .xlsx, .xls, .csv
- Maximum files per request: 10

**Response:**
```json
{
  "data": {
    "uploaded_files": [
      {
        "name": "CMA_2024.xlsx",
        "size": 1048576,
        "type": "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
      }
    ],
    "processing_result": {
      "processed_files": [
        {
          "name": "CMA_2024.xlsx",
          "status": "Processed",
          "records": 1000,
          "date_range": "2020-2024"
        }
      ],
      "analysis_ready": true,
      "message": "Files processed successfully"
    }
  }
}
```

**Error Responses:**
- `400 Bad Request`: Invalid file format or size
- `413 Payload Too Large`: File exceeds size limit
- `422 Unprocessable Entity`: File processing failed

#### Validate Data
Validate uploaded data structure and content.

**Endpoint:** `POST /validate`

**Content-Type:** `application/json`

**Request Body:**
```json
{
  "file_data": {
    "filename": "CMA_2024.xlsx",
    "columns": ["Date", "Asset Class", "Return"],
    "row_count": 1000
  }
}
```

**Response:**
```json
{
  "data": {
    "date_range_validation": "Valid",
    "column_structure": "Valid",
    "data_completeness": "Valid"
  }
}
```

---

## Error Codes

| Code | Description |
|------|-------------|
| `INVALID_REQUEST` | Malformed request or missing parameters |
| `FILE_TOO_LARGE` | Uploaded file exceeds size limit |
| `INVALID_FILE_FORMAT` | Unsupported file format |
| `PROCESSING_ERROR` | Error during data processing |
| `VALIDATION_FAILED` | Data validation failed |
| `INTERNAL_ERROR` | Internal server error |
| `RATE_LIMIT_EXCEEDED` | Too many requests |

## HTTP Status Codes

| Status | Description |
|--------|-------------|
| `200 OK` | Request successful |
| `400 Bad Request` | Invalid request parameters |
| `401 Unauthorized` | Authentication required |
| `403 Forbidden` | Access denied |
| `404 Not Found` | Endpoint not found |
| `413 Payload Too Large` | Request body too large |
| `422 Unprocessable Entity` | Validation error |
| `429 Too Many Requests` | Rate limit exceeded |
| `500 Internal Server Error` | Server error |
| `503 Service Unavailable` | Service temporarily unavailable |

## Usage Examples

### Python Example
```python
import requests

# Get portfolio overview
response = requests.get('http://localhost:5000/api/portfolio/overview')
data = response.json()

print(f"Total Portfolio Value: {data['data']['total_value']}")
print(f"Expected Return: {data['data']['expected_return']}")

# Upload a file
files = {'files': open('CMA_2024.xlsx', 'rb')}
response = requests.post('http://localhost:5000/api/upload', files=files)
result = response.json()

print(f"Upload status: {result['data']['processing_result']['message']}")
```

### JavaScript Example
```javascript
// Get factor analysis with sensitivity
const response = await fetch('/api/factor/analysis?sensitivity=1.2');
const data = await response.json();

console.log('Factor Sensitivity:', data.data.factor_sensitivity);

// Upload files
const formData = new FormData();
formData.append('files', fileInput.files[0]);

const uploadResponse = await fetch('/api/upload', {
  method: 'POST',
  body: formData
});

const uploadResult = await uploadResponse.json();
console.log('Upload result:', uploadResult.data);
```

### cURL Examples
```bash
# Health check
curl -X GET http://localhost:5000/api/health

# Get portfolio overview
curl -X GET http://localhost:5000/api/portfolio/overview

# Upload a file
curl -X POST \
  -F "files=@CMA_2024.xlsx" \
  http://localhost:5000/api/upload

# Get factor analysis with sensitivity
curl -X GET "http://localhost:5000/api/factor/analysis?sensitivity=1.5"
```

## SDK and Libraries

### Python SDK
A Python SDK is available for easier integration:

```python
from baifunds_financial_api import BAIFundsFinancialClient

client = BAIFundsFinancialClient(base_url='http://localhost:5000/api')

# Get portfolio data
portfolio = client.portfolio.get_overview()
print(portfolio.total_value)

# Upload and process files
result = client.data.upload_files(['CMA_2024.xlsx'])
print(result.processing_status)
```

### JavaScript/TypeScript SDK
```typescript
import { BAIFundsFinancialAPI } from 'bai-funds-financial-api';

const api = new BAIFundsFinancialAPI('http://localhost:5000/api');

// Get factor analysis
const factorData = await api.factors.getAnalysis({ sensitivity: 1.2 });
console.log(factorData.factor_sensitivity);

// Upload files
const files = [document.getElementById('fileInput').files[0]];
const uploadResult = await api.data.uploadFiles(files);
console.log(uploadResult.processing_result);
```

## Webhooks

The API supports webhooks for real-time notifications:

### Webhook Events
- `data.uploaded`: Triggered when files are successfully uploaded
- `analysis.completed`: Triggered when analysis is completed
- `error.occurred`: Triggered when errors occur during processing

### Webhook Payload
```json
{
  "event": "data.uploaded",
  "timestamp": "2024-01-01T12:00:00Z",
  "data": {
    "files": ["CMA_2024.xlsx"],
    "status": "processed"
  }
}
```

## Versioning

The API uses semantic versioning. The current version is included in all responses.

- **Major version**: Breaking changes
- **Minor version**: New features, backward compatible
- **Patch version**: Bug fixes, backward compatible

Version information is available in the health check endpoint and all API responses.

## Support

For API support and questions:
- **Documentation**: This document and inline code comments
- **Issues**: GitHub repository issues
- **Contact**: BAI Funds IT Support Team

