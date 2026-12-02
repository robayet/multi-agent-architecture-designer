# 🚀 Confluence Integration Setup Guide

## 🎯 **Enable Confluence Data Scraping with SSO Authentication**

This guide will help you configure Confluence integration to scrape AWS Landing Zone documentation and contribute to your enterprise architecture documents.

---

## 📋 **Prerequisites**

### ✅ **1. WebDriver Setup**
- ✅ Microsoft Edge WebDriver is installed (`msedgedriver` in project root)
- ✅ WebDriver is executable (`chmod +x msedgedriver`)

### ✅ **2. Confluence Access**
- ✅ You have access to your company's Confluence instance (`https://confluence.example.com/`)
- ✅ You have access to the "Cloud" space
- ✅ You can access the specified Confluence pages
- ✅ SSO authentication is already configured in `.env`

---

## 🔐 **Current Configuration Status**

### **✅ SSO Authentication Already Configured**
Your `.env` file already contains the proper SSO configuration:

```bash
# Confluence Configuration (Using SSO - No API key needed)
CONFLUENCE_URL=https://confluence.example.com/
CONFLUENCE_USERNAME=user@example.com
```

**No API token is needed** - the system uses SSO authentication automatically!

---

## ⚙️ **Step 2: Verify Configuration**

### **Run Configuration Verification:**
```bash
# Verify your Confluence SSO setup
./setup_confluence.sh
```

This will check:
- ✅ `.env` file exists with proper configuration
- ✅ Confluence URL and username are set
- ✅ WebDriver is present and executable
- ✅ Config.json has Confluence data source enabled

### **Expected Output:**
```
🔍 Confluence SSO Configuration Verification
===========================================
✅ msedgedriver found and executable

📋 Current Confluence Configuration from .env:
==============================================
✅ CONFLUENCE_URL: https://confluence.example.com/
✅ CONFLUENCE_USERNAME: user@example.com

✅ Confluence data source is enabled in config.json
✅ WebDriver path is correctly configured

🎯 Configuration Summary:
========================
✅ SSO Authentication: Configured (no API token needed)
✅ WebDriver: Ready (./msedgedriver)
✅ Environment: Variables loaded from .env
✅ Config: Confluence data source enabled
```

---

## 🔧 **Step 3: Test the System**

### **Test WebDriver:**
```bash
# Check if WebDriver is working
./msedgedriver --version
```

### **Test Environment Variables:**
```bash
# Check your configuration
./run_with_gemini.sh
# Look for these lines in the output:
# ✅ Confluence Configuration:
#   URL: https://yourcompany.atlassian.net
#   Username: your.email@company.com
#   WebDriver: ./msedgedriver
```

---

## 🎯 **Step 4: Run the System**

```bash
# Execute with full Confluence integration
./run_with_gemini.sh
```

---

## 📊 **Expected Results**

### **✅ Successful Confluence Integration:**
```
INFO - Attempting to access Confluence page: ARCHY-428 - Assessment AWS Landing Zone Service
INFO - Authentication required, attempting SSO login
INFO - Confluence SSO authentication successful
INFO - Successfully extracted 15420 characters from: ARCHY-428 - Assessment AWS Landing Zone Service
INFO - Successfully extracted 12890 characters from: 10-1 Account Vending Tooling
INFO - Successfully extracted 22150 characters from: 01 AWS Account Access
```

### **📈 Enhanced Document Quality:**
- **More Specific Requirements** - Confluence content provides enterprise-specific details
- **AWS Landing Zone Patterns** - Real implementation guidance included
- **Organizational Context** - Company-specific processes integrated
- **Professional Documentation** - Comprehensive enterprise-grade output

---

## 🔍 **Troubleshooting**

### **❌ "WebDriver not found"**
```bash
# Check WebDriver location and permissions
ls -la msedgedriver
# Should show: -rwxr-xr-x ... msedgedriver

# Make executable if needed
chmod +x msedgedriver
```

### **❌ "Authentication failed"**
```bash
# Verify credentials
echo $CONFLUENCE_URL
echo $CONFLUENCE_USERNAME
echo $CONFLUENCE_API_TOKEN

# Generate new API token
# Visit: https://id.atlassian.com/manage-profile/security/api-tokens
```

### **❌ "Page access denied"**
- Check if your user has access to the "Cloud" space
- Verify the page titles exist and are accessible
- Try accessing the pages manually in your browser first

### **❌ "Confluence URL not reachable"**
- Verify the URL is correct (include https://)
- Check if you're on the company network/VPN
- Test the URL in your browser

---

## 🎯 **Confluence Pages Configuration**

The system is configured to scrape these AWS Landing Zone pages:

```json
"pages": [
  "ARCHY-428 - Assessment AWS Landing Zone Service",
  "10-1 Account Vending Tooling",
  "01 AWS Account Access",
  "03-1 Account Structure",
  "03-2 Organizational Units (OUs) Structure",
  "Consumer responsibility",
  "02-1 Kick-Off Meeting: CC1 Readiness",
  "03 CIA Workflow - AWS Landing Zone"
]
```

### **To Modify Pages:**
Edit `config.json` in the confluence_pages section to add/remove pages you want to scrape.

---

## 🔄 **Authentication Methods**

The system tries authentication methods in this order:

1. **Basic Authentication** (Most Reliable)
   - Uses: `https://username:token@company.atlassian.net`
   - Success Rate: High

2. **Form-Based Login**
   - Automates login form filling
   - Success Rate: Medium

3. **API Token Headers**
   - Uses browser developer tools protocol
   - Success Rate: High (fallback method)

---

## 🎉 **Success Indicators**

When working correctly, you'll see:

- ✅ **"Confluence SSO authentication successful"**
- ✅ **Content extraction logs** with character counts
- ✅ **Enhanced PDF** with Confluence-derived content
- ✅ **No "missing SSO credentials" errors**

---

## 🚀 **Quick Start Commands**

```bash
# 1. Verify configuration (SSO is already set up)
./setup_confluence.sh

# 2. Run the system with Confluence integration
./run_with_gemini.sh

# 3. Generate enhanced document with Confluence data
# The system will automatically scrape Confluence pages and create comprehensive documentation
```

---

## 🎯 **Key Points**

### **✅ SSO Authentication**
- Your system uses SSO authentication (no API token needed)
- Credentials are loaded from `.env` file automatically
- WebDriver handles browser-based authentication

### **✅ Automatic Configuration**
- Environment variables are loaded by `main.py` using `load_dotenv()`
- No manual API token generation required
- System handles authentication flow automatically

### **✅ Ready to Use**
- All configuration is already in place
- Just run `./run_with_gemini.sh` to start
- Confluence data will be automatically scraped and integrated

**Your system is fully configured and ready to leverage Confluence SSO authentication for enterprise architecture documentation! 🎯📄✨**
