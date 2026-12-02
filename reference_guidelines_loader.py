"""
Reference Guidelines Loader - Utility to load and provide reference guidelines to agents
"""
import os
from typing import Dict, Any, List

class ReferenceGuidelinesLoader:
    """Loads and provides access to reference guidelines from templates/reference.md"""
    
    def __init__(self, template_dir: str = "templates"):
        self.template_dir = template_dir
        self.guidelines = self._load_reference_guidelines()
    
    def _load_reference_guidelines(self) -> Dict[str, str]:
        """Load reference guidelines from templates/reference.md"""
        reference_path = os.path.join(self.template_dir, 'reference.md')
        guidelines = {}
        
        if not os.path.exists(reference_path):
            return guidelines
        
        try:
            with open(reference_path, 'r', encoding='utf-8') as f:
                content = f.read()
            
            # Parse the reference file to extract section instructions
            lines = content.split('\n')
            current_section = None
            current_instructions = []
            
            for line in lines:
                line = line.strip()
                
                # Detect section headers
                if line and (line.startswith('1.') or line.startswith('2.') or line.startswith('3.') or 
                           line.startswith('4.') or line.startswith('5.') or line.startswith('6.') or
                           line.startswith('7.') or line.startswith('8.')):
                    # Save previous section
                    if current_section and current_instructions:
                        guidelines[current_section.lower()] = '\n'.join(current_instructions)
                    
                    # Start new section
                    current_section = line
                    current_instructions = []
                
                # Also detect markdown headers (##)
                elif line.startswith('## '):
                    # Save previous section
                    if current_section and current_instructions:
                        guidelines[current_section.lower()] = '\n'.join(current_instructions)
                    
                    # Start new section
                    current_section = line[3:].strip()  # Remove ## prefix
                    current_instructions = []
                
                # Collect instructions (text in brackets)
                elif line.startswith('[') and line.endswith(']'):
                    instruction = line[1:-1]  # Remove brackets
                    current_instructions.append(instruction)
                
                # Collect technology stack content (lines starting with -)
                elif line.startswith('- ') and current_section and 'technology' in current_section.lower():
                    current_instructions.append(line)
                
                # Collect all content in technology stack section
                elif current_section and 'technology' in current_section.lower() and line and not line.startswith('#'):
                    current_instructions.append(line)
                
                # Also collect descriptive text
                elif line and not line.startswith('#') and len(line) > 30:
                    if any(keyword in line.lower() for keyword in ['describe', 'example', 'purpose', 'overview', 'requirements']):
                        current_instructions.append(line)
            
            # Save last section
            if current_section and current_instructions:
                guidelines[current_section.lower()] = '\n'.join(current_instructions)
            
        except Exception as e:
            print(f"Warning: Could not load reference guidelines: {e}")
        
        return guidelines
    
    def get_requirements_guidelines(self) -> str:
        """Get guidelines specific to requirements analysis"""
        requirements_sections = [
            '2. requirements and prerequisites',
            '2.1 functional requirements', 
            '2.2 non-functional requirements',
            '2.1.1 use cases, user stories and actors',
            '2.1.2 access to functionality',
            '2.1.3 usability and accessibility',
            '2.1.4 group alignment (multi-requirements)',
            '2.1.5 documents and signing',
            '2.1.6 functional logging',
            '2.1.7 reporting and follow-up'
        ]
        
        guidelines_text = []
        for section in requirements_sections:
            if section in self.guidelines:
                guidelines_text.append(f"**{section.title()}:**\n{self.guidelines[section]}")
        
        return '\n\n'.join(guidelines_text)
    
    def get_architecture_guidelines(self) -> str:
        """Get guidelines specific to architecture design"""
        architecture_sections = [
            '3. solution architecture',
            '3.1 general',
            '3.2 logical view - architecture scope',
            '3.3 use case/user story realization',
            '4. data architecture',
            '5. implementation view'
        ]
        
        guidelines_text = []
        for section in architecture_sections:
            if section in self.guidelines:
                guidelines_text.append(f"**{section.title()}:**\n{self.guidelines[section]}")
        
        return '\n\n'.join(guidelines_text)
    
    def get_operations_guidelines(self) -> str:
        """Get guidelines specific to operations and service management"""
        operations_sections = [
            '7. operations and service management',
            '7.1 service management framework',
            '7.2 monitoring strategy',
            '7.3 support and maintenance'
        ]
        
        guidelines_text = []
        for section in operations_sections:
            if section in self.guidelines:
                guidelines_text.append(f"**{section.title()}:**\n{self.guidelines[section]}")
        
        return '\n\n'.join(guidelines_text)
    
    def get_summary_guidelines(self) -> str:
        """Get guidelines for executive summary and overview sections"""
        return """
**Summary Guidelines:**
- Maximum one-page summary with an overview of the project, the architecture, and the solution
- Remember that some people may only read this first page
- Include architecture overview and scope
- Discuss considered alternative solutions if applicable
- Provide motivation for the selected solution
- Summarize what architecture change is introduced by the initiative
- Show how this initiative fits with the future domain target and roadmap
- Ensure it follows Principles, Positionings, Tech Radar, and Guidelines
"""

    def get_technology_stack_guidelines(self) -> Dict[str, Any]:
        """Extract technology stack guidelines from reference.md"""
        tech_guidelines = {
            'frontend_technologies': [],
            'backend_technologies': [],
            'database_technologies': [],
            'infrastructure_technologies': [],
            'integration_technologies': [],
            'security_technologies': [],
            'monitoring_technologies': []
        }
        
        # Look for technology stack section
        tech_section = self.guidelines.get('6. technology stack', '')
        if not tech_section:
            # Fallback: search entire content for technology recommendations
            tech_section = self._search_for_technology_content()
        
        if tech_section:
            # Parse technology recommendations
            lines = tech_section.split('\n')
            for line in lines:
                line = line.strip().lower()
                
                # Frontend technologies
                if any(tech in line for tech in ['react', 'angular', 'vue', 'html', 'css', 'javascript', 'frontend', 'ui']):
                    tech_guidelines['frontend_technologies'].extend(self._extract_technologies_from_line(line))
                
                # Backend technologies
                elif any(tech in line for tech in ['node', 'python', 'java', 'spring', 'api', 'microservices', 'backend', 'server']):
                    tech_guidelines['backend_technologies'].extend(self._extract_technologies_from_line(line))
                
                # Database technologies
                elif any(tech in line for tech in ['mysql', 'postgresql', 'mongodb', 'redis', 'database', 'db', 'storage']):
                    tech_guidelines['database_technologies'].extend(self._extract_technologies_from_line(line))
                
                # Infrastructure technologies
                elif any(tech in line for tech in ['aws', 'azure', 'gcp', 'kubernetes', 'docker', 'cloud', 'infrastructure']):
                    tech_guidelines['infrastructure_technologies'].extend(self._extract_technologies_from_line(line))
                
                # Integration technologies
                elif any(tech in line for tech in ['rest', 'graphql', 'kafka', 'message', 'queue', 'integration', 'api']):
                    tech_guidelines['integration_technologies'].extend(self._extract_technologies_from_line(line))
                
                # Security technologies
                elif any(tech in line for tech in ['security', 'auth', 'oauth', 'jwt', 'ssl', 'tls', 'encryption']):
                    tech_guidelines['security_technologies'].extend(self._extract_technologies_from_line(line))
                
                # Monitoring technologies
                elif any(tech in line for tech in ['monitoring', 'logging', 'metrics', 'prometheus', 'grafana', 'elk']):
                    tech_guidelines['monitoring_technologies'].extend(self._extract_technologies_from_line(line))
        
        return tech_guidelines
    
    def _search_for_technology_content(self) -> str:
        """Search entire reference content for technology-related information"""
        tech_content = []
        for section_name, content in self.guidelines.items():
            if any(keyword in section_name.lower() for keyword in ['technology', 'tech', 'architecture', 'stack']):
                tech_content.append(content)
        return '\n'.join(tech_content)
    
    def _extract_technologies_from_line(self, line: str) -> List[str]:
        """Extract technology names from a line of text"""
        technologies = []
        # Common technology patterns
        tech_patterns = [
            'aws', 'azure', 'gcp', 'kubernetes', 'docker', 'react', 'angular', 'vue',
            'node.js', 'python', 'java', 'spring', 'postgresql', 'mysql', 'mongodb',
            'redis', 'kafka', 'rest', 'graphql', 'oauth', 'jwt', 'prometheus', 'grafana'
        ]
        
        for pattern in tech_patterns:
            if pattern in line:
                technologies.append(pattern.title())
        
        return technologies

# Global instance for easy access
_guidelines_loader = None

def get_guidelines_loader() -> ReferenceGuidelinesLoader:
    """Get the global guidelines loader instance"""
    global _guidelines_loader
    if _guidelines_loader is None:
        _guidelines_loader = ReferenceGuidelinesLoader()
    return _guidelines_loader
