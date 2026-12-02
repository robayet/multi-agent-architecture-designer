"""
ITSM Expert Agent - Provides IT Service Management expertise and recommendations
"""
from typing import Dict, Any, List
import time
import json
import sys
import os
from .base_agent import BaseAgent, AgentResponse

# Add parent directory to path to import reference guidelines
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from reference_guidelines_loader import get_guidelines_loader

class ITSMExpertAgent(BaseAgent):
    """Agent specialized in IT Service Management best practices and frameworks"""
    
    def __init__(self, name: str = "ITSMExpert", **kwargs):
        super().__init__(name, **kwargs)
        self.itsm_frameworks = [
            'ITIL',
            'DevOps',
            'Agile',
            'COBIT',
            'ISO 20000',
            'Six Sigma'
        ]
        self.service_areas = [
            'incident_management',
            'problem_management',
            'change_management',
            'release_management',
            'configuration_management',
            'service_level_management',
            'capacity_management',
            'availability_management',
            'security_management',
            'knowledge_management'
        ]
    
    def get_system_prompt(self) -> str:
        # Load reference guidelines for operations
        try:
            guidelines_loader = get_guidelines_loader()
            operations_guidelines = guidelines_loader.get_operations_guidelines()
        except Exception:
            operations_guidelines = ""
        
        base_prompt = """You are an ITSM (IT Service Management) Expert with deep knowledge of ITIL, DevOps, and modern IT service delivery practices.
        
        Your responsibilities:
        - Analyze system architecture and requirements from an ITSM perspective
        - Recommend ITSM processes and procedures
        - Define service level agreements (SLAs) and key performance indicators (KPIs)
        - Design incident, problem, and change management processes
        - Provide guidance on service monitoring and measurement
        - Recommend automation and tooling for ITSM processes
        - Ensure compliance with ITSM frameworks and standards
        - Design service catalog and service delivery models
        
        Focus on:
        - Service quality and customer satisfaction
        - Operational efficiency and cost optimization
        - Risk management and compliance
        - Continuous improvement and innovation
        - Integration between development and operations
        - Automation of routine ITSM processes
        
        Apply ITIL best practices while considering modern DevOps and Agile methodologies.
        """
        
        if operations_guidelines:
            base_prompt += f"""
        
        IMPORTANT: Follow these specific template guidelines when providing ITSM recommendations:
        
        {operations_guidelines}
        
        Ensure your ITSM analysis follows the structure and expectations outlined in these guidelines.
        """
        
        return base_prompt
    
    def process(self, input_data: Dict[str, Any]) -> AgentResponse:
        """Process requirements analysis and ITSM documents to provide ITSM recommendations"""
        start_time = time.time()
        
        requirements_analysis = input_data.get('requirements_analysis', '')
        functional_requirements = input_data.get('functional_requirements', [])
        non_functional_requirements = input_data.get('non_functional_requirements', [])
        project_context = input_data.get('project_context', 'General ITSM analysis')
        service_criticality = input_data.get('service_criticality', 'Medium')
        itsm_data_sources = input_data.get('itsm_data_sources', {})
        
        # Process ITSM documents if available
        itsm_documents_content = ""
        if itsm_data_sources and itsm_data_sources.get('enabled', False):
            processed_itsm_docs = self._process_itsm_documents(itsm_data_sources)
            if processed_itsm_docs:
                itsm_documents_content = "\n\n=== ITSM PROCESS DOCUMENTS ===\n"
                for doc in processed_itsm_docs:
                    itsm_documents_content += f"\n--- {doc['filename']} ---\n"
                    itsm_documents_content += doc['content'][:2000]  # Limit content per document
        
        # Generate ITSM recommendations using Gemini
        itsm_prompt = self._create_itsm_prompt(
            requirements_analysis, functional_requirements, 
            non_functional_requirements, project_context, service_criticality,
            itsm_documents_content
        )
        itsm_recommendations = self._generate_response(itsm_prompt, self.get_system_prompt())
        
        # Extract ITSM structure
        itsm_structure = self._extract_itsm_structure(itsm_recommendations)
        
        # Generate specific ITSM artifacts
        sla_recommendations = self._generate_sla_recommendations(service_criticality)
        monitoring_strategy = self._generate_monitoring_strategy(non_functional_requirements)
        
        processing_time = time.time() - start_time
        
        return AgentResponse(
            agent_name=self.name,
            content=itsm_recommendations,
            metadata={
                'itsm_structure': itsm_structure,
                'sla_recommendations': sla_recommendations,
                'monitoring_strategy': monitoring_strategy,
                'frameworks_applied': self.itsm_frameworks,
                'service_areas_covered': self.service_areas,
                'service_criticality': service_criticality
            },
            confidence=0.87,
            processing_time=processing_time
        )
    
    def _create_itsm_prompt(self, requirements_analysis: str, functional_requirements: List[str],
                           non_functional_requirements: List[str], project_context: str,
                           service_criticality: str, itsm_documents_content: str = "") -> str:
        """Create a comprehensive ITSM analysis prompt based on requirements"""
        return f"""
        ROLE: You are an ITSM Expert focusing EXCLUSIVELY on IT service management and operational processes.
        
        CRITICAL INSTRUCTIONS:
        - Focus ONLY on ITSM processes, service management, and operational procedures
        - Do NOT repeat business requirements (they are already defined by Requirements Analyst)
        - Do NOT provide technical architecture details (those are handled by Solution Architect)
        - Reference requirements and architecture but focus on operational "HOW TO MANAGE"
        - Provide specific ITSM processes, SLAs, and operational recommendations
        - Use ITIL framework terminology consistently
        
        Provide comprehensive ITSM (IT Service Management) recommendations for the following system:
        
        PROJECT CONTEXT:
        {project_context}
        
        SERVICE CRITICALITY:
        {service_criticality}
        
        REQUIREMENTS ANALYSIS:
        {requirements_analysis}
        
        FUNCTIONAL REQUIREMENTS:
        {json.dumps(functional_requirements, indent=2) if functional_requirements else 'Not specified'}
        
        NON-FUNCTIONAL REQUIREMENTS:
        {json.dumps(non_functional_requirements, indent=2) if non_functional_requirements else 'Not specified'}
        
        {itsm_documents_content}
        
        Please provide detailed ITSM recommendations covering:
        
        1. SERVICE STRATEGY:
           - Service definition and scope
           - Value proposition and business outcomes
           - Service portfolio management
           - Financial management for IT services
        
        2. SERVICE DESIGN:
           - Service level requirements (SLRs)
           - Service level agreements (SLAs)
           - Operational level agreements (OLAs)
           - Service catalog design
           - Capacity and availability design
           - Security and compliance requirements
        
        3. SERVICE TRANSITION:
           - Change management process
           - Release and deployment management
           - Configuration management
           - Knowledge management
           - Testing and validation procedures
        
        4. SERVICE OPERATION:
           - Incident management process
           - Problem management process
           - Event management and monitoring
           - Access management
           - Service desk operations
           - Request fulfillment
        
        5. CONTINUAL SERVICE IMPROVEMENT (CSI):
           - Key performance indicators (KPIs)
           - Service measurement and reporting
           - Process improvement recommendations
           - Customer satisfaction metrics
           - Cost optimization opportunities
        
        6. DEVOPS INTEGRATION:
           - CI/CD pipeline integration with ITSM
           - Automated change management
           - Infrastructure as Code governance
           - Monitoring and alerting automation
           - Feedback loops and metrics
        
        7. TOOLING AND AUTOMATION:
           - ITSM tool recommendations
           - Integration with development tools
           - Automation opportunities
           - Dashboard and reporting tools
        
        8. GOVERNANCE AND COMPLIANCE:
           - Process governance framework
           - Compliance requirements
           - Risk management approach
           - Audit and control procedures
        
        9. TRAINING AND ADOPTION:
           - Staff training requirements
           - Change management for ITSM adoption
           - Communication strategy
           - Success metrics
        
        FORMAT REQUIREMENTS:
        - Use clear ITIL/ITSM section headings
        - Provide specific, actionable process recommendations
        - Include measurable SLA/KPI targets where applicable
        - Structure content for easy extraction by document generation systems
        
        ANTI-DUPLICATION GUIDELINES:
        - Do NOT restate functional/non-functional requirements
        - Do NOT provide technical architecture solutions
        - Focus on operational processes, not system design
        - Ensure each ITSM recommendation is specific to service management
        - Avoid overlapping with technical implementation details
        
        Consider both traditional ITIL practices and modern DevOps/Agile approaches.
        """
    
    def _extract_itsm_structure(self, itsm_recommendations: str) -> Dict[str, Any]:
        """Extract structured ITSM information"""
        return {
            'processes_mentioned': len([area for area in self.service_areas if area.replace('_', ' ') in itsm_recommendations.lower()]),
            'frameworks_referenced': len([framework for framework in self.itsm_frameworks if framework.lower() in itsm_recommendations.lower()]),
            'sla_metrics': itsm_recommendations.count('SLA') + itsm_recommendations.count('Service Level'),
            'automation_opportunities': itsm_recommendations.count('automat') + itsm_recommendations.count('script'),
            'compliance_mentions': itsm_recommendations.count('compliance') + itsm_recommendations.count('audit'),
            'monitoring_points': itsm_recommendations.count('monitor') + itsm_recommendations.count('alert')
        }
    
    def _generate_sla_recommendations(self, service_criticality: str) -> Dict[str, Any]:
        """Generate SLA recommendations based on service criticality"""
        sla_templates = {
            'High': {
                'availability': '99.9%',
                'response_time': '< 2 seconds',
                'incident_response': {
                    'critical': '15 minutes',
                    'high': '1 hour',
                    'medium': '4 hours',
                    'low': '24 hours'
                },
                'recovery_time_objective': '1 hour',
                'recovery_point_objective': '15 minutes'
            },
            'Medium': {
                'availability': '99.5%',
                'response_time': '< 5 seconds',
                'incident_response': {
                    'critical': '30 minutes',
                    'high': '2 hours',
                    'medium': '8 hours',
                    'low': '48 hours'
                },
                'recovery_time_objective': '4 hours',
                'recovery_point_objective': '1 hour'
            },
            'Low': {
                'availability': '99.0%',
                'response_time': '< 10 seconds',
                'incident_response': {
                    'critical': '1 hour',
                    'high': '4 hours',
                    'medium': '24 hours',
                    'low': '72 hours'
                },
                'recovery_time_objective': '24 hours',
                'recovery_point_objective': '4 hours'
            }
        }
        
        return sla_templates.get(service_criticality, sla_templates['Medium'])
    
    def _process_itsm_documents(self, itsm_config: Dict[str, Any]) -> List[Dict[str, Any]]:
        """Process ITSM PDF documents"""
        import os
        import glob
        
        # Optional imports with fallbacks
        try:
            import pdfplumber
            HAS_PDFPLUMBER = True
        except ImportError:
            HAS_PDFPLUMBER = False

        try:
            import PyPDF2
            HAS_PYPDF2 = True
        except ImportError:
            HAS_PYPDF2 = False
        
        processed_docs = []
        
        directory = itsm_config.get('directory', 'input_data/itsm_data')
        file_patterns = itsm_config.get('file_patterns', ['*.pdf'])
        
        # Find all PDF files
        pdf_files = []
        for pattern in file_patterns:
            if pattern.endswith('.pdf'):
                pdf_files.extend(glob.glob(os.path.join(directory, pattern)))
        
        # Also check for specific files listed in config
        specific_files = itsm_config.get('files', [])
        for file_path in specific_files:
            if not os.path.isabs(file_path):
                file_path = os.path.join(directory, file_path)
            if os.path.exists(file_path) and file_path.endswith('.pdf'):
                pdf_files.append(file_path)
        
        # Process each PDF
        for pdf_path in pdf_files:
            try:
                content = self._extract_pdf_content(pdf_path)
                if content:
                    processed_docs.append({
                        'filename': os.path.basename(pdf_path),
                        'filepath': pdf_path,
                        'content': content,
                        'size': len(content),
                        'type': 'itsm_document'
                    })
                    self.logger.info(f"Successfully processed ITSM PDF: {os.path.basename(pdf_path)}")
                else:
                    self.logger.warning(f"No content extracted from PDF: {os.path.basename(pdf_path)}")
            except Exception as e:
                self.logger.error(f"Error processing PDF {pdf_path}: {str(e)}")
        
        return processed_docs
    
    def _extract_pdf_content(self, pdf_path: str) -> str:
        """Extract text content from PDF file"""
        content = ""
        
        # Try pdfplumber first (better for complex layouts)
        try:
            import pdfplumber
            with pdfplumber.open(pdf_path) as pdf:
                for page in pdf.pages:
                    page_text = page.extract_text()
                    if page_text:
                        content += page_text + "\n"
            if content.strip():
                return content
        except ImportError:
            pass
        except Exception as e:
            self.logger.warning(f"pdfplumber failed for {pdf_path}: {str(e)}")
        
        # Fallback to PyPDF2
        try:
            import PyPDF2
            with open(pdf_path, 'rb') as file:
                pdf_reader = PyPDF2.PdfReader(file)
                for page in pdf_reader.pages:
                    content += page.extract_text() + "\n"
            if content.strip():
                return content
        except ImportError:
            self.logger.error("No PDF processing libraries available. Install pdfplumber or PyPDF2.")
        except Exception as e:
            self.logger.warning(f"PyPDF2 failed for {pdf_path}: {str(e)}")
        
        return content
    
    def _generate_monitoring_strategy(self, non_functional_requirements: List[str]) -> Dict[str, Any]:
        """Generate monitoring strategy based on non-functional requirements"""
        monitoring_areas = [
            'Application Performance Monitoring (APM)',
            'Infrastructure Monitoring',
            'Log Management and Analysis',
            'Network Monitoring',
            'Security Monitoring',
            'Business Process Monitoring',
            'User Experience Monitoring',
            'Synthetic Transaction Monitoring'
        ]
        
        tools_recommended = [
            'Prometheus + Grafana',
            'ELK Stack (Elasticsearch, Logstash, Kibana)',
            'New Relic / Datadog',
            'Nagios / Zabbix',
            'Splunk',
            'AWS CloudWatch / Azure Monitor'
        ]
        
        return {
            'monitoring_areas': monitoring_areas,
            'recommended_tools': tools_recommended,
            'key_metrics': [
                'Response Time',
                'Throughput',
                'Error Rate',
                'Availability',
                'CPU/Memory Utilization',
                'Database Performance',
                'Network Latency',
                'User Satisfaction'
            ],
            'alerting_strategy': {
                'severity_levels': ['Critical', 'Major', 'Minor', 'Warning'],
                'escalation_matrix': 'Based on severity and response time',
                'notification_channels': ['Email', 'SMS', 'Slack', 'PagerDuty']
            }
        }
    
    def create_process_documentation(self, itsm_recommendations: Dict[str, Any]) -> Dict[str, Any]:
        """Create detailed process documentation"""
        documentation_prompt = f"""
        Create detailed process documentation based on the ITSM recommendations:
        
        {json.dumps(itsm_recommendations, indent=2, default=str)}
        
        Include:
        1. Process flowcharts and procedures
        2. Roles and responsibilities (RACI matrix)
        3. Forms and templates
        4. Escalation procedures
        5. Key performance indicators
        6. Process metrics and reporting
        """
        
        process_docs = self._generate_response(documentation_prompt, self.get_system_prompt())
        
        return {
            'process_documentation': process_docs,
            'templates_required': [
                'Incident Report Template',
                'Change Request Form',
                'Problem Investigation Report',
                'Service Request Catalog',
                'SLA Report Template'
            ],
            'training_materials': [
                'ITSM Process Overview',
                'Tool Training Guides',
                'Escalation Procedures',
                'Best Practices Guide'
            ]
        }
