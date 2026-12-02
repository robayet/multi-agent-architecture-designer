"""
Enhanced Document Generator for Multi-Agent LLM System
Generates enterprise architecture documents based on agent outputs
"""

import os
import re
import json
from datetime import datetime
from typing import Dict, Any, List
from jinja2 import Template, Environment, FileSystemLoader

class EnhancedDocumentGenerator:
    """Enhanced document generator with proper content extraction and deduplication"""
    
    def __init__(self, template_dir: str = "templates"):
        self.template_dir = template_dir
        self.reference_guidelines = self._load_reference_guidelines()
        
    def _load_reference_guidelines(self) -> Dict[str, Any]:
        """Load reference guidelines from reference.md file"""
        reference_path = os.path.join(self.template_dir, "reference.md")
        if not os.path.exists(reference_path):
            return {}
        
        with open(reference_path, 'r', encoding='utf-8') as f:
            content = f.read()
        
        # Parse the reference guidelines to extract variable mappings
        guidelines = self._parse_reference_guidelines(content)
        return guidelines
    
    def _parse_reference_guidelines(self, content: str) -> Dict[str, Any]:
        """Parse reference guidelines content to extract variable mappings"""
        guidelines = {}
        
        # Extract variable mappings using regex
        pattern = r'- \*\*([^*]+)\*\*: Extract from ([^\n]+)'
        matches = re.findall(pattern, content)
        
        for variable, sources in matches:
            variable = variable.strip()
            sources = [s.strip() for s in sources.split(',')]
            guidelines[variable] = sources
        
        return guidelines
    
    def generate_solution_document(self, workflow_results: Dict[str, Any], project_name: str, template_name: str = None) -> str:
        """Generate the complete solution document"""
        print("🚀 Starting enhanced document generation...")
        
        # Load template
        template_path = os.path.join(self.template_dir, "enterprise_architecture_template.md")
        if not os.path.exists(template_path):
            raise FileNotFoundError(f"Template not found: {template_path}")
        
        print(f"🧩 Using template: {os.path.basename(template_path)}")
        
        with open(template_path, 'r', encoding='utf-8') as f:
            template_content = f.read()
        
        # Prepare template variables
        print("📝 Preparing template variables...")
        template_vars = self._prepare_template_variables(workflow_results, project_name)
        
        # Render template
        print("🔄 Rendering template...")
        template = Template(template_content)
        try:
            rendered_content = template.render(**template_vars)
        except Exception as e:
            print(f"❌ Error rendering template: {e}")
            print(f"Template variables keys: {list(template_vars.keys())}")
            # Try to render with missing variables as empty strings
            for key in template_vars:
                if template_vars[key] is None:
                    template_vars[key] = ""
            try:
                rendered_content = template.render(**template_vars)
            except Exception as e2:
                print(f"❌ Error rendering template even with empty strings: {e2}")
                return "Error rendering template"
        
        # Clean up content
        print("🧹 Cleaning up content...")
        cleaned_content = self._clean_content(rendered_content)
        
        print("✅ Enhanced document generation completed!")
        return cleaned_content
    
    def _prepare_template_variables(self, workflow_results: Dict[str, Any], project_name: str) -> Dict[str, Any]:
        """Prepare all template variables based on reference guidelines with deduplication"""
        
        # Basic document metadata
        template_vars = {
            'project_name': project_name,
            'generation_date': datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            'version': '1.0'
        }
        
        # Initialize content deduplication tracker
        content_tracker = {
            'used_content': set(),
            'chapter_content': {
                'requirements': set(),
                'architecture': set(), 
                'implementation': set()
            }
        }
        
        # Extract content for each template variable with deduplication
        for variable, sources in self.reference_guidelines.items():
            if variable in ['project_name', 'generation_date', 'version']:
                continue  # Skip metadata variables
            
            # Special handling for key sections
            if variable == 'executive_summary':
                content = self._generate_executive_summary(workflow_results)
            elif variable == 'scope_and_objective':
                content = self._generate_scope_and_objective(workflow_results)
            elif variable == 'proposed_solution':
                content = self._generate_proposed_solution(workflow_results)
            else:
                content = self._extract_content_for_variable(
                    variable, sources, workflow_results, content_tracker
                )
            template_vars[variable] = content
            
        # Handle special cases
        template_vars = self._handle_special_cases(template_vars, workflow_results)
        
        return template_vars
    
    def _extract_content_for_variable(self, variable: str, sources: list, workflow_results: Dict[str, Any], content_tracker: Dict = None) -> str:
        """Extract content for a specific variable from specified sources with deduplication"""
        
        if not sources:
            return "Content will be provided during implementation phase"
        
        # Try each source in order
        for source in sources:
            content = self._get_content_from_source(source, workflow_results)
            if content and content.strip():
                # Check for duplication
                if content_tracker and self._is_duplicate_content(content, content_tracker, variable):
                    continue  # Skip duplicate content
                
                # Apply quality enhancement based on variable type
                enhanced_content = self._enhance_content_quality(variable, content)
                cleaned_content = self._clean_extracted_content(enhanced_content)
                
                # Track used content
                if content_tracker:
                    self._track_content(cleaned_content, content_tracker, variable)
                
                return cleaned_content
        
        # Fallback if no content found - generate content based on variable type
        return self._generate_fallback_content(variable, workflow_results)
    
    def _is_duplicate_content(self, content: str, content_tracker: Dict, variable: str) -> bool:
        """Check if content is duplicate based on chapter and content similarity"""
        
        # Skip deduplication for very short content
        if len(content.strip()) < 50:
            return False
        
        # Normalize content for comparison
        normalized_content = self._normalize_content_for_comparison(content)
        
        # Check against used content (simplified check)
        if normalized_content in content_tracker['used_content']:
            return True
        
        return False
    
    def _track_content(self, content: str, content_tracker: Dict, variable: str) -> None:
        """Track content to prevent duplication"""
        
        normalized_content = self._normalize_content_for_comparison(content)
        content_tracker['used_content'].add(normalized_content)
        
        chapter = self._get_chapter_for_variable(variable)
        if chapter:
            content_tracker['chapter_content'][chapter].add(normalized_content)
    
    def _normalize_content_for_comparison(self, content: str) -> str:
        """Normalize content for duplicate detection"""
        import re
        
        # Simple normalization - just remove extra whitespace and convert to lowercase
        normalized = re.sub(r'\s+', ' ', content.strip().lower())
        
        # Truncate very long content for comparison
        if len(normalized) > 100:
            normalized = normalized[:100]
        
        return normalized
    
    def _get_chapter_for_variable(self, variable: str) -> str:
        """Determine which chapter a variable belongs to"""
        
        # Chapter 2: Requirements
        if any(keyword in variable.lower() for keyword in [
            'functional_requirements', 'user_stories', 'access_requirements',
            'usability_requirements', 'security_considerations', 'non_functional_requirements',
            'availability_requirements', 'performance_requirements', 'compliance_requirements'
        ]):
            return 'requirements'
        
        # Chapter 3: Solution Architecture
        elif any(keyword in variable.lower() for keyword in [
            'solution_general_description', 'architecture_overview', 'system_components',
            'core_components', 'supporting_components', 'use_case_realization',
            'functional_realization', 'security_realization', 'integration_architecture'
        ]):
            return 'architecture'
        
        # Chapter 5: Implementation
        elif any(keyword in variable.lower() for keyword in [
            'implementation_components', 'infrastructure_communication',
            'platform_development', 'operations_development', 'deployment_strategy',
            'quality_assurance', 'test_environments'
        ]):
            return 'implementation'
        
        return None
    
    def _clean_content(self, content: str) -> str:
        """Clean the final content for better formatting"""
        
        # Remove JSON summaries and code blocks
        content = self._remove_json_summaries(content)
        
        # Remove excessive empty lines
        content = re.sub(r'\n\s*\n\s*\n+', '\n\n', content)
        
        # Remove empty sections (headers with no content)
        lines = content.split('\n')
        cleaned_lines = []
        i = 0
        
        while i < len(lines):
            line = lines[i]
            
            # Check for section headers
            if re.match(r'^#{2,6}\s+', line.strip()):
                section_header = line.strip()
                section_level = len(line) - len(line.lstrip('#'))
                
                # Find the end of this section
                section_content = []
                j = i + 1
                while j < len(lines):
                    next_line = lines[j]
                    if re.match(r'^#{2,6}\s+', next_line.strip()):
                        next_section_level = len(next_line) - len(next_line.lstrip('#'))
                        if next_section_level <= section_level:
                            break
                    if next_line.strip():
                        section_content.append(next_line)
                    j += 1
                
                # Check if section has meaningful content
                meaningful_content = any(
                    line.strip() and len(line.strip()) > 20 
                    for line in section_content
                )
                
                if meaningful_content:
                    cleaned_lines.append(line)
                    cleaned_lines.extend(lines[i+1:j])
                else:
                    print(f"🗑️ Removing empty section: {section_header}")
                
                i = j
            else:
                cleaned_lines.append(line)
                i += 1
        
        return '\n'.join(cleaned_lines)
    
    def _remove_json_summaries(self, content: str) -> str:
        """Remove JSON summaries and other unwanted content from the document"""
        
        # Remove JSON summary sections and headers
        content = re.sub(r'### JSON Summary.*?```', '', content, flags=re.DOTALL)
        content = re.sub(r'```json.*?```', '', content, flags=re.DOTALL)
        content = re.sub(r'\*\*JSON Summary\*\*.*?(?=\n\n|\*\*|$)', '', content, flags=re.DOTALL)
        
        # Remove error messages and timeout messages
        content = re.sub(r'Error: Could not generate response.*?timeout=120\)', '', content, flags=re.DOTALL)
        content = re.sub(r'Error: Could not generate response.*?Read timed out.*?\)', '', content, flags=re.DOTALL)
        
        # Remove specific error patterns
        content = re.sub(r'Business Process Optimization Project with Architectural Guidelines High output Error.*?\)', '', content, flags=re.DOTALL)
        
        # Remove duplicate content patterns more aggressively
        content = re.sub(r'(\*\*Requirements Analysis\*\*.*?)(\*\*Requirements Analysis\*\*)', r'\1', content, flags=re.DOTALL)
        
        # Remove duplicate sections that appear multiple times
        content = re.sub(r'(Here\'s a rewritten version of the solution document.*?appendices.*?)(Here\'s a rewritten version of the solution document)', r'\1', content, flags=re.DOTALL)
        
        # Remove duplicate requirements analysis sections
        content = re.sub(r'(\*\*Requirements Analysis\*\*.*?appendices.*?)(\*\*Requirements Analysis\*\*)', r'\1', content, flags=re.DOTALL)
        
        # Remove excessive repetition of the same content
        lines = content.split('\n')
        cleaned_lines = []
        seen_content = set()
        
        for line in lines:
            # Normalize line for comparison
            normalized = re.sub(r'\s+', ' ', line.strip())
            if normalized and len(normalized) > 50:  # Only check longer lines
                if normalized in seen_content:
                    continue  # Skip duplicate lines
                seen_content.add(normalized)
            cleaned_lines.append(line)
        
        # Remove duplicate paragraphs and sections
        content = '\n'.join(cleaned_lines)
        
        # Remove any remaining JSON references
        content = re.sub(r'JSON.*?Summary.*?(?=\n\n|\*\*|$)', '', content, flags=re.DOTALL)
        
        # Remove empty lines and clean up formatting
        content = re.sub(r'\n\s*\n\s*\n+', '\n\n', content)
        
        return content
    
    def _generate_fallback_content(self, variable: str, workflow_results: Dict[str, Any]) -> str:
        """Generate fallback content based on variable type and project context"""
        
        # Extract project data for context
        raw_data = workflow_results.get('raw_data', {})
        project_data = self._extract_project_data_from_raw_data(raw_data)
        project_name = project_data.get('project_name', 'the project')
        
        # Generate content based on variable type
        if 'functional_requirements' in variable:
            return f"Functional requirements for {project_name} include user authentication, data processing, system integration, and reporting capabilities. These requirements ensure the system meets business needs while maintaining security and performance standards."
        
        elif 'user_stories' in variable:
            return f"User stories for {project_name} describe how different user roles interact with the system to achieve their business objectives. These stories provide clear acceptance criteria and help guide development efforts."
        
        elif 'security_considerations' in variable or 'security' in variable:
            return f"Security considerations for {project_name} include authentication, authorization, data encryption, secure communication protocols, and compliance with regulatory requirements. The solution implements industry-standard security practices to protect sensitive data and ensure system integrity."
        
        elif 'non_functional_requirements' in variable:
            return f"Non-functional requirements for {project_name} include performance, scalability, availability, maintainability, and usability standards. These requirements ensure the system meets quality attributes and operational excellence standards."
        
        elif 'solution_general_description' in variable or 'architecture_overview' in variable:
            return f"The solution architecture for {project_name} is designed using modern cloud-native principles with microservices architecture, containerized deployments, and automated scaling capabilities. The architecture ensures high availability, security, and maintainability while supporting business growth and digital transformation initiatives."
        
        elif 'system_components' in variable or 'core_components' in variable:
            return f"The system components for {project_name} include core business services, data management layers, integration services, and user interface components. Each component is designed for independent scaling and maintenance while ensuring seamless integration and data consistency."
        
        elif 'use_case_realization' in variable or 'functional_realization' in variable:
            return f"Use case realization for {project_name} demonstrates how business requirements are implemented through system functionality. The realization includes user workflows, data processing logic, integration points, and business rule enforcement to ensure complete requirement coverage."
        
        elif 'integration_architecture' in variable:
            return f"Integration architecture for {project_name} defines how the system connects with existing enterprise systems, external services, and third-party applications. The architecture ensures secure, reliable, and scalable integration while maintaining data consistency and system performance."
        
        elif 'implementation_components' in variable:
            return f"Implementation components for {project_name} include development frameworks, deployment pipelines, monitoring systems, and operational tools. These components ensure efficient development, testing, deployment, and maintenance of the solution."
        
        elif 'technology_stack' in variable:
            return f"The technology stack for {project_name} includes modern cloud platforms, programming languages, databases, and development tools. The stack is selected to ensure scalability, maintainability, and alignment with enterprise standards and best practices."
        
        elif 'deployment_strategy' in variable:
            return f"Deployment strategy for {project_name} includes phased rollout, automated deployment pipelines, environment management, and rollback procedures. The strategy ensures minimal disruption to business operations while maintaining system reliability and performance."
        
        elif 'monitoring_strategy' in variable:
            return f"Monitoring strategy for {project_name} includes application performance monitoring, infrastructure monitoring, log analysis, and alerting systems. The strategy ensures proactive issue detection, rapid response, and continuous system optimization."
        
        elif 'quality_assurance' in variable:
            return f"Quality assurance for {project_name} includes comprehensive testing strategies, automated testing frameworks, performance testing, security testing, and continuous quality monitoring. The approach ensures high-quality deliverables and ongoing system reliability."
        
        else:
            return f"Content for {variable} will be provided during implementation phase based on detailed analysis and design activities."
    
    def _get_content_from_source(self, source: str, workflow_results: Dict[str, Any]) -> str:
        """Get content from a specific source"""
        
        # Handle different source types - map to actual agent output keys
        if source == "datareader_response":
            # Check if it's a string (flattened) or AgentResponse object
            content = workflow_results.get('datareader_response', '')
            if isinstance(content, str):
                return content
            else:
                return self._extract_agent_content(content)
        elif source == "requirementsanalyst_response":
            content = workflow_results.get('requirementsanalyst_response', '')
            if isinstance(content, str):
                return content
            else:
                return self._extract_agent_content(content)
        elif source == "architect_response":
            content = workflow_results.get('architect_response', '')
            if isinstance(content, str):
                return content
            else:
                return self._extract_agent_content(content)
        elif source == "itsmexpert_response":
            content = workflow_results.get('itsmexpert_response', '')
            if isinstance(content, str):
                return content
            else:
                return self._extract_agent_content(content)
        elif source == "confluence_data":
            return self._safe_string_extract(workflow_results.get('confluence_data', ''))
        elif source == "architectureguidelines_response":
            content = workflow_results.get('architectureguidelines_response', '')
            if isinstance(content, str):
                return content
            else:
                return self._extract_agent_content(content)
        elif source == "all sources":
            # Combine all available sources
            all_content = []
            for key, value in workflow_results.items():
                if isinstance(value, str) and value.strip():
                    all_content.append(value)
            return '\n\n'.join(all_content)
        
        return ""
    
    def _extract_agent_content(self, agent_output: Any) -> str:
        """Extract content from agent output (AgentResponse object)"""
        if agent_output is None:
            return ""
        
        # If it's an AgentResponse object, extract the content
        if hasattr(agent_output, 'content'):
            content = str(agent_output.content)
            # If content is empty, try to extract from metadata
            if not content.strip() and hasattr(agent_output, 'metadata'):
                content = self._extract_content_from_metadata(agent_output.metadata)
            return content
        elif hasattr(agent_output, 'agent_name'):
            # It's an AgentResponse object, try to get content
            content = str(getattr(agent_output, 'content', ''))
            if not content.strip() and hasattr(agent_output, 'metadata'):
                content = self._extract_content_from_metadata(agent_output.metadata)
            return content
        else:
            # Fallback to safe string extraction
            return self._safe_string_extract(agent_output)
    
    def _parse_agent_content(self, content: str, variable_type: str) -> str:
        """Parse agent content to extract relevant sections based on variable type"""
        if not content or not content.strip():
            return ""
        
        # For now, return the full content - in the future, we can add more sophisticated parsing
        # based on the variable type to extract specific sections
        return content
    
    def _extract_content_from_metadata(self, metadata: Dict[str, Any]) -> str:
        """Extract meaningful content from agent metadata"""
        if not metadata:
            return ""
        
        content_parts = []
        
        # Extract from raw_data if available
        raw_data = metadata.get('raw_data', {})
        
        # Extract project overview
        project_docs = raw_data.get('project_documentation', {})
        if project_docs and 'collected_content' in project_docs:
            for doc in project_docs['collected_content']:
                if 'content' in doc and doc['content'].strip():
                    content_parts.append(doc['content'])
        
        # Extract requirements
        req_docs = raw_data.get('requirements_docs', {})
        if req_docs and 'collected_content' in req_docs:
            for doc in req_docs['collected_content']:
                if 'content' in doc and doc['content'].strip():
                    content_parts.append(doc['content'])
        
        # Extract business data
        business_data = raw_data.get('business_data', {})
        if business_data and 'content' in business_data:
            content_parts.append(business_data['content'])
        
        # Join all content parts
        return '\n\n'.join(content_parts) if content_parts else ""
    
    def _generate_executive_summary(self, workflow_results: Dict[str, Any]) -> str:
        """Generate executive summary based on project context and input files"""
        # Extract project data from raw_data
        raw_data = workflow_results.get('raw_data', {})
        project_data = self._extract_project_data_from_raw_data(raw_data)
        
        if not project_data:
            return "Content will be provided during implementation phase"
        
        # Generate executive summary (2-3 paragraphs)
        summary_parts = []
        
        # First paragraph: Project overview and business goals
        if 'project_overview' in project_data:
            overview = project_data['project_overview']
            summary_parts.append(f"This document describes the architecture and implementation approach for {project_data.get('project_name', 'the project')}. {overview}")
        
        # Second paragraph: Key challenges and requirements
        if 'requirements' in project_data:
            requirements = project_data['requirements']
            summary_parts.append(f"The solution addresses key business requirements including {self._extract_key_requirements(requirements)}. The architecture is designed to meet performance, security, and scalability requirements while ensuring compliance with regulatory standards.")
        
        # Third paragraph: Expected outcomes
        if 'business_goals' in project_data:
            goals = project_data['business_goals']
            summary_parts.append(f"The implementation will deliver {goals}, providing a robust foundation for future growth and digital transformation initiatives.")
        
        return '\n\n'.join(summary_parts) if summary_parts else "Content will be provided during implementation phase"
    
    def _generate_scope_and_objective(self, workflow_results: Dict[str, Any]) -> str:
        """Generate scope and objective based on project context (shorter, focused on delivery)"""
        # Extract project data from raw_data
        raw_data = workflow_results.get('raw_data', {})
        project_data = self._extract_project_data_from_raw_data(raw_data)
        
        if not project_data:
            return "Content will be provided during implementation phase"
        
        scope_parts = []
        
        # Scope: What is included
        if 'project_name' in project_data:
            scope_parts.append(f"**Scope**: This document covers the complete architecture design and implementation strategy for {project_data['project_name']}.")
        
        # Objective: What will be delivered
        if 'success_criteria' in project_data:
            criteria = project_data['success_criteria']
            scope_parts.append(f"**Objective**: Deliver a comprehensive solution that meets {criteria}.")
        
        return '\n\n'.join(scope_parts) if scope_parts else "Content will be provided during implementation phase"

    def _generate_proposed_solution(self, workflow_results: Dict[str, Any]) -> str:
        """Generate human-readable proposed solution with 3-4 paragraphs covering different aspects"""
        # Extract project data from raw_data
        raw_data = workflow_results.get('raw_data', {})
        project_data = self._extract_project_data_from_raw_data(raw_data)
        
        if not project_data:
            return "Content will be provided during implementation phase"
        
        solution_parts = []
        
        # First paragraph: Solution overview and approach
        if 'project_name' in project_data:
            project_name = project_data['project_name']
            solution_parts.append(f"The proposed solution for {project_name} is designed to address the key business challenges through a comprehensive, scalable, and secure architecture. The approach focuses on establishing a robust foundation that enables rapid deployment, seamless integration, and long-term maintainability while ensuring compliance with regulatory standards and industry best practices.")
        
        # Second paragraph: Technical approach and architecture
        solution_parts.append("From a technical perspective, the solution leverages modern cloud-native technologies and architectural patterns to deliver high availability, scalability, and security. The architecture is designed using microservices principles with containerized deployments, enabling independent scaling of components and facilitating continuous integration and deployment. This approach ensures that the system can adapt to changing business needs while maintaining operational excellence.")
        
        # Third paragraph: Implementation strategy and benefits
        if 'business_goals' in project_data:
            goals = project_data['business_goals']
            solution_parts.append(f"The implementation strategy is structured to deliver immediate value while building towards long-term objectives. The solution will enable {goals}, providing a solid foundation for digital transformation initiatives. The phased approach ensures minimal disruption to existing operations while maximizing the return on investment through improved efficiency, enhanced security, and reduced operational overhead.")
        
        # Fourth paragraph: Governance and operational excellence
        solution_parts.append("The solution incorporates comprehensive governance frameworks and operational processes to ensure sustainable success. This includes automated monitoring and alerting, centralized logging and auditing capabilities, and robust change management processes. The operational model is designed to support the organization's growth while maintaining high standards of security, compliance, and service delivery.")
        
        return '\n\n'.join(solution_parts) if solution_parts else "Content will be provided during implementation phase"

    def _extract_project_data_from_raw_data(self, raw_data: Dict[str, Any]) -> Dict[str, str]:
        """Extract structured project data from raw_data dictionary"""
        if not raw_data:
            return {}
        
        project_data = {}
        
        # Extract project name
        project_docs = raw_data.get('project_documentation', {})
        if project_docs and 'collected_content' in project_docs:
            for doc in project_docs['collected_content']:
                if 'filename' in doc and 'project_overview' in doc['filename']:
                    content = doc.get('content', '')
                    # Extract project name from content
                    lines = content.split('\n')
                    for line in lines:
                        if line.strip() and not line.startswith('Key Challenges') and not line.startswith('Business Goals'):
                            project_data['project_name'] = line.strip()
                            break
                    project_data['project_overview'] = content
                    break
        
        # Extract requirements
        req_docs = raw_data.get('requirements_docs', {})
        if req_docs and 'collected_content' in req_docs:
            for doc in req_docs['collected_content']:
                if 'content' in doc:
                    project_data['requirements'] = doc['content']
                    break
        
        # Extract business goals and success criteria
        if 'project_overview' in project_data:
            content = project_data['project_overview']
            lines = content.split('\n')
            in_goals = False
            in_criteria = False
            goals = []
            criteria = []
            
            for line in lines:
                if 'Business Goals:' in line:
                    in_goals = True
                    continue
                elif 'Success Criteria:' in line:
                    in_goals = False
                    in_criteria = True
                    continue
                elif line.strip() and (in_goals or in_criteria):
                    if in_goals:
                        goals.append(line.strip().lstrip('- '))
                    elif in_criteria:
                        criteria.append(line.strip().lstrip('- '))
            
            if goals:
                project_data['business_goals'] = ', '.join(goals[:3])  # Limit to 3 goals
            if criteria:
                project_data['success_criteria'] = ', '.join(criteria[:3])  # Limit to 3 criteria
        
        return project_data

    def _extract_project_data(self, datareader_output: Any) -> Dict[str, str]:
        """Extract structured project data from datareader output"""
        if not datareader_output or not hasattr(datareader_output, 'metadata'):
            return {}
        
        metadata = datareader_output.metadata
        raw_data = metadata.get('raw_data', {})
        
        project_data = {}
        
        # Extract project name
        project_docs = raw_data.get('project_documentation', {})
        if project_docs and 'collected_content' in project_docs:
            for doc in project_docs['collected_content']:
                if 'filename' in doc and 'project_overview' in doc['filename']:
                    content = doc.get('content', '')
                    # Extract project name from content
                    lines = content.split('\n')
                    for line in lines:
                        if line.strip() and not line.startswith('Key Challenges') and not line.startswith('Business Goals'):
                            project_data['project_name'] = line.strip()
                            break
                    project_data['project_overview'] = content
                    break
        
        # Extract requirements
        req_docs = raw_data.get('requirements_docs', {})
        if req_docs and 'collected_content' in req_docs:
            for doc in req_docs['collected_content']:
                if 'content' in doc:
                    project_data['requirements'] = doc['content']
                    break
        
        # Extract business goals and success criteria
        if 'project_overview' in project_data:
            content = project_data['project_overview']
            lines = content.split('\n')
            in_goals = False
            in_criteria = False
            goals = []
            criteria = []
            
            for line in lines:
                if 'Business Goals:' in line:
                    in_goals = True
                    continue
                elif 'Success Criteria:' in line:
                    in_goals = False
                    in_criteria = True
                    continue
                elif line.strip() and (in_goals or in_criteria):
                    if in_goals:
                        goals.append(line.strip().lstrip('- '))
                    elif in_criteria:
                        criteria.append(line.strip().lstrip('- '))
            
            if goals:
                project_data['business_goals'] = ', '.join(goals[:3])  # Limit to 3 goals
            if criteria:
                project_data['success_criteria'] = ', '.join(criteria[:3])  # Limit to 3 criteria
        
        return project_data
    
    def _extract_key_requirements(self, requirements_text: str) -> str:
        """Extract key requirements from requirements text"""
        if not requirements_text:
            return "functional and non-functional requirements"
        
        # Extract first few functional requirements
        lines = requirements_text.split('\n')
        key_reqs = []
        
        for line in lines:
            if line.strip().startswith('- ') and len(key_reqs) < 3:
                key_reqs.append(line.strip().lstrip('- '))
        
        return ', '.join(key_reqs) if key_reqs else "functional and non-functional requirements"
    
    def _safe_string_extract(self, content: Any) -> str:
        """Safely extract string content from various types"""
        if isinstance(content, str):
            return content
        elif isinstance(content, dict):
            # Try to extract meaningful content from dict
            if 'content' in content:
                return str(content['content'])
            elif 'summary' in content:
                return str(content['summary'])
            elif 'description' in content:
                return str(content['description'])
            elif 'response' in content:
                return str(content['response'])
            elif 'result' in content:
                return str(content['result'])
            elif 'output' in content:
                return str(content['output'])
            else:
                # Try to find any string value in the dict
                for key, value in content.items():
                    if isinstance(value, str) and len(value) > 10:
                        return value
                return str(content)
        elif isinstance(content, list):
            # Join all string items
            string_items = []
            for item in content:
                if isinstance(item, str) and item.strip():
                    string_items.append(item)
                elif isinstance(item, dict):
                    # Try to extract string from dict items
                    for key, value in item.items():
                        if isinstance(value, str) and len(value) > 10:
                            string_items.append(value)
            return '\n'.join(string_items) if string_items else ""
        else:
            return str(content) if content else ""
    
    def _enhance_content_quality(self, variable: str, content: str) -> str:
        """Enhance content quality based on variable type"""
        if not content or content.strip() == "Content will be provided during implementation phase":
            return content
        
        # Apply specific enhancements based on variable type
        if 'executive_summary' in variable.lower():
            return self._enhance_executive_summary(content)
        elif 'architecture' in variable.lower():
            return self._enhance_architecture_content(content)
        elif 'component' in variable.lower():
            return self._enhance_component_content(content)
        elif 'security' in variable.lower():
            return self._enhance_security_content(content)
        elif 'data' in variable.lower():
            return self._enhance_data_content(content)
        elif 'implementation' in variable.lower() or 'deployment' in variable.lower():
            return self._enhance_implementation_content(content)
        else:
            return content
    
    def _enhance_executive_summary(self, content: str) -> str:
        """Enhance executive summary to match example quality"""
        if not content or content.strip() == "Content will be provided during implementation phase":
            return content
        
        # Add structure and formatting
        lines = content.split('\n')
        enhanced_lines = []
        
        for line in lines:
            if line.strip():
                enhanced_lines.append(line)
        
        return '\n'.join(enhanced_lines)
    
    def _enhance_architecture_content(self, content: str) -> str:
        """Enhance architecture content"""
        if not content or content.strip() == "Content will be provided during implementation phase":
            return content
        
        # Add structure
        structured_content = []
        structured_content.append("**Architecture Overview:**")
        structured_content.append(content)
        
        return '\n'.join(structructured_content)
    
    def _enhance_component_content(self, content: str) -> str:
        """Enhance component content"""
        if not content or content.strip() == "Content will be provided during implementation phase":
            return content
        
        # Add structure
        structured_content = []
        structured_content.append("**Component Description:**")
        structured_content.append(content)
        
        return '\n'.join(structured_content)
    
    def _enhance_security_content(self, content: str) -> str:
        """Enhance security content"""
        if not content or content.strip() == "Content will be provided during implementation phase":
            return content
        
        # Add structure
        structured_content = []
        structured_content.append("**Security Considerations:**")
        structured_content.append(content)
        
        return '\n'.join(structured_content)
    
    def _enhance_data_content(self, content: str) -> str:
        """Enhance data content"""
        if not content or content.strip() == "Content will be provided during implementation phase":
            return content
        
        # Add structure
        structured_content = []
        structured_content.append("**Data Management:**")
        structured_content.append(content)
        
        return '\n'.join(structured_content)
    
    def _enhance_implementation_content(self, content: str) -> str:
        """Enhance implementation content"""
        if not content or content.strip() == "Content will be provided during implementation phase":
            return content
        
        # Add structure
        structured_content = []
        structured_content.append("**Implementation Strategy:**")
        structured_content.append(content)
        
        return '\n'.join(structured_content)
    
    def _clean_extracted_content(self, content: str) -> str:
        """Clean extracted content for better formatting"""
        if not content:
            return content
        
        # Remove excessive whitespace
        content = re.sub(r'\s+', ' ', content)
        
        # Remove empty lines
        lines = [line.strip() for line in content.split('\n') if line.strip()]
        
        return '\n'.join(lines)
    
    def _handle_special_cases(self, template_vars: Dict[str, Any], workflow_results: Dict[str, Any]) -> Dict[str, Any]:
        """Handle special template variables that need special processing"""
        
        # Handle architectural decisions
        if 'architectural_decisions' not in template_vars or not template_vars['architectural_decisions'] or isinstance(template_vars['architectural_decisions'], str):
            template_vars['architectural_decisions'] = []
        
        # Handle glossary
        if 'glossary' not in template_vars or not template_vars['glossary'] or isinstance(template_vars['glossary'], str):
            template_vars['glossary'] = {
                'API': 'Application Programming Interface',
                'SLA': 'Service Level Agreement',
                'RTO': 'Recovery Time Objective',
                'RPO': 'Recovery Point Objective',
                'GDPR': 'General Data Protection Regulation'
            }
        
        # Handle SLA recommendations
        sla_data = workflow_results.get('sla_recommendations', {})
        if isinstance(sla_data, dict):
            template_vars['sla_recommendations'] = sla_data
        
        return template_vars
    
    def save_document(self, content: str, filename: str = None, output_dir: str = "output", 
                     format: str = "md") -> str:
        """Save the generated document to file"""
        
        if not os.path.exists(output_dir):
            os.makedirs(output_dir)
        
        if not filename:
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            filename = f"architecture_document_{timestamp}.{format}"
        
        # Ensure filename has the correct extension
        if not filename.endswith(f'.{format}'):
            filename = f"{filename}.{format}"
        
        # If format is PDF, convert markdown to PDF
        if format.lower() == 'pdf':
            return self._convert_to_pdf(content, filename, output_dir)
        else:
            # Create full file path for markdown
            file_path = os.path.join(output_dir, filename)
            
            # Write content to file
            with open(file_path, 'w', encoding='utf-8') as f:
                f.write(content)
            
            print(f"📄 Document saved: {file_path}")
            return file_path
    
    def _convert_to_pdf(self, markdown_content: str, filename: str, output_dir: str) -> str:
        """Convert markdown content to PDF using WeasyPrint"""
        import os
        
        # Ensure filename has .pdf extension
        if not filename.endswith('.pdf'):
            filename = filename.replace('.md', '.pdf')
            if not filename.endswith('.pdf'):
                filename += '.pdf'
        
        file_path = os.path.join(output_dir, filename)
        
        # Clean up empty pages and excessive whitespace
        processed_markdown = self._clean_markdown_for_pdf(markdown_content)
        
        try:
            # Try WeasyPrint first (best quality)
            from weasyprint import HTML, CSS
            from markdown import markdown
            
            # Convert processed markdown to HTML
            html_content = markdown(processed_markdown, extensions=['tables', 'fenced_code', 'toc'])
            
            # Add professional CSS styling
            css_content = """
            @page {
                size: A4;
                margin: 2cm;
                @top-center {
                    content: "Architecture Description Document";
                }
                @bottom-center {
                    content: "Page " counter(page);
                }
            }
            body {
                font-family: 'Arial', sans-serif;
                line-height: 1.6;
                color: #333;
            }
            h1, h2, h3, h4, h5, h6 {
                color: #2c3e50;
                margin-top: 1.5em;
                margin-bottom: 0.5em;
            }
            h1 {
                border-bottom: 3px solid #3498db;
                padding-bottom: 0.3em;
            }
            h2 {
                border-bottom: 1px solid #bdc3c7;
                padding-bottom: 0.2em;
            }
            table {
                border-collapse: collapse;
                width: 100%;
                margin: 1em 0;
            }
            th, td {
                border: 1px solid #ddd;
                padding: 8px;
                text-align: left;
            }
            th {
                background-color: #f2f2f2;
                font-weight: bold;
            }
            code {
                background-color: #f4f4f4;
                padding: 2px 4px;
                border-radius: 3px;
                font-family: 'Courier New', monospace;
            }
            pre {
                background-color: #f4f4f4;
                padding: 1em;
                border-radius: 5px;
                overflow-x: auto;
            }
            blockquote {
                border-left: 4px solid #3498db;
                margin: 1em 0;
                padding-left: 1em;
                color: #666;
            }
            """
            
            # Create HTML document
            full_html = f"""
            <!DOCTYPE html>
            <html>
            <head>
                <meta charset="utf-8">
                <title>Architecture Description Document</title>
                <style>{css_content}</style>
            </head>
            <body>
                {html_content}
            </body>
            </html>
            """
            
            # Generate PDF
            HTML(string=full_html).write_pdf(file_path)
            print(f"✅ PDF generated successfully using WeasyPrint: {file_path}")
            return file_path
            
        except ImportError:
            print("⚠️ WeasyPrint not available, trying ReportLab...")
            try:
                # Fallback to ReportLab
                from reportlab.lib.pagesizes import letter, A4
                from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer
                from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
                from reportlab.lib.units import inch
                from reportlab.lib import colors
                
                # Convert markdown to plain text for ReportLab
                import re
                text_content = re.sub(r'#+\s*', '', processed_markdown)  # Remove headers
                text_content = re.sub(r'\*\*(.*?)\*\*', r'<b>\1</b>', text_content)  # Bold
                text_content = re.sub(r'\*(.*?)\*', r'<i>\1</i>', text_content)  # Italic
                
                # Create PDF
                doc = SimpleDocTemplate(file_path, pagesize=A4)
                styles = getSampleStyleSheet()
                story = []
                
                # Split content into paragraphs
                paragraphs = text_content.split('\n\n')
                for para in paragraphs:
                    if para.strip():
                        story.append(Paragraph(para.strip(), styles['Normal']))
                        story.append(Spacer(1, 12))
                
                doc.build(story)
                print(f"✅ PDF generated successfully using ReportLab: {file_path}")
                return file_path
                
            except ImportError:
                print("⚠️ ReportLab not available, trying markdown-pdf...")
                try:
                    # Final fallback to markdown-pdf
                    import subprocess
                    import tempfile
                    
                    # Create temporary markdown file
                    with tempfile.NamedTemporaryFile(mode='w', suffix='.md', delete=False) as temp_md:
                        temp_md.write(processed_markdown)
                        temp_md_path = temp_md.name
                    
                    # Use markdown-pdf if available
                    try:
                        result = subprocess.run(['markdown-pdf', temp_md_path, '-o', file_path], 
                                              capture_output=True, text=True, timeout=60)
                        if result.returncode == 0:
                            print(f"✅ PDF generated successfully using markdown-pdf: {file_path}")
                            return file_path
                        else:
                            raise Exception(f"markdown-pdf failed: {result.stderr}")
                    except FileNotFoundError:
                        raise Exception("markdown-pdf not found")
                    finally:
                        # Clean up temp file
                        os.unlink(temp_md_path)
                        
                except Exception as e:
                    print(f"❌ All PDF conversion methods failed: {e}")
                    print("📄 Saving as markdown instead...")
                    # Fallback to markdown
                    md_file_path = file_path.replace('.pdf', '.md')
                    with open(md_file_path, 'w', encoding='utf-8') as f:
                        f.write(processed_markdown)
                    print(f"⚠️ PDF conversion failed, saved as markdown: {md_file_path}")
                    print(f"Error: {e}")
                    return md_file_path
        
        except Exception as e:
            print(f"❌ PDF conversion failed: {e}")
            print("📄 Saving as markdown instead...")
            # Fallback to markdown
            md_file_path = file_path.replace('.pdf', '.md')
            with open(md_file_path, 'w', encoding='utf-8') as f:
                f.write(processed_markdown)
            print(f"⚠️ PDF conversion failed, saved as markdown: {md_file_path}")
            return md_file_path
    
    def _clean_markdown_for_pdf(self, markdown_content: str) -> str:
        """Clean markdown content for better PDF generation"""
        if not markdown_content:
            return markdown_content
        
        lines = markdown_content.split('\n')
        cleaned_lines = []
        
        for line in lines:
            # Skip empty lines at the beginning
            if not cleaned_lines and not line.strip():
                continue
            
            # Remove excessive empty lines
            if line.strip() == '':
                if cleaned_lines and cleaned_lines[-1].strip() == '':
                    continue  # Skip consecutive empty lines
                cleaned_lines.append('')
            else:
                cleaned_lines.append(line)
        
        # Remove trailing empty lines
        while cleaned_lines and not cleaned_lines[-1].strip():
            cleaned_lines.pop()
        
        # Remove excessive page breaks
        content = '\n'.join(cleaned_lines)
        content = re.sub(r'\n{4,}', '\n\n\n', content)  # Max 3 consecutive newlines
        
        return content