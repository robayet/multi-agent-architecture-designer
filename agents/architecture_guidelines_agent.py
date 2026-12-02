"""
Architecture Guidelines Agent - Processes multiple PDF files containing architectural guidelines and standards
"""
import os
import glob
from typing import Dict, Any, List
import time
import json
from .base_agent import BaseAgent, AgentResponse

# PDF processing imports
try:
    import PyPDF2
    HAS_PYPDF2 = True
except ImportError:
    HAS_PYPDF2 = False

try:
    import pdfplumber
    HAS_PDFPLUMBER = True
except ImportError:
    HAS_PDFPLUMBER = False

class ArchitectureGuidelinesAgent(BaseAgent):
    """Agent specialized in processing architectural guidelines and standards from PDF documents"""
    
    def __init__(self, name: str = "ArchitectureGuidelines", **kwargs):
        super().__init__(name, **kwargs)
        self.supported_formats = ['pdf']
        self.guidelines_cache = {}
        
    def get_system_prompt(self) -> str:
        return """You are an Architecture Guidelines Expert with deep knowledge of enterprise architecture standards, design patterns, and best practices, including Gartner reference architectures and industry frameworks.
        
        Your responsibilities:
        - Process and analyze architectural guidelines from multiple PDF documents
        - Extract key architectural principles, patterns, and standards
        - Apply Gartner reference architecture best practices and frameworks
        - Identify compliance requirements and constraints
        - Summarize design guidelines and recommendations
        - Provide structured architectural guidance for system design
        - Ensure consistency with enterprise architecture frameworks
        - Integrate industry best practices from Gartner, TOGAF, and other frameworks
        
        Focus on:
        - Enterprise architecture standards and frameworks (TOGAF, Zachman, FEAF)
        - Gartner reference architectures and best practices
        - Design patterns and architectural principles
        - Technology standards and approved solutions
        - Security and compliance requirements (Zero Trust, SASE, etc.)
        - Integration patterns and data architecture guidelines
        - Cloud-native and hybrid architecture patterns
        - Performance and scalability standards
        - Operational excellence and maintenance guidelines
        - Digital transformation and modernization patterns
        
        Apply Gartner's architectural principles:
        - Composable business architecture
        - Platform thinking and API-first design
        - Cloud-native and containerization strategies
        - Data mesh and modern data architecture
        - Zero Trust security architecture
        - Observability and monitoring best practices
        
        Extract actionable guidelines that can inform architecture design decisions and align with industry best practices.
        """
    
    def process(self, input_data: Dict[str, Any]) -> AgentResponse:
        """Process architectural guidelines from PDF documents"""
        start_time = time.time()
        
        guidelines_config = input_data.get('architectural_guidelines', {})
        project_context = input_data.get('project_context', 'General architecture guidelines analysis')
        
        if not guidelines_config:
            self.logger.warning("No architectural guidelines configuration provided")
            return self._create_empty_response(time.time() - start_time)
        
        # Process PDF documents
        processed_guidelines = self._process_guidelines_pdfs(guidelines_config)
        
        if not processed_guidelines:
            self.logger.warning("No architectural guidelines were successfully processed")
            return self._create_empty_response(time.time() - start_time)
        
        # Analyze and synthesize guidelines
        guidelines_analysis = self._analyze_guidelines(processed_guidelines, project_context)
        
        # Extract structured guidance
        architectural_standards = self._extract_architectural_standards(guidelines_analysis)
        design_patterns = self._extract_design_patterns(guidelines_analysis)
        compliance_requirements = self._extract_compliance_requirements(guidelines_analysis)
        
        processing_time = time.time() - start_time
        
        return AgentResponse(
            agent_name=self.name,
            content=guidelines_analysis,
            metadata={
                'processed_documents': len(processed_guidelines),
                'architectural_standards': architectural_standards,
                'design_patterns': design_patterns,
                'compliance_requirements': compliance_requirements,
                'guidelines_summary': self._create_guidelines_summary(processed_guidelines),
                'document_sources': [doc['filename'] for doc in processed_guidelines]
            },
            confidence=0.92,
            processing_time=processing_time
        )
    
    def _process_guidelines_pdfs(self, config: Dict[str, Any]) -> List[Dict[str, Any]]:
        """Process multiple PDF files containing architectural guidelines"""
        processed_docs = []
        
        directory = config.get('directory', 'input_data/architectural_guidelines')
        file_patterns = config.get('file_patterns', ['*.pdf'])
        
        # Find all PDF files
        pdf_files = []
        for pattern in file_patterns:
            if pattern.endswith('.pdf'):
                pdf_files.extend(glob.glob(os.path.join(directory, pattern)))
        
        # Also check for specific files listed in config
        specific_files = config.get('files', [])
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
                        'type': 'architectural_guideline'
                    })
                    self.logger.info(f"Successfully processed guideline PDF: {os.path.basename(pdf_path)}")
                else:
                    self.logger.warning(f"No content extracted from PDF: {os.path.basename(pdf_path)}")
            except Exception as e:
                self.logger.error(f"Error processing PDF {pdf_path}: {str(e)}")
        
        return processed_docs
    
    def _extract_pdf_content(self, pdf_path: str) -> str:
        """Extract text content from PDF file"""
        content = ""
        
        # Try pdfplumber first (better for complex layouts)
        if HAS_PDFPLUMBER:
            try:
                import pdfplumber
                with pdfplumber.open(pdf_path) as pdf:
                    for page in pdf.pages:
                        page_text = page.extract_text()
                        if page_text:
                            content += page_text + "\n"
                if content.strip():
                    return content
            except Exception as e:
                self.logger.warning(f"pdfplumber failed for {pdf_path}: {str(e)}")
        
        # Fallback to PyPDF2
        if HAS_PYPDF2:
            try:
                import PyPDF2
                with open(pdf_path, 'rb') as file:
                    pdf_reader = PyPDF2.PdfReader(file)
                    for page in pdf_reader.pages:
                        content += page.extract_text() + "\n"
                if content.strip():
                    return content
            except Exception as e:
                self.logger.warning(f"PyPDF2 failed for {pdf_path}: {str(e)}")
        
        if not HAS_PDFPLUMBER and not HAS_PYPDF2:
            self.logger.error("No PDF processing libraries available. Install pdfplumber or PyPDF2.")
        
        return content
    
    def _analyze_guidelines(self, processed_guidelines: List[Dict[str, Any]], project_context: str) -> str:
        """Analyze architectural guidelines using LLM with Gartner best practices integration"""
        
        guidelines_content = ""
        for doc in processed_guidelines:
            guidelines_content += f"\n\n=== {doc['filename']} ===\n"
            guidelines_content += doc['content'][:3000]  # Limit content per document
        
        # Add Gartner reference architecture context
        gartner_context = """
        
        === GARTNER REFERENCE ARCHITECTURE CONTEXT ===
        
        Apply the following Gartner architectural principles and best practices:
        
        1. COMPOSABLE BUSINESS ARCHITECTURE:
           - Modular business capabilities
           - API-first and platform thinking
           - Packaged business capabilities (PBCs)
           - Event-driven and loosely coupled design
        
        2. CLOUD-NATIVE AND PLATFORM STRATEGIES:
           - Container-first approach with Kubernetes
           - Serverless and Function-as-a-Service patterns
           - Multi-cloud and hybrid cloud strategies
           - Platform engineering and developer experience
        
        3. DATA AND ANALYTICS ARCHITECTURE:
           - Data mesh and decentralized data ownership
           - Real-time data streaming and event processing
           - AI/ML integration and MLOps
           - Data fabric and unified data management
        
        4. SECURITY ARCHITECTURE:
           - Zero Trust Network Access (ZTNA)
           - SASE (Secure Access Service Edge)
           - Identity-first security
           - Continuous security validation
        
        5. INTEGRATION AND API ARCHITECTURE:
           - API-first design principles
           - Event-driven integration patterns
           - Asynchronous messaging and event streaming
           - Service mesh and sidecar patterns
        
        6. OBSERVABILITY AND OPERATIONS:
           - Full-stack observability
           - AIOps and intelligent operations
           - Site Reliability Engineering (SRE)
           - Chaos engineering and resilience patterns
        """
        
        analysis_prompt = f"""
        Analyze the following architectural guidelines and standards documents for the project context: {project_context}
        
        Apply Gartner reference architecture best practices and industry frameworks to enhance the analysis.
        
        ARCHITECTURAL GUIDELINES DOCUMENTS:
        {guidelines_content}
        
        {gartner_context}
        
        Please provide a comprehensive analysis covering:
        
        1. GARTNER REFERENCE ARCHITECTURE ALIGNMENT:
           - Composable business architecture principles
           - Platform thinking and API-first design
           - Cloud-native and containerization strategies
           - Data mesh and modern data architecture patterns
           - Zero Trust security architecture
           - SASE (Secure Access Service Edge) principles
           
        2. ARCHITECTURAL STANDARDS:
           - Enterprise architecture frameworks (TOGAF, Zachman, FEAF)
           - Design principles and guidelines
           - Technology standards and approved solutions
           - Architecture patterns and styles
           - Microservices and distributed systems patterns
           
        3. DESIGN PATTERNS AND BEST PRACTICES:
           - Recommended architectural patterns
           - Integration patterns (API Gateway, Event-driven, Message Queues)
           - Data architecture patterns (Data Lake, Data Mesh, Event Streaming)
           - Security architecture patterns (Zero Trust, Identity-first)
           - Observability and monitoring patterns
           
        4. COMPLIANCE AND GOVERNANCE:
           - Regulatory compliance requirements
           - Security and privacy standards (GDPR, HIPAA, SOX)
           - Data governance requirements
           - Operational compliance standards
           - Risk management frameworks
           
        5. TECHNOLOGY GUIDANCE:
           - Approved technology stacks and platforms
           - Cloud platform standards (AWS, Azure, GCP)
           - Development frameworks and tools
           - Integration technologies and protocols
           - Container orchestration and DevOps tools
           
        6. QUALITY ATTRIBUTES:
           - Performance requirements and standards
           - Scalability and elasticity guidelines
           - Reliability and availability standards (SLA/SLO)
           - Security requirements and standards
           - Maintainability and operability standards
           
        7. DIGITAL TRANSFORMATION GUIDANCE:
           - Modernization strategies and approaches
           - Legacy system integration patterns
           - Cloud migration and adoption strategies
           - API economy and platform strategies
           - Data democratization and analytics
           
        8. GOVERNANCE AND PROCESSES:
           - Architecture review processes
           - Design approval workflows
           - Documentation standards
           - Change management processes
           - Technology lifecycle management
           
        9. IMPLEMENTATION GUIDELINES:
           - Development best practices
           - Testing and validation requirements
           - Deployment and operations standards
           - Monitoring and observability guidelines
           - Incident management and recovery
           
        10. CONSTRAINTS AND RECOMMENDATIONS:
            - Technical constraints and limitations
            - Business constraints and priorities
            - Regulatory limitations
            - Resource constraints
            - Strategic recommendations for architecture evolution
           
        Focus on extracting actionable guidance that can inform architecture design decisions.
        Apply Gartner's architectural thinking and best practices throughout the analysis.
        Organize the analysis in a structured format with clear sections and specific recommendations.
        Ensure recommendations align with modern enterprise architecture trends and Gartner research.
        """
        
        return self._generate_response(analysis_prompt, self.get_system_prompt())
    
    def _extract_architectural_standards(self, guidelines_analysis: str) -> List[str]:
        """Extract architectural standards from the analysis including Gartner frameworks"""
        standards = []
        
        # Look for common architecture frameworks and standards including Gartner
        framework_keywords = [
            'TOGAF', 'Zachman', 'FEAF', 'enterprise architecture',
            'Gartner', 'composable business', 'platform thinking',
            'microservices', 'service-oriented', 'layered architecture',
            'REST', 'GraphQL', 'event-driven', 'CQRS',
            'zero trust', 'SASE', 'API-first', 'cloud-native',
            'data mesh', 'observability', 'containerization'
        ]
        
        analysis_lower = guidelines_analysis.lower()
        for keyword in framework_keywords:
            if keyword.lower() in analysis_lower:
                standards.append(keyword)
        
        # Extract from structured sections
        sections_to_check = [
            'architectural standards:',
            'gartner reference architecture:',
            'design patterns and best practices:'
        ]
        
        for section_name in sections_to_check:
            if section_name in analysis_lower:
                section_start = analysis_lower.find(section_name)
                section_end = analysis_lower.find('\n\n', section_start)
                if section_end == -1:
                    section_end = section_start + 500
                section_content = guidelines_analysis[section_start:section_end]
                
                # Extract bullet points or numbered items
                lines = section_content.split('\n')
                for line in lines:
                    line = line.strip()
                    if line.startswith(('-', '•', '*')) or line[0:2].replace('.', '').isdigit():
                        standard = line.lstrip('-•* ').split('.', 1)[-1].strip()
                        if len(standard) > 10:
                            standards.append(standard)
        
        return list(set(standards[:15]))  # Remove duplicates and limit to top 15
    
    def _extract_design_patterns(self, guidelines_analysis: str) -> List[str]:
        """Extract design patterns from the analysis including Gartner-recommended patterns"""
        patterns = []
        
        # Common design patterns including Gartner-recommended patterns
        pattern_keywords = [
            # Traditional patterns
            'singleton', 'factory', 'observer', 'strategy', 'adapter',
            'facade', 'proxy', 'decorator', 'command', 'mediator',
            'repository', 'unit of work', 'dependency injection',
            # Gartner and modern patterns
            'API gateway', 'circuit breaker', 'bulkhead', 'retry',
            'event sourcing', 'CQRS', 'saga', 'strangler fig',
            'backend for frontend', 'micro frontend', 'sidecar',
            'ambassador', 'scatter gather', 'pipes and filters',
            'hexagonal architecture', 'clean architecture',
            'event-driven architecture', 'reactive patterns'
        ]
        
        analysis_lower = guidelines_analysis.lower()
        for pattern in pattern_keywords:
            if pattern.lower() in analysis_lower:
                patterns.append(pattern.title())
        
        return list(set(patterns))
    
    def _extract_compliance_requirements(self, guidelines_analysis: str) -> List[str]:
        """Extract compliance requirements from the analysis"""
        requirements = []
        
        # Common compliance frameworks
        compliance_keywords = [
            'GDPR', 'HIPAA', 'SOX', 'PCI DSS', 'ISO 27001',
            'SOC 2', 'NIST', 'COBIT', 'ITIL'
        ]
        
        analysis_lower = guidelines_analysis.lower()
        for compliance in compliance_keywords:
            if compliance.lower() in analysis_lower:
                requirements.append(compliance)
        
        return requirements
    
    def _create_guidelines_summary(self, processed_guidelines: List[Dict[str, Any]]) -> Dict[str, Any]:
        """Create a summary of processed guidelines"""
        return {
            'total_documents': len(processed_guidelines),
            'documents': [
                {
                    'filename': doc['filename'],
                    'size': doc['size'],
                    'type': doc['type']
                }
                for doc in processed_guidelines
            ],
            'total_content_size': sum(doc['size'] for doc in processed_guidelines)
        }
    
    def _create_empty_response(self, processing_time: float) -> AgentResponse:
        """Create empty response when no guidelines are processed"""
        return AgentResponse(
            agent_name=self.name,
            content="No architectural guidelines were available for processing.",
            metadata={
                'processed_documents': 0,
                'architectural_standards': [],
                'design_patterns': [],
                'compliance_requirements': [],
                'guidelines_summary': {'total_documents': 0, 'documents': []},
                'document_sources': []
            },
            confidence=0.1,
            processing_time=processing_time
        )
