# Multi-Agent LLM System - Usage Guide

## Quick Start

### 1. Basic Setup
```bash
# Clone or navigate to the project directory
cd multi-agent-llm

# Run the setup script
./setup.sh

# Or manual setup:
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
```

### 2. Configure Environment
```bash
# Copy environment template
cp .env.example .env

# Edit .env with your configurations
nano .env
```

**Required Environment Variables:**
```bash
GEMINI_API_KEY=your_gemini_api_key_here
```

**Optional Environment Variables (for advanced features):**
```bash
# SharePoint
SHAREPOINT_SITE_URL=https://yourcompany.sharepoint.com/sites/yoursite
SHAREPOINT_CLIENT_ID=your_client_id
SHAREPOINT_CLIENT_SECRET=your_client_secret

# Outlook
OUTLOOK_CLIENT_ID=your_outlook_client_id
OUTLOOK_CLIENT_SECRET=your_outlook_client_secret
OUTLOOK_TENANT_ID=your_tenant_id

# Confluence
CONFLUENCE_URL=https://yourcompany.atlassian.net
CONFLUENCE_USERNAME=your_username
CONFLUENCE_API_TOKEN=your_api_token
```

### 3. Run Example Demo
```bash
# Activate virtual environment
source venv/bin/activate

# Run example (works without API key)
python example.py
```

## Usage Scenarios

### Scenario 1: Quick Demo
```bash
python example.py
```
This runs the system in demo mode with mock data and shows all capabilities.

### Scenario 2: Sample Analysis
```bash
python main.py --sample
```
Uses built-in sample configuration with Gemini API (requires API key).

### Scenario 3: Custom Analysis
```bash
# Create custom configuration
python main.py create-config

# Edit config.json with your specific requirements
nano config.json

# Run analysis
python main.py --config config.json
```

### Scenario 4: Programmatic Usage
```python
from orchestrator import MultiAgentOrchestrator

# Initialize orchestrator
orchestrator = MultiAgentOrchestrator(gemini_api_key="your_key")

# Define configuration
config = {
    'project_context': 'My Project',
    'data_sources': [...],
    'stakeholders': [...],
    'service_criticality': 'High'
}

# Execute workflow
results = orchestrator.execute_workflow(config)
```

## Configuration Guide

### Data Source Configuration

#### Excel Files
```json
{
  "name": "customer_data",
  "type": "excel",
  "config": {
    "file_path": "data/customers.xlsx",
    "sheet_name": "Sheet1"
  },
  "enabled": true
}
```

#### SharePoint
```json
{
  "name": "sharepoint_docs",
  "type": "sharepoint",
  "config": {
    "site_url": "https://company.sharepoint.com/sites/project",
    "document_library": "Documents"
  },
  "enabled": true
}
```

#### Outlook Email
```json
{
  "name": "project_emails",
  "type": "outlook",
  "config": {
    "mailbox": "project@company.com",
    "folder": "Project",
    "date_range": "last_30_days"
  },
  "enabled": true
}
```

#### Confluence
```json
{
  "name": "confluence_pages",
  "type": "confluence",
  "config": {
    "space": "PROJECT",
    "pages": ["requirements", "architecture"]
  },
  "enabled": true
}
```

## Output and Results

### Generated Files
- `output/solution_document.md` - Main solution document
- `output/results.json` - Detailed analysis results
- `templates/` - Document templates

### Solution Document Sections
1. **Executive Summary** - High-level overview and recommendations
2. **Business Requirements** - Functional and non-functional requirements
3. **Solution Architecture** - System design and technology stack
4. **Implementation Plan** - Timeline, phases, and resources
5. **ITSM and Operations** - Service management processes
6. **Deployment Strategy** - Deployment approach and procedures

## Customization

### Adding Custom Agents
```python
from agents.base_agent import BaseAgent, AgentResponse

class CustomAgent(BaseAgent):
    def get_system_prompt(self):
        return "You are a custom agent..."
    
    def process(self, input_data):
        # Your custom processing logic
        return AgentResponse(...)

# Register custom agent
orchestrator.add_custom_agent("custom", CustomAgent())
```

### Custom Workflows
```python
from orchestrator import WorkflowStep

custom_workflow = [
    WorkflowStep(
        agent_class=DataReaderAgent,
        name="datareader",
        inputs=["data_sources"],
        outputs=["data_summary"]
    ),
    # Add more steps...
]

results = orchestrator.execute_workflow(config, custom_workflow)
```

### Custom Document Templates
1. Create template in `templates/` directory
2. Use Jinja2 syntax for variables
3. Generate document with custom template

## Troubleshooting

### Common Issues

**Import Errors:**
```bash
# Ensure virtual environment is activated
source venv/bin/activate

# Reinstall dependencies
pip install -r requirements.txt
```

**API Key Issues:**
```bash
# Check environment variable
echo $GEMINI_API_KEY

# Set in current session
export GEMINI_API_KEY=your_key_here
```

**Permission Errors:**
```bash
# Make scripts executable
chmod +x setup.sh
```

### Debug Mode
```python
import logging
logging.basicConfig(level=logging.DEBUG)
```

## Performance Tips

1. **Use specific data source filters** to reduce processing time
2. **Enable parallel processing** for independent agents
3. **Cache results** for repeated analyses
4. **Use mock mode** for testing without API calls

## Integration Examples

### CI/CD Pipeline
```yaml
# .github/workflows/analysis.yml
name: Architecture Analysis
on: [push]
jobs:
  analyze:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v2
      - name: Setup Python
        uses: actions/setup-python@v2
      - name: Install dependencies
        run: pip install -r requirements.txt
      - name: Run analysis
        run: python main.py --config project_config.json
        env:
          GEMINI_API_KEY: ${{ secrets.GEMINI_API_KEY }}
```

### Docker Deployment
```dockerfile
FROM python:3.12-slim
WORKDIR /app
COPY requirements.txt .
RUN pip install -r requirements.txt
COPY . .
CMD ["python", "main.py", "--sample"]
```

## Advanced Features

### Batch Processing
```python
configs = [config1, config2, config3]
results = []
for config in configs:
    result = orchestrator.execute_workflow(config)
    results.append(result)
```

### Real-time Monitoring
```python
# Monitor workflow execution
summary = orchestrator.get_execution_summary()
print(f"Success rate: {summary['success_rate']}")
```

### Custom Data Sources
```python
class CustomDataSource:
    def read_data(self, config):
        # Your custom data reading logic
        return data

# Register with DataReaderAgent
```

For more examples and advanced usage, check the `examples/` directory and API documentation.
