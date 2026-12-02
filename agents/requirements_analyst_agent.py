"""
Requirements Analyst Agent - Analyzes data and extracts business requirements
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

class RequirementsAnalystAgent(BaseAgent):
    """Agent specialized in analyzing data and extracting business requirements"""
    
    def __init__(self, name: str = "RequirementsAnalyst", **kwargs):
        super().__init__(name, **kwargs)
        self.analysis_frameworks = [
            'functional_requirements',
            'non_functional_requirements',
            'user_stories',
            'acceptance_criteria',
            'constraints_assumptions'
        ]
    
    def get_system_prompt(self) -> str:
        # Load reference guidelines for requirements
        try:
            guidelines_loader = get_guidelines_loader()
            requirements_guidelines = guidelines_loader.get_requirements_guidelines()
        except Exception:
            requirements_guidelines = ""
        
        base_prompt = """You are a Requirements Analyst Agent with expertise in business analysis, requirements engineering, and stakeholder management.
        
        Your responsibilities:
        - Analyze collected data to identify business requirements
        - Extract functional, non-functional,security, user stories, constraints, assumptions, dependencies, risks, and requirements traceability
        - Create user stories and acceptance criteria
        - Identify constraints, assumptions, and dependencies
        - Validate requirements for completeness and consistency
        - Prioritize requirements based on business value
        - Communicate requirements clearly to technical teams
        
        Use industry-standard methodologies and best practices for requirements analysis.
        Focus on creating SMART (Specific, Measurable, Achievable, Relevant, Time-bound) requirements.
        """
        
        if requirements_guidelines:
            base_prompt += f"""
        
        IMPORTANT: Follow these specific template guidelines when structuring your analysis:
        
        {requirements_guidelines}
        
        Ensure your output follows the structure and expectations outlined in these guidelines.
        """
        
        return base_prompt
    
    def process(self, input_data: Dict[str, Any]) -> AgentResponse:
        """Process data to extract and analyze requirements"""
        start_time = time.time()
        
        data_summary = input_data.get('data_summary', '')
        raw_data = input_data.get('raw_data', {})
        project_context = input_data.get('project_context', 'General project analysis')
        stakeholders = input_data.get('stakeholders', [])
        
        # Analyze requirements using Gemini
        analysis_prompt = self._create_analysis_prompt(data_summary, raw_data, project_context, stakeholders)
        requirements_analysis = self._generate_response(analysis_prompt, self.get_system_prompt())
        
        # Extract specific requirement categories
        requirements_structure = self._extract_requirements_structure(requirements_analysis)
        
        processing_time = time.time() - start_time
        
        return AgentResponse(
            agent_name=self.name,
            content=requirements_analysis,
            metadata={
                'requirements_structure': requirements_structure,
                'analysis_frameworks_used': self.analysis_frameworks,
                'stakeholder_count': len(stakeholders),
                'data_sources_analyzed': len(raw_data)
            },
            confidence=0.85,
            processing_time=processing_time
        )
    
    def _create_analysis_prompt(self, data_summary: str, raw_data: Dict[str, Any], 
                              project_context: str, stakeholders: List[str]) -> str:
        """Create a comprehensive prompt for requirements analysis"""
        return f"""
        ROLE: You are a Requirements Analyst focusing EXCLUSIVELY on business requirements extraction.
        
        CRITICAL INSTRUCTIONS:
        - Focus ONLY on requirements analysis, NOT on technical architecture or implementation details
        - Avoid technical solution recommendations (leave that for the Architecture Agent)
        - Do NOT include ITSM processes or operational details (leave that for the ITSM Expert)
        - Provide clear, structured requirements that can be used by other agents
        - Use consistent formatting and avoid repetitive content
        
        MISSING DATA HANDLING:
        - If input data is limited or missing, generate requirements based on industry best practices
        - For AWS Landing Zone projects, include standard requirements for account management, security, compliance
        - Use project context to infer likely requirements (e.g., "Example Bank" suggests banking regulations)
        - Generate realistic, enterprise-grade requirements even with minimal input
        - Reference industry standards (ISO 27001, SOX, GDPR) when appropriate
        
        PROJECT CONTEXT:
        {project_context}
        
        STAKEHOLDERS:
        {', '.join(stakeholders) if stakeholders else 'Not specified'}
        
        DATA SUMMARY FROM DATA READER AGENT:
        {data_summary}
        
        RAW DATA SOURCES:
        {json.dumps(list(raw_data.keys()), indent=2) if raw_data else 'No raw data provided'}
        
        Please provide a comprehensive requirements analysis including:
        
        1. FUNCTIONAL REQUIREMENTS:
           - Core system functionality
           - User interactions and workflows
           - Data processing requirements
           - Integration requirements
           - Reporting and analytics needs
        
        2. NON-FUNCTIONAL REQUIREMENTS:
           - Performance requirements
           - Security requirements
           - Scalability requirements
           - Availability and reliability
           - Usability requirements
           - Compliance requirements
        
        3. USER STORIES:
           - Create user stories in the format: "As a [user type], I want [functionality] so that [benefit]"
           - Include acceptance criteria for each story
           - Prioritize stories (High, Medium, Low)
        
        4. CONSTRAINTS AND ASSUMPTIONS:
           - Technical constraints
           - Business constraints
           - Timeline constraints
           - Budget constraints
           - Key assumptions
        
        5. DEPENDENCIES AND RISKS:
           - External dependencies
           - Internal dependencies
           - Risk assessment
           - Mitigation strategies
        
        6. REQUIREMENTS TRACEABILITY:
           - Map requirements to data sources
           - Link requirements to business objectives
        
        FORMAT REQUIREMENTS:
        - Use clear, numbered sections with consistent headings
        - Provide specific, measurable requirements (avoid vague statements)
        - Include priority levels (High/Medium/Low) for all requirements
        - Structure content for easy extraction by document generation systems
        - Avoid technical implementation details or architecture decisions
        
        ANTI-DUPLICATION GUIDELINES:
        - Each requirement should be unique and specific
        - Avoid overlapping with operational/ITSM concerns
        - Focus on WHAT needs to be achieved, not HOW it will be implemented
        - Ensure functional requirements are distinct from non-functional requirements
        
        OUTPUT FORMAT: Provide your response as a structured analysis followed by a JSON summary:
        
        [Your detailed analysis here...]
        
        === JSON SUMMARY ===
        {{
          "functional_requirements": [
            {{"id": "FR-001", "title": "Requirement Title", "description": "Detailed description", "priority": "High", "acceptance_criteria": ["criteria1", "criteria2"]}}
          ],
          "non_functional_requirements": [
            {{"id": "NFR-001", "category": "Performance", "requirement": "Description", "target": "Measurable target", "priority": "High"}}
          ],
          "user_stories": [
            {{"id": "US-001", "role": "User Role", "action": "I want to...", "benefit": "So that...", "priority": "High", "acceptance_criteria": ["criteria1"]}}
          ],
          "constraints": [
            {{"type": "Technical", "description": "Constraint description", "impact": "High"}}
          ],
          "assumptions": [
            {{"id": "AS-001", "description": "Assumption description", "risk_if_false": "Risk description"}}
          ]
        }}
        """
    
    def _extract_requirements_structure(self, analysis: str) -> Dict[str, Any]:
        """Extract structured requirements from the analysis"""
        # Try to extract JSON summary if available
        structured_data = self._extract_json_summary(analysis)
        if structured_data:
            return {
                'functional_requirements': structured_data.get('functional_requirements', []),
                'non_functional_requirements': structured_data.get('non_functional_requirements', []),
                'user_stories': structured_data.get('user_stories', []),
                'constraints': structured_data.get('constraints', []),
                'assumptions': structured_data.get('assumptions', []),
                'functional_requirements_count': len(structured_data.get('functional_requirements', [])),
                'non_functional_requirements_count': len(structured_data.get('non_functional_requirements', [])),
                'user_stories_count': len(structured_data.get('user_stories', [])),
                'constraints_count': len(structured_data.get('constraints', [])),
                'assumptions_count': len(structured_data.get('assumptions', []))
            }
        
        # Fallback to simple counting if JSON not available
        return {
            'functional_requirements_count': analysis.count('FR-') + analysis.count('Functional Requirement'),
            'non_functional_requirements_count': analysis.count('NFR-') + analysis.count('Non-Functional Requirement'),
            'user_stories_count': analysis.count('As a ') + analysis.count('User Story'),
            'constraints_count': analysis.count('Constraint') + analysis.count('Limitation'),
            'assumptions_count': analysis.count('Assumption') + analysis.count('Assume'),
            'dependencies_count': analysis.count('Dependency') + analysis.count('Depends on'),
            'risks_count': analysis.count('Risk') + analysis.count('Potential issue')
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
            
            # Alternative: Look for any JSON block
            json_match = re.search(r'\{.*?"functional_requirements".*?\}', analysis, re.DOTALL)
            if json_match:
                json_str = json_match.group(0)
                return json.loads(json_str)
                
        except (json.JSONDecodeError, AttributeError) as e:
            self.logger.warning(f"Could not extract JSON summary: {e}")
            
        return {}
    
    def validate_requirements(self, requirements: Dict[str, Any]) -> Dict[str, Any]:
        """Validate requirements for completeness and consistency"""
        validation_prompt = f"""
        Review the following requirements for completeness, consistency, and quality:
        
        {json.dumps(requirements, indent=2)}
        
        Please assess:
        1. Completeness - Are all necessary requirements captured?
        2. Consistency - Are there any conflicting requirements?
        3. Clarity - Are requirements clearly stated and unambiguous?
        4. Testability - Can these requirements be verified/tested?
        5. Traceability - Are requirements linked to business needs?
        
        Provide specific feedback and recommendations for improvement.
        """
        
        validation_result = self._generate_response(validation_prompt, self.get_system_prompt())
        
        return {
            'validation_result': validation_result,
            'validation_score': 0.8,  # This could be calculated based on specific criteria
            'recommendations': []
        }
