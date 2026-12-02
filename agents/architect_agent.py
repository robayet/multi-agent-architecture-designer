"""
Architect Agent - Designs architecture based on system requirements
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

class ArchitectAgent(BaseAgent):
    """Agent specialized in system architecture design and technology recommendations"""
    
    def __init__(self, name: str = "Architect", **kwargs):
        super().__init__(name, **kwargs)
        self.architecture_patterns = [
            'microservices',
            'layered_architecture',
            'event_driven',
            'Infrastructure as Code',        
            'cloud-native',
            'monolithic',
            'gartner reference architecture',
            'service_oriented'
        ]
        # Technology stacks will be loaded from reference.md guidelines
        self.technology_stacks = self._load_technology_stacks_from_reference()
    
    def _load_technology_stacks_from_reference(self) -> Dict[str, List[str]]:
        """Load technology stacks from reference.md guidelines"""
        try:
            guidelines_loader = get_guidelines_loader()
            tech_guidelines = guidelines_loader.get_technology_stack_guidelines()
            
            # Convert to the expected format
            return {
                'web': tech_guidelines.get('frontend_technologies', []),
                'backend': tech_guidelines.get('backend_technologies', []),
                'database': tech_guidelines.get('database_technologies', []),
                'cloud': tech_guidelines.get('infrastructure_technologies', []),
                'integration': tech_guidelines.get('integration_technologies', []),
                'security': tech_guidelines.get('security_technologies', []),
                'monitoring': tech_guidelines.get('monitoring_technologies', [])
            }
        except Exception as e:
            self.logger.warning(f"Could not load technology stacks from reference.md: {e}")
            # Fallback to basic technology stacks
            return {
                'web': ['React', 'Angular', 'Vue.js'],
                'backend': ['Node.js', 'Python', 'Java'],
                'database': ['PostgreSQL', 'MySQL', 'Redis'],
                'cloud': ['AWS', 'Azure', 'Kubernetes'],
                'integration': ['REST API', 'GraphQL', 'Kafka'],
                'security': ['OAuth', 'JWT', 'SSL/TLS'],
                'monitoring': ['Prometheus', 'Grafana', 'ELK']
            }
    
    def get_system_prompt(self) -> str:
        # Load reference guidelines for architecture
        try:
            guidelines_loader = get_guidelines_loader()
            architecture_guidelines = guidelines_loader.get_architecture_guidelines()
        except Exception:
            architecture_guidelines = ""
        
        base_prompt = """You are a Senior System Architect with extensive experience in designing scalable, secure, and maintainable systems.
        
        Your responsibilities:
        - Design comprehensive system architecture based on requirements
        - Select appropriate technology stacks and frameworks
        - Define system components and their interactions
        - Ensure scalability, security, and performance considerations
        - Create architecture diagrams and documentation
        - Identify integration patterns and data flows
        - Recommend best practices and design principles
        - Consider operational aspects like monitoring, logging, and deployment
        
        Focus on creating architectures that are:
        - Scalable and performant
        - Secure and compliant
        - Maintainable and extensible
        - Cost-effective
        - Aligned with business requirements
        
        Use industry-standard architecture patterns and modern technology stacks.
        """
        
        if architecture_guidelines:
            base_prompt += f"""
        
        IMPORTANT: Follow these specific template guidelines when designing the architecture:
        
        {architecture_guidelines}
        
        Ensure your architecture design follows the structure and expectations outlined in these guidelines.
        """
        
        return base_prompt
    
    def process(self, input_data: Dict[str, Any]) -> AgentResponse:
        """Process requirements and ITSM recommendations to design system architecture and generate final solution document"""
        start_time = time.time()
        
        # Inputs from Requirements Analyst
        requirements_analysis = input_data.get('requirements_analysis', '')
        functional_requirements = input_data.get('functional_requirements', [])
        non_functional_requirements = input_data.get('non_functional_requirements', [])
        constraints = input_data.get('constraints', [])
        
        # Inputs from ITSM Expert
        itsm_recommendations = input_data.get('itsm_recommendations', '')
        sla_recommendations = input_data.get('sla_recommendations', {})
        monitoring_strategy = input_data.get('monitoring_strategy', {})
        
        # Inputs from Architecture Guidelines Agent
        guidelines_analysis = input_data.get('guidelines_analysis', '')
        architectural_standards = input_data.get('architectural_standards', [])
        design_patterns = input_data.get('design_patterns', [])
        compliance_requirements = input_data.get('compliance_requirements', [])
        
        # Common inputs
        project_context = input_data.get('project_context', 'General system design')
        
        # Design architecture using Gemini
        architecture_prompt = self._create_architecture_prompt(
            requirements_analysis, functional_requirements, 
            non_functional_requirements, constraints, project_context,
            itsm_recommendations, sla_recommendations,
            guidelines_analysis, architectural_standards, design_patterns, compliance_requirements
        )
        architecture_design = self._generate_response(architecture_prompt, self.get_system_prompt())
        
        # Extract architecture components
        architecture_structure = self._extract_architecture_structure(architecture_design)
        
        # Generate technology recommendations
        tech_recommendations = self._generate_technology_recommendations(
            functional_requirements, non_functional_requirements
        )
        
        # Generate final comprehensive solution document
        final_solution_document = self._generate_final_solution_document(
            requirements_analysis, functional_requirements, non_functional_requirements,
            constraints, architecture_design, tech_recommendations,
            itsm_recommendations, sla_recommendations, monitoring_strategy,
            guidelines_analysis, architectural_standards, design_patterns, compliance_requirements,
            project_context
        )
        
        processing_time = time.time() - start_time
        
        return AgentResponse(
            agent_name=self.name,
            content=final_solution_document,  # Changed from architecture_design to final_solution_document
            metadata={
                'architecture_design': architecture_design,
                'architecture_structure': architecture_structure,
                'technology_recommendations': tech_recommendations,
                'patterns_considered': self.architecture_patterns,
                'scalability_score': self._calculate_scalability_score(non_functional_requirements),
                'security_considerations': self._extract_security_considerations(architecture_design),
                'final_solution_document': final_solution_document,
                'itsm_integration': True
            },
            confidence=0.88,
            processing_time=processing_time
        )
    
    def _create_architecture_prompt(self, requirements_analysis: str, 
                                  functional_requirements: List[str],
                                  non_functional_requirements: List[str],
                                  constraints: List[str], project_context: str,
                                  itsm_recommendations: str = '',
                                  sla_recommendations: Dict[str, Any] = None,
                                  guidelines_analysis: str = '',
                                  architectural_standards: List[str] = None,
                                  design_patterns: List[str] = None,
                                  compliance_requirements: List[str] = None) -> str:
        """Create a comprehensive prompt for architecture design"""
        return f"""
        ROLE: You are a Solution Architect focusing EXCLUSIVELY on technical architecture design.
        
        CRITICAL INSTRUCTIONS:
        - Focus ONLY on architecture and technical design, NOT on business requirements analysis
        - Do NOT repeat or restate requirements already defined by the Requirements Analyst
        - Avoid duplicating ITSM operational details (those are handled by the ITSM Expert)
        - Reference requirements but don't redefine them
        - Design technical solutions that fulfill the given requirements
        - Use consistent architectural terminology and patterns
        
        MISSING DATA HANDLING:
        - If requirements are missing or incomplete, design based on architectural best practices
        - For AWS Landing Zone projects, include standard architecture patterns (multi-account, centralized logging, etc.)
        - Use project context to infer architecture needs (e.g., "Example Bank" suggests enterprise banking architecture)
        - Apply industry standards and patterns (microservices, API-first, security-by-design)
        - Include standard enterprise components (IAM, monitoring, backup, DR) even if not explicitly required
        - Reference established patterns (12-factor apps, cloud-native principles, etc.)
        
        Design a comprehensive system architecture based on the following requirements and constraints:
        
        PROJECT CONTEXT:
        {project_context}
        
        REQUIREMENTS ANALYSIS:
        {requirements_analysis}
        
        FUNCTIONAL REQUIREMENTS:
        {json.dumps(functional_requirements, indent=2) if functional_requirements else 'Not specified'}
        
        NON-FUNCTIONAL REQUIREMENTS:
        {json.dumps(non_functional_requirements, indent=2) if non_functional_requirements else 'Not specified'}
        
        CONSTRAINTS:
        {json.dumps(constraints, indent=2) if constraints else 'Not specified'}
        
        ITSM RECOMMENDATIONS:
        {itsm_recommendations if itsm_recommendations else 'Not provided'}
        
        SLA REQUIREMENTS:
        {json.dumps(sla_recommendations, indent=2) if sla_recommendations else 'Not specified'}
        
        ARCHITECTURAL GUIDELINES:
        {guidelines_analysis if guidelines_analysis else 'No architectural guidelines provided'}
        
        ARCHITECTURAL STANDARDS:
        {json.dumps(architectural_standards, indent=2) if architectural_standards else 'Not specified'}
        
        DESIGN PATTERNS:
        {json.dumps(design_patterns, indent=2) if design_patterns else 'Not specified'}
        
        COMPLIANCE REQUIREMENTS:
        {json.dumps(compliance_requirements, indent=2) if compliance_requirements else 'Not specified'}
        
        Please provide a detailed system architecture design that integrates with the ITSM recommendations and follows the architectural guidelines including:
        
        1. SYSTEM OVERVIEW:
           - High-level architecture description
           - Key architectural decisions and rationale
           - System boundaries and scope
        
        2. ARCHITECTURAL PATTERNS:
           - Primary architectural pattern (microservices, layered, etc.)
           - Supporting patterns and principles
           - Justification for pattern selection
        
        3. SYSTEM COMPONENTS:
           - Core system components/modules
           - Component responsibilities
           - Inter-component relationships
           - Data flow between components
        
        4. TECHNOLOGY STACK:
           - Frontend technologies
           - Backend technologies
           - Database solutions
           - Integration technologies
           - Infrastructure and deployment
        
        5. DATA ARCHITECTURE:
           - Data models and schemas
           - Data storage strategy
           - Data processing pipelines
           - Data security and privacy
        
        6. INTEGRATION ARCHITECTURE:
           - External system integrations
           - API design and protocols
           - Message queuing and event handling
           - Authentication and authorization
        
        7. SECURITY ARCHITECTURE:
           - Security controls and measures
           - Authentication and authorization strategy
           - Data encryption and protection
           - Network security considerations
        
        8. SCALABILITY AND PERFORMANCE:
           - Horizontal and vertical scaling strategies
           - Performance optimization approaches
           - Caching strategies
           - Load balancing and distribution
        
        9. OPERATIONAL ARCHITECTURE:
           - Monitoring and logging strategy
           - Deployment and CI/CD pipeline
           - Backup and disaster recovery
           - Maintenance and support considerations
        
        10. RISK MITIGATION:
            - Architectural risks and mitigation strategies
            - Fallback and recovery mechanisms
            - Quality assurance approaches
        
        FORMAT REQUIREMENTS:
        - Use clear, structured sections with consistent headings
        - Provide specific technical recommendations with justification
        - Include architectural diagrams descriptions where relevant
        - Structure content for easy extraction by document generation systems
        
        ANTI-DUPLICATION GUIDELINES:
        - Do NOT restate business requirements (reference them only)
        - Avoid operational details covered by ITSM Expert (monitoring processes, incident procedures)
        - Focus on technical "HOW" rather than business "WHAT"
        - Ensure each architectural decision is unique and justified
        - Avoid repeating information between different sections
        
        OUTPUT FORMAT: Provide your response as a structured architecture analysis followed by a JSON summary:
        
        [Your detailed architecture analysis here...]
        
        === JSON SUMMARY ===
        {{
          "architecture_decisions": [
            {{"id": "AD-001", "decision": "Decision Title", "rationale": "Why this decision", "alternatives": ["Alt1", "Alt2"], "impact": "High"}}
          ],
          "system_components": [
            {{"name": "Component Name", "type": "Frontend", "responsibilities": ["resp1", "resp2"], "technologies": ["tech1", "tech2"]}}
          ],
          "technology_stack": {{
            "frontend": ["React", "TypeScript"],
            "backend": ["Node.js", "Express"],
            "database": ["PostgreSQL", "Redis"],
            "infrastructure": ["AWS", "Docker", "Kubernetes"]
          }},
          "integration_points": [
            {{"name": "Integration Name", "type": "API", "protocol": "REST", "security": "OAuth2"}}
          ],
          "security_measures": [
            {{"category": "Authentication", "implementation": "Description", "compliance": ["GDPR", "SOC2"]}}
          ],
          "scalability_strategy": {{
            "horizontal_scaling": "Description",
            "vertical_scaling": "Description", 
            "caching_strategy": "Description",
            "load_balancing": "Description"
          }}
        }}
        """
    
    def _extract_architecture_structure(self, architecture_design: str) -> Dict[str, Any]:
        """Extract structured architecture information"""
        # Try to extract JSON summary if available
        structured_data = self._extract_json_summary(architecture_design)
        if structured_data:
            return {
                'architecture_decisions': structured_data.get('architecture_decisions', []),
                'system_components': structured_data.get('system_components', []),
                'technology_stack': structured_data.get('technology_stack', {}),
                'integration_points': structured_data.get('integration_points', []),
                'security_measures': structured_data.get('security_measures', []),
                'scalability_strategy': structured_data.get('scalability_strategy', {}),
                'components_count': len(structured_data.get('system_components', [])),
                'technology_categories': len(structured_data.get('technology_stack', {})),
                'security_categories': len(structured_data.get('security_measures', []))
            }
        
        # Fallback to simple counting if JSON not available
        return {
            'components_count': architecture_design.count('Component:') + architecture_design.count('Module:'),
            'integration_points': architecture_design.count('API') + architecture_design.count('Integration'),
            'databases_mentioned': architecture_design.count('Database') + architecture_design.count('Storage'),
            'security_measures': architecture_design.count('Security') + architecture_design.count('Authentication'),
            'scalability_features': architecture_design.count('Scale') + architecture_design.count('Performance'),
            'technology_stack_items': len([tech for category in self.technology_stacks.values() for tech in category if tech.lower() in architecture_design.lower()])
        }
    
    def _extract_json_summary(self, analysis: str) -> Dict[str, Any]:
        """Extract JSON summary from agent response"""
        import json
        import re
        
        try:
            # Look for JSON summary section
            json_match = re.search(r'=== JSON SUMMARY ===\s*(\{.*?\})', analysis, re.DOTALL)
            if json_match:
                json_str = json_match.group(1)
                return json.loads(json_str)
            
            # Alternative: Look for any JSON block with architecture data
            json_match = re.search(r'\{.*?"architecture_decisions".*?\}', analysis, re.DOTALL)
            if json_match:
                json_str = json_match.group(0)
                return json.loads(json_str)
                
        except (json.JSONDecodeError, AttributeError) as e:
            self.logger.warning(f"Could not extract JSON summary: {e}")
            
        return {}
    
    def _generate_technology_recommendations(self, functional_requirements: List[str], 
                                           non_functional_requirements: List[str]) -> Dict[str, List[str]]:
        """Generate technology stack recommendations based on requirements"""
        recommendations = {}
        
        # This is a simplified recommendation engine
        # In a real implementation, this would use more sophisticated analysis
        
        req_text = ' '.join(functional_requirements + non_functional_requirements).lower()
        
        # Frontend recommendations
        if any(term in req_text for term in ['web', 'ui', 'frontend', 'interface']):
            recommendations['frontend'] = ['React', 'TypeScript', 'Material-UI']
        
        # Backend recommendations
        if any(term in req_text for term in ['api', 'backend', 'server', 'microservice']):
            recommendations['backend'] = ['Python/FastAPI', 'Node.js/Express', 'Docker']
        
        # Database recommendations
        if any(term in req_text for term in ['data', 'database', 'storage', 'analytics']):
            recommendations['database'] = ['PostgreSQL', 'Redis', 'Elasticsearch']
        
        # Cloud recommendations
        if any(term in req_text for term in ['scale', 'cloud', 'distributed', 'availability']):
            recommendations['cloud'] = ['AWS', 'Kubernetes', 'Load Balancer']
        
        return recommendations
    
    def _calculate_scalability_score(self, non_functional_requirements: List[str]) -> float:
        """Calculate a scalability score based on non-functional requirements"""
        scalability_keywords = ['scale', 'performance', 'load', 'concurrent', 'throughput']
        req_text = ' '.join(non_functional_requirements).lower()
        
        score = sum(1 for keyword in scalability_keywords if keyword in req_text)
        return min(score / len(scalability_keywords), 1.0)
    
    def _extract_security_considerations(self, architecture_design: str) -> List[str]:
        """Extract security considerations from architecture design"""
        security_terms = [
            'authentication', 'authorization', 'encryption', 'ssl/tls',
            'firewall', 'security', 'access control', 'data protection'
        ]
        
        found_considerations = []
        design_lower = architecture_design.lower()
        
        for term in security_terms:
            if term in design_lower:
                found_considerations.append(term)
        
        return found_considerations
    
    def create_deployment_strategy(self, architecture: Dict[str, Any]) -> Dict[str, Any]:
        """Create deployment strategy based on architecture"""
        deployment_prompt = f"""
        Based on the following architecture design, create a comprehensive deployment strategy:
        
        {json.dumps(architecture, indent=2, default=str)}
        
        Include:
        1. Deployment environments (dev, staging, prod)
        2. CI/CD pipeline design
        3. Infrastructure as Code approach
        4. Monitoring and alerting setup
        5. Rollback and recovery procedures
        6. Performance testing strategy
        """
        
        deployment_strategy = self._generate_response(deployment_prompt, self.get_system_prompt())
        
        return {
            'deployment_strategy': deployment_strategy,
            'environments': ['development', 'staging', 'production'],
            'deployment_tools': ['Docker', 'Kubernetes', 'Terraform', 'Jenkins/GitHub Actions']
        }
    
    def _generate_final_solution_document(self, requirements_analysis: str, 
                                         functional_requirements: List[str],
                                         non_functional_requirements: List[str],
                                         constraints: List[str],
                                         architecture_design: str,
                                         tech_recommendations: Dict[str, List[str]],
                                         itsm_recommendations: str,
                                         sla_recommendations: Dict[str, Any],
                                         monitoring_strategy: Dict[str, Any],
                                         guidelines_analysis: str,
                                         architectural_standards: List[str],
                                         design_patterns: List[str],
                                         compliance_requirements: List[str],
                                         project_context: str) -> str:
        """Generate the final comprehensive solution document integrating all agent outputs"""
        
        final_document_prompt = f"""
        Create a comprehensive, professional solution document that integrates all the analysis and recommendations from the multi-agent system:
        
        PROJECT CONTEXT:
        {project_context}
        
        REQUIREMENTS ANALYSIS:
        {requirements_analysis}
        
        FUNCTIONAL REQUIREMENTS:
        {json.dumps(functional_requirements, indent=2) if functional_requirements else 'Not specified'}
        
        NON-FUNCTIONAL REQUIREMENTS:
        {json.dumps(non_functional_requirements, indent=2) if non_functional_requirements else 'Not specified'}
        
        CONSTRAINTS:
        {json.dumps(constraints, indent=2) if constraints else 'Not specified'}
        
        SYSTEM ARCHITECTURE:
        {architecture_design}
        
        TECHNOLOGY RECOMMENDATIONS:
        {json.dumps(tech_recommendations, indent=2) if tech_recommendations else 'Not specified'}
        
        ITSM RECOMMENDATIONS:
        {itsm_recommendations}
        
        SLA RECOMMENDATIONS:
        {json.dumps(sla_recommendations, indent=2) if sla_recommendations else 'Not specified'}
        
        MONITORING STRATEGY:
        {json.dumps(monitoring_strategy, indent=2) if monitoring_strategy else 'Not specified'}
        
        ARCHITECTURAL GUIDELINES:
        {guidelines_analysis if guidelines_analysis else 'No architectural guidelines provided'}
        
        ARCHITECTURAL STANDARDS:
        {json.dumps(architectural_standards, indent=2) if architectural_standards else 'Not specified'}
        
        DESIGN PATTERNS:
        {json.dumps(design_patterns, indent=2) if design_patterns else 'Not specified'}
        
        COMPLIANCE REQUIREMENTS:
        {json.dumps(compliance_requirements, indent=2) if compliance_requirements else 'Not specified'}
        
        Please create a comprehensive, executive-ready solution document that follows architectural guidelines and standards with the following structure:
        
        # {project_context} - Solution Document
        
        ## 1. EXECUTIVE SUMMARY
        - Project overview and business context
        - Key recommendations and architectural decisions
        - Expected benefits and ROI
        - Success criteria and risk assessment
        
        ## 2. BUSINESS REQUIREMENTS
        - Functional requirements summary
        - Non-functional requirements and quality attributes
        - Business constraints and assumptions
        - User stories and acceptance criteria
        
        ## 3. SOLUTION ARCHITECTURE
        - High-level system architecture overview
        - Architectural patterns and design principles
        - System components and their interactions
        - Data architecture and integration patterns
        - Security architecture and compliance
        
        ## 4. TECHNOLOGY STACK
        - Recommended technologies and frameworks
        - Infrastructure and deployment architecture
        - Development tools and platforms
        - Integration technologies and protocols
        
        ## 5. IMPLEMENTATION STRATEGY
        - Development phases and milestones
        - Resource requirements and team structure
        - Timeline and project dependencies
        - Risk mitigation and contingency plans
        
        ## 6. ITSM AND OPERATIONS
        - IT Service Management framework
        - Service level agreements and KPIs
        - Monitoring and alerting strategy
        - Incident and problem management
        - Change and release management
        - Support and maintenance approach
        
        ## 7. DEPLOYMENT AND DEVOPS
        - Deployment strategy and environments
        - CI/CD pipeline design
        - Infrastructure as Code approach
        - Backup and disaster recovery
        
        ## 8. QUALITY ASSURANCE
        - Testing strategy and approaches
        - Quality gates and acceptance criteria
        - Performance testing and optimization
        - Security testing and validation
        
        ## 9. GOVERNANCE AND COMPLIANCE
        - Project governance framework
        - Compliance requirements and controls
        - Data governance and privacy
        - Risk management and mitigation
        
        ## 10. APPENDICES
        - Detailed technical specifications
        - Process workflows and procedures
        - Reference architecture diagrams
        - Glossary and definitions
        
        Format the document professionally with:
        - Clear headings and subheadings
        - Bullet points and numbered lists
        - Technical diagrams descriptions
        - Actionable recommendations
        - Executive-level language where appropriate
        - Technical depth where required
        
        Ensure the document is comprehensive, consistent, and provides a complete roadmap for implementing the solution.
        """
        
        # Generate the final document using the LLM
        final_document = self._generate_response(
            final_document_prompt, 
            "You are a Senior Solution Architect creating a comprehensive solution document that integrates requirements analysis, system architecture, and ITSM recommendations into a cohesive, professional deliverable."
        )
        
        return final_document
