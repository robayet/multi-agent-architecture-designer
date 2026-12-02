# PDF Generation Guide

## 🎯 **Yes, PDF Generation is Now Available!**

Your multi-agent system can now generate **professional PDF documents** instead of Markdown files. Here's everything you need to know:

## 📋 **Available PDF Generation Methods**

### **Method 1: WeasyPrint (Recommended)**
- **Best for**: Professional styling, complex layouts
- **Features**: Full CSS support, tables, headers, page breaks
- **Output Quality**: ⭐⭐⭐⭐⭐ Enterprise-grade

### **Method 2: ReportLab**
- **Best for**: Programmatic control, custom layouts
- **Features**: Direct PDF creation, precise positioning
- **Output Quality**: ⭐⭐⭐⭐ Good for technical documents

### **Method 3: Markdown-PDF**
- **Best for**: Simple conversion, fallback option
- **Features**: Quick and easy, basic styling
- **Output Quality**: ⭐⭐⭐ Basic but functional

## 🚀 **How to Generate PDF Documents**

### **Option 1: Use the Dedicated PDF Script**
```bash
# One-command PDF generation with optimal settings
./run_pdf.sh
```

### **Option 2: Use Command Line with Format Flag**
```bash
# Markdown output (default)
python main.py run --config config.json --format md

# PDF output
python main.py run --config config.json --format pdf

# Custom output directory
python main.py run --config config.json --format pdf --output custom_dir
```

### **Option 3: Use Gemini for Best Quality**
```bash
# Set optimal Gemini configuration
export LLM_PROVIDER=gemini
export GEMINI_API_KEY=your_key
export GEMINI_MODEL=gemini-1.5-flash-latest
export LLM_TEMPERATURE=0.3
export LLM_MAX_TOKENS=32768

# Generate PDF
python main.py run --config config.json --format pdf
```

## 📦 **Installation Requirements**

Install the PDF generation dependencies:

```bash
pip install weasyprint markdown reportlab markdown-pdf
```

**Note**: WeasyPrint requires system dependencies on some platforms:
- **macOS**: `brew install cairo pango gdk-pixbuf libffi`
- **Ubuntu/Debian**: `sudo apt-get install build-essential python3-dev python3-pip python3-setuptools python3-wheel python3-cffi libcairo2 libpango-1.0-0 libpangocairo-1.0-0 libgdk-pixbuf2.0-0 libffi-dev shared-mime-info`
- **Windows**: Usually works out of the box with pip

## 🎨 **PDF Styling Features**

### **Professional Layout**
- **Clean typography** with proper font sizing
- **Professional color scheme** (dark blue headers, clean tables)
- **Proper spacing** and margins
- **Page breaks** optimized for readability

### **Table Support**
- **Styled tables** with headers and alternating row colors
- **Bordered cells** for clarity
- **Page-break handling** to prevent table splitting

### **Header Hierarchy**
- **H1 titles**: Large, underlined with blue accent
- **H2 headings**: Medium size with blue underline
- **Consistent styling** throughout document

### **Code Formatting**
- **Syntax highlighting** background for code blocks
- **Inline code** styling with light gray background
- **Monospace fonts** for technical content

## 📊 **Quality Comparison**

| Feature | Markdown | PDF (WeasyPrint) | PDF (ReportLab) |
|---------|----------|------------------|-----------------|
| **Styling** | Basic | ⭐⭐⭐⭐⭐ Professional | ⭐⭐⭐⭐ Good |
| **Tables** | Plain text | ⭐⭐⭐⭐⭐ Formatted | ⭐⭐⭐⭐ Formatted |
| **Layout** | Simple | ⭐⭐⭐⭐⭐ Advanced | ⭐⭐⭐⭐⭐ Custom |
| **Printing** | Manual | ✅ Ready | ✅ Ready |
| **Sharing** | Text | ✅ Professional | ✅ Professional |

## 🔧 **Fallback System**

The PDF generation includes **intelligent fallback**:

1. **First tries**: WeasyPrint (best quality)
2. **If fails**: ReportLab (good alternative)
3. **If fails**: Markdown-PDF (basic fallback)
4. **If all fail**: Saves as Markdown with error message

## 📝 **Configuration Options**

### **Document Template Configuration**
Add to your `config.json`:

```json
{
  "document_template": {
    "template_name": "enterprise_architecture_template.md",
    "output_format": "pdf",
    "pdf_options": {
      "page_size": "A4",
      "margin": "2cm",
      "font_family": "Arial",
      "include_toc": true
    }
  }
}
```

### **Environment Variables**
```bash
# PDF-specific settings (future enhancement)
export PDF_PAGE_SIZE=A4
export PDF_MARGIN=2cm
export PDF_FONT_FAMILY=Arial
```

## 🎯 **Use Cases for PDF Output**

### **Business Presentations**
- Client deliverables
- Executive summaries
- Project proposals

### **Formal Documentation**
- Architecture documents
- Technical specifications
- Compliance reports

### **Professional Sharing**
- Email attachments
- Print-ready documents
- Formal reviews

## 🚨 **Troubleshooting**

### **Common Issues:**

1. **"WeasyPrint not installed"**
   ```bash
   pip install weasyprint
   # Plus system dependencies (see installation section)
   ```

2. **"ReportLab not installed"**
   ```bash
   pip install reportlab
   ```

3. **PDF generation fails**
   - System will automatically try alternative methods
   - Check console output for specific error messages
   - Document will be saved as Markdown if all methods fail

### **Performance Tips:**

- **WeasyPrint**: Best quality but slower for very large documents
- **ReportLab**: Fast and efficient for programmatic generation
- **Gemini + PDF**: Use together for highest quality results

## 📋 **Example Commands**

```bash
# Quick PDF generation
./run_pdf.sh

# Custom configuration PDF
python main.py run --config enterprise_config.json --format pdf --output reports/

# Multiple formats (generate both)
python main.py run --config config.json --format md
python main.py run --config config.json --format pdf
```

## 🎉 **Benefits of PDF Generation**

1. **Professional Appearance**: Enterprise-grade styling and layout
2. **Print Ready**: Proper page breaks and formatting
3. **Universal Compatibility**: Opens on any device
4. **Secure Sharing**: Can be password-protected if needed
5. **Smaller File Size**: Often smaller than equivalent Word documents
6. **Preserves Formatting**: No layout issues when sharing

---

**Your multi-agent system now supports both Markdown and PDF output formats!** 🎯

Use `--format pdf` to generate professional PDF documents that are perfect for business presentations, formal documentation, and client deliverables.
