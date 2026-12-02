# Multi-Agent LLM System for Solution Architecture

A streamlined multi-agent system built with Python that reads data from local files, analyzes requirements, designs system architecture, and provides ITSM recommendations to produce comprehensive business solution documents.

## 🏗️ System Architecture

The system consists of four specialized agents working together:

1. **Data Reader Agent**: Extracts data from local Excel files, PDF documents, and text files
2. **Requirements Analyst Agent**: Analyzes data to extract business and technical requirements
3. **Architect Agent**: Designs system architecture and recommends technology stacks
4. **ITSM Expert Agent**: Provides IT Service Management recommendations and processes

## 🚀 Features

- **Local File Processing**: Read from Excel files, PDF documents, and text files (txt, md, csv, json)
- **Intelligent Requirements Analysis**: Extract functional/non-functional requirements and user stories
- **Architecture Design**: Generate comprehensive system architecture with technology recommendations
- **ITSM Compliance**: Apply ITIL best practices and create service management processes
- **Professional Documentation**: Generate structured business solution documents with comprehensive templates
- **Workflow Orchestration**: Coordinate agent execution with error handling and logging
- **Simplified Setup**: Minimal dependencies and easy configuration

## 📋 Prerequisites

- Python 3.8+
- Google Gemini API key
- Access to data sources (optional for demo)

## 🛠️ Installation

1. **Clone the repository**:
```bash
git clone <repository-url>
cd multi-agent-llm
```

2. **Install dependencies**:
```bash
pip install -r requirements.txt
```

3. **Set up environment variables**:
```bash
cp .env.example .env
# Edit .env with your API keys and configurations
```

## 🎯 Quick Start

### Run the Example Demo

To see the system in action without requiring external APIs:

```bash
python example.py
```

This will:
- Create sample data
- Run all agents in mock mode
- Generate a solution document
- Display execution summary

### Run with LLM Integration

1. **Set your LLM API key** (optional - system works in mock mode without it):
```bash
export GEMINI_API_KEY="your_api_key_here"
```

2. **Run with sample configuration**:
```bash
python main.py --sample
```

3. **Run with enterprise configuration**:
```bash
python main.py --config config_enterprise.json
```

4. **Run the quick example**:
```bash
python example.py
```

### Document Templates

The system now includes enterprise-grade document templates:

- **Enterprise Architecture Template**: Comprehensive architecture description following enterprise standards
- **Business Solution Template**: Business-focused solution documentation
- **Default Template**: Configurable via the document generator

#### Enterprise Architecture Document

The enterprise architecture template generates documents with:
- Executive summary and architecture overview
- Detailed requirements analysis (functional/non-functional/security)
- Solution architecture with components and technology stack
- Data management and lifecycle
- Implementation strategy and quality assurance
- Operations and service management

## 📖 Usage Examples

### Basic Usage

```python
from orchestrator import MultiAgentOrchestrator
from document_generator import DocumentGenerator

# Initialize orchestrator
orchestrator = MultiAgentOrchestrator(gemini_api_key="your_key")

# Define configuration
config = {
    'project_context': 'Customer Management System',
    'data_sources': [
        {
            'name': 'customer_data',
            'type': 'excel',
            'config': {'file_path': 'data/customers.xlsx'},
            'enabled': True
        }
    ],
    'stakeholders': ['Business Users', 'IT Team'],
    'service_criticality': 'High'
}

# Execute workflow
results = orchestrator.execute_workflow(config)

# Generate solution document
doc_generator = DocumentGenerator()
solution_doc = doc_generator.generate_solution_document(
    results['agent_outputs'], 
    'My Project'
)
```

### Custom Agent Workflow

```python
from orchestrator import WorkflowStep

# Define custom workflow
custom_workflow = [
    WorkflowStep(
        agent_class=DataReaderAgent,
        name="data_reader",
        inputs=["data_sources"],
        outputs=["data_summary"]
    ),
    WorkflowStep(
        agent_class=RequirementsAnalystAgent,
        name="requirements_analyst",
        inputs=["data_summary"],
        outputs=["requirements"]
    )
]

# Execute custom workflow
results = orchestrator.execute_workflow(config, custom_workflow)
```

## 📁 Project Structure

```
multi-agent-llm/
├── agents/                      # Agent implementations
│   ├── __init__.py
│   ├── base_agent.py           # Base agent class
│   ├── data_reader_agent.py    # Data extraction agent
│   ├── requirements_analyst_agent.py  # Requirements analysis
│   ├── architect_agent.py      # Architecture design
│   └── itsm_expert_agent.py    # ITSM recommendations
├── orchestrator.py             # Workflow orchestration
├── document_generator.py       # Document generation
├── main.py                     # CLI interface
├── example.py                  # Example usage
├── requirements.txt            # Python dependencies
├── .env.example               # Environment variables template
├── sample_data/               # Sample data files
├── templates/                 # Document templates
└── output/                    # Generated documents
```

## 🔧 Configuration

### Data Sources Configuration

```json
{
  "data_sources": [
    {
      "name": "excel_data",
      "type": "excel",
      "config": {
        "file_path": "path/to/file.xlsx",
        "sheet_name": "Sheet1"
      },
      "enabled": true
    },
    {
      "name": "sharepoint_docs",
      "type": "sharepoint",
      "config": {
        "site_url": "https://company.sharepoint.com/sites/project"
      },
      "enabled": true
    }
  ]
}
```

### Environment Variables

```bash
# Gemini API
GEMINI_API_KEY=your_gemini_api_key

# SharePoint (optional)
SHAREPOINT_SITE_URL=https://company.sharepoint.com
SHAREPOINT_CLIENT_ID=your_client_id
SHAREPOINT_CLIENT_SECRET=your_client_secret

# Outlook (optional)
OUTLOOK_CLIENT_ID=your_outlook_client_id
OUTLOOK_CLIENT_SECRET=your_outlook_client_secret

# Confluence (optional)
CONFLUENCE_URL=https://company.atlassian.net
CONFLUENCE_USERNAME=your_username
CONFLUENCE_API_TOKEN=your_api_token
```

## 🎨 Customization

### Adding a New Agent

1. **Create agent class**:
```python
from agents.base_agent import BaseAgent, AgentResponse

class MyCustomAgent(BaseAgent):
    def get_system_prompt(self):
        return "You are a custom agent that..."
    
    def process(self, input_data):
        # Your processing logic
        return AgentResponse(...)
```

2. **Register in orchestrator**:
```python
orchestrator.add_custom_agent("my_agent", MyCustomAgent())
```

### Custom Document Templates

Create custom templates in the `templates/` directory:

```markdown
# {{ project_name }} - Custom Document

## Section 1
{{ custom_section_1 }}

## Section 2
{{ custom_section_2 }}
```

## 📊 Output Examples

The system generates comprehensive solution documents including:

- **Executive Summary**: Project overview and key recommendations
- **Business Requirements**: Functional and non-functional requirements
- **Solution Architecture**: System design and technology stack
- **Implementation Plan**: Phases, timeline, and resources
- **ITSM Processes**: Service management and operational procedures

## 🔍 Monitoring and Logging

The system provides detailed execution logging:

```
2024-01-15 10:30:15 - DataReader - INFO - Processing data sources...
2024-01-15 10:30:18 - RequirementsAnalyst - INFO - Analyzing requirements...
2024-01-15 10:30:25 - Architect - INFO - Designing architecture...
2024-01-15 10:30:32 - ITSMExpert - INFO - Creating ITSM recommendations...
```

## 🚨 Error Handling

The system includes robust error handling:

- **Agent-level errors**: Continue workflow with degraded results
- **Data source errors**: Skip unavailable sources
- **API errors**: Graceful fallback to mock responses
- **Validation errors**: Clear error messages and suggestions

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Add tests if applicable
5. Submit a pull request

## 📄 License

This project is licensed under the MIT License - see the LICENSE file for details.

## 🆘 Support

For questions and support:

1. Check the example usage in `example.py`
2. Review the configuration templates
3. Check the logs for detailed error information
4. Create an issue for bugs or feature requests

## 🎉 Acknowledgments

- Google Gemini AI for language model capabilities
- Contributors to the open-source libraries used
- ITIL framework for service management best practices

# Test with your existing configuration
python main.py run --config config.json

# Or test with Gemini for best results
./run_with_gemini.sh

# Or test PDF generation
python main.py run --config config.json --format pdf
