# Configuration Guide - Multi-Agent LLM System

This guide explains how to configure the Multi-Agent LLM System with comprehensive examples for all supported data sources.

## 📋 Configuration Overview

The system uses JSON configuration files to define:
- **Data Sources**: Where to read information from
- **Project Context**: Business objectives and constraints
- **Processing Options**: System behavior settings
- **Output Configuration**: Where results are saved

## 🔧 Data Source Types

### 1. Excel Files (`type: "excel"`)

Process Excel spreadsheets with customer data, financial reports, or analytical data.

```json
{
  "name": "customer_data",
  "type": "excel",
  "config": {
    "file_path": "sample_data/customers.xlsx",
    "sheet_name": "customers"
  },
  "enabled": true,
  "description": "Customer database with demographics and purchase history"
}
```

**Configuration Options:**
- `file_path`: Path to Excel file
- `sheet_name`: Specific sheet name or index (default: 0)

### 2. PDF Documents (`type: "pdf"`)

Extract text content from PDF documents like requirements, specifications, or reports.

#### Single PDF File
```json
{
  "name": "requirements_pdf",
  "type": "pdf",
  "config": {
    "file_path": "sample_data/project_requirements.pdf"
  },
  "enabled": true,
  "description": "Project requirements document in PDF format"
}
```

#### Directory Scanning
```json
{
  "name": "architecture_docs",
  "type": "pdf",
  "config": {
    "directory": "input_data/architecture"
  },
  "enabled": true,
  "description": "Architecture and design documents"
}
```

#### Auto-Discovery
```json
{
  "name": "auto_discover_pdfs",
  "type": "pdf",
  "config": {},
  "enabled": true,
  "description": "Auto-discover all PDF files in sample_data and input_data directories"
}
```

**Configuration Options:**
- `file_path`: Specific PDF file path
- `directory`: Directory to scan for PDFs
- Empty config: Auto-discover in default directories

### 3. Local Text Files (`type: "local_files"`)

Read text files, markdown documents, meeting notes, or configuration files.

```json
{
  "name": "meeting_minutes",
  "type": "local_files",
  "config": {
    "directory": "input_data/meetings",
    "file_patterns": ["*.md", "*.txt"],
    "encoding": "utf-8"
  },
  "enabled": true,
  "description": "Meeting minutes and discussion notes"
}
```

**Configuration Options:**
- `directory`: Directory to scan
- `file_patterns`: File extensions to include (e.g., `["*.txt", "*.md"]`)
- `encoding`: Text encoding (default: "utf-8")

### 4. SharePoint (`type: "sharepoint"`)

Access documents and lists stored in SharePoint sites.

```json
{
  "name": "sharepoint_docs",
  "type": "sharepoint",
  "config": {
    "site_url": "https://company.sharepoint.com/sites/project",
    "document_library": "Documents",
    "folder_path": "/Project Documents/Requirements"
  },
  "enabled": false,
  "description": "Project documentation stored in SharePoint"
}
```

**Configuration Options:**
- `site_url`: SharePoint site URL
- `document_library`: Document library name
- `folder_path`: Specific folder path (optional)

### 5. Outlook Email (`type: "outlook"`)

Process emails from specific mailboxes or folders.

```json
{
  "name": "stakeholder_emails",
  "type": "outlook",
  "config": {
    "mailbox": "project@company.com",
    "folder": "Project Communications",
    "date_range": "last_30_days",
    "include_attachments": true
  },
  "enabled": false,
  "description": "Email communications from project stakeholders"
}
```

**Configuration Options:**
- `mailbox`: Email address or mailbox name
- `folder`: Specific folder name (optional)
- `date_range`: Time range for emails (e.g., "last_30_days")
- `search_query`: Search criteria (optional)
- `include_attachments`: Whether to process attachments

### 6. Confluence (`type: "confluence"`)

Read wiki pages and documentation from Confluence.

```json
{
  "name": "project_confluence",
  "type": "confluence",
  "config": {
    "space": "PROJECT",
    "pages": ["requirements", "architecture", "user-stories"],
    "headless": false,
    "webdriver_path": "webdriver/msedgedriver"
  },
  "enabled": false,
  "description": "Project documentation in Confluence wiki"
}
```

**Configuration Options:**
- `space`: Confluence space key
- `pages`: List of page titles to read
- `headless`: Run browser in headless mode (default: false)
- `webdriver_path`: Path to WebDriver executable

## 🎯 Project Configuration

### Project Context
Define the business context and objectives:

```json
{
  "project_context": "Customer Management System Modernization",
  "business_objectives": [
    "Improve customer experience",
    "Reduce operational costs",
    "Enhance data security",
    "Increase system performance"
  ]
}
```

### Stakeholders
List all project stakeholders:

```json
{
  "stakeholders": [
    "Business Users",
    "IT Operations",
    "Security Team",
    "System Architects",
    "Database Administrators"
  ]
}
```

### Constraints and Success Metrics
Define project limitations and success criteria:

```json
{
  "constraints": [
    "Budget limit: $2M",
    "Timeline: 12 months",
    "Zero downtime requirement",
    "GDPR compliance mandatory"
  ],
  "success_metrics": [
    "Customer satisfaction score > 4.5",
    "System response time < 2 seconds",
    "99.9% uptime",
    "50% reduction in support tickets"
  ]
}
```

## ⚙️ Processing Options

Configure system behavior:

```json
{
  "processing_options": {
    "parallel_processing": true,
    "cache_results": true,
    "detailed_logging": true,
    "generate_visualizations": false
  }
}
```

## 📂 Directory Structure

Organize your data sources in the following structure:

```
project/
├── sample_data/           # Sample and demo data
│   ├── *.xlsx            # Excel files
│   ├── *.pdf             # PDF documents
│   ├── *.txt, *.md       # Text files
│
├── input_data/            # User input data
│   ├── meetings/          # Meeting minutes
│   ├── vendors/           # Vendor documentation
│   ├── compliance/        # Compliance documents
│   └── architecture/      # Architecture documents
│
├── output/                # Generated results
│   ├── *.md              # Solution documents
│   └── *.json            # Raw analysis results
│
└── config.json           # Main configuration file
```

## 🚀 Usage Examples

### Quick Start
```bash
# Use sample configuration
python main.py run --sample

# Use custom configuration
python main.py run --config sample_config.json
```

### Custom Configuration
```bash
# Create new configuration
python main.py create-config

# Validate configuration
python main.py validate-config config.json
```

## 🔍 Testing

Test specific data source types:

```bash
# Test PDF reading capability
python test_pdf_reading.py

# Test complete system
python example.py
```

## 💡 Best Practices

1. **Start Small**: Begin with a few enabled data sources
2. **Use Descriptions**: Add meaningful descriptions to each data source
3. **Organize Files**: Keep data sources organized in appropriate directories
4. **Test Incrementally**: Enable one data source type at a time
5. **Monitor Performance**: Use detailed logging for troubleshooting
6. **Security**: Keep sensitive credentials in environment variables

## 🛠️ Troubleshooting

### Common Issues

**PDF Reading Problems:**
- Install required libraries: `pip install PyPDF2 pdfplumber`
- Check file permissions and paths
- Verify PDF files are not password-protected

**Configuration Errors:**
- Validate JSON syntax
- Check file paths exist
- Ensure required fields are present

**Authentication Issues:**
- Set environment variables for API keys
- Check network connectivity
- Verify credentials are valid

### Debug Mode
```bash
# Enable detailed logging
export LOG_LEVEL=DEBUG
python main.py run --config config.json
```

For more examples and advanced usage, check the [`sample_config.json`](sample_config.json) file.