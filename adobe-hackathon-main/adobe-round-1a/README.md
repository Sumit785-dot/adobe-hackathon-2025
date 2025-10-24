

```markdown
# Adobe Hackathon Round 1A - PDF Structure Extraction

## Overview
This solution extracts document titles and hierarchical outlines from PDF files using PyMuPDF in a lightweight Docker container. It identifies headings based on font analysis, text patterns, and structural markers to create a JSON representation of document structure.

## Features
- **Title Extraction**: Automatically detects document titles from the first page
- **Outline Generation**: Identifies headings (H1, H2, H3, H4) with page numbers
- **Font Analysis**: Uses font size and formatting to classify heading levels
- **Pattern Recognition**: Detects numbered sections, appendices, and common heading structures
- **Robust Processing**: Handles various PDF formats and layouts

## Technical Specifications
- **Model Size**: < 50MB (PyMuPDF-based, well under 200MB limit)
- **Processing Time**: ~0.5-2 seconds per document
- **Runtime**: CPU-only, no GPU required
- **Offline Ready**: No internet access needed

## Build Instructions

### Prerequisites
- Docker installed on your system
- PDF files for testing

### Build the Docker Image
```

docker build -t adobe-round1a .

```

### Verify Build
```

docker images | grep adobe-round1a

```

## Usage Instructions

### Single PDF Processing
```


# Basic usage

docker run -v \$(pwd):/data adobe-round1a python main.py /data/your-document.pdf

# Example with specific file

docker run -v \$(pwd):/data adobe-round1a python main.py /data/sample-report.pdf

```

### Expected Output Format
```

{
"title": "Document Title Here",
"outline": [
{
"level": "H1",
"text": "1. Introduction",
"page": 1
},
{
"level": "H2",
"text": "1.1 Background",
"page": 2
},
{
"level": "H3",
"text": "1.1.1 Problem Statement",
"page": 3
}
]
}

```

## File Structure
```

├── Dockerfile              \# Container definition
├── requirements.txt        \# Python dependencies
├── main.py                \# Docker entry point
├── text.py                \# Core extraction logic
├── README.md              \# This file
└── adobe-round1a.tar      \# Saved Docker image

```

## Algorithm Overview

### Title Extraction
1. Analyzes first page text blocks
2. Identifies largest font sizes in top 60% of page
3. Filters out metadata and page numbers
4. Combines fragmented title lines when appropriate

### Outline Generation
1. **Font Analysis**: Determines body text font and heading thresholds
2. **Pattern Matching**: Detects numbered sections (1., 1.1, 1.1.1)
3. **Keyword Recognition**: Identifies section headers and common headings
4. **Level Classification**: Assigns H1-H4 levels based on font size and structure
5. **Deduplication**: Removes duplicate headings and title overlaps

### Key Features
- Handles multi-page documents (processes up to 50 pages)
- Robust font size analysis with statistical thresholds
- Comprehensive heading keyword detection
- Structural pattern recognition for numbered sections
- Conservative metadata filtering

## Dependencies
- **PyMuPDF (fitz)**: PDF text extraction and analysis
- **Python 3.9**: Runtime environment
- **Standard libraries**: json, re, sys, pathlib, statistics, collections

## Performance Characteristics
- **Memory Usage**: Low (< 512MB during processing)
- **CPU Usage**: Single-threaded, efficient text processing
- **Scalability**: Suitable for batch processing multiple documents
- **Accuracy**: Optimized for structured academic and business documents

## Error Handling
- Returns empty outline for PDFs without headings
- Graceful handling of corrupted or unreadable PDFs
- Consistent JSON schema output even on errors

## Adobe Hackathon Compliance
✅ **Model Size**: Under 200MB limit  
✅ **Processing Speed**: Fast execution (< 60 seconds typical)  
✅ **Offline Operation**: No internet dependencies  
✅ **Schema Compliance**: Exact JSON format matching requirements  
✅ **Docker Ready**: Self-contained containerized solution  

---

**Submission**: Adobe India Hackathon 2025 - Round 1A  
**Challenge**: Document Structure Extraction  
**Version**: Final Production Release
```

