"""
Multi-Agent Orchestrator - Coordinates the execution of multiple agents with parallel processing
"""
from typing import Dict, Any, List, Optional, Set, Tuple
import time
import os # Import os to read environment variables
import json
from dataclasses import dataclass
from datetime import datetime
import logging
import asyncio
import concurrent.futures
from threading import Lock
from agents import (
    DataReaderAgent, RequirementsAnalystAgent, 
    ArchitectAgent, ITSMExpertAgent, ArchitectureGuidelinesAgent, AgentResponse
)

# Import LLM manager
try:
    from llm_manager import LLMManager, create_llm_from_env
    HAS_LLM_MANAGER = True
except ImportError:
    HAS_LLM_MANAGER = False
    # Create a dummy class for type hints when LLM manager is not available
    class LLMManager:
        pass

@dataclass
class WorkflowStep:
    """Configuration for a workflow step"""
    agent_class: type
    name: str
    inputs: List[str]
    outputs: List[str]
    parallel: bool = False
    dependencies: List[str] = None  # Steps that must complete before this step
    parallel_group: Optional[str] = None  # Group for parallel execution
    priority: int = 0  # Higher priority executes first within parallel groups

@dataclass
class ParallelExecutionResult:
    """Result of parallel execution"""
    step_name: str
    success: bool
    response: Optional[AgentResponse]
    duration: float
    error: Optional[str] = None

class MultiAgentOrchestrator:
    """Orchestrates the execution of multiple agents in a workflow"""
    
    def __init__(self, llm_manager: Optional[LLMManager] = None, max_parallel_workers: int = 4):
        self.agents = {}
        self.workflow_results = {}
        self.execution_log = []
        self.logger = logging.getLogger("MultiAgentOrchestrator")
        self.max_parallel_workers = max_parallel_workers
        self.results_lock = Lock()  # Thread-safe access to workflow_results
        
        # Setup LLM manager
        if llm_manager:
            self.llm_manager = llm_manager
        elif HAS_LLM_MANAGER:
            try:
                self.llm_manager = create_llm_from_env()
                self.logger.info(f"Initialized orchestrator with {self.llm_manager.config.provider.value} provider")
            except Exception as e:
                self.logger.error(f"Failed to initialize LLM manager: {e}")
                self.llm_manager = None
        else:
            self.logger.warning("LLM manager not available. Agents will run in mock mode.")
            self.llm_manager = None
        
        # Initialize agents
        self._initialize_agents()
        
        # Define parallel workflow with dependency management
        self.default_workflow = [
            # Phase 1: Parallel execution - Independent data gathering
            WorkflowStep(
                agent_class=DataReaderAgent,
                name="datareader",
                inputs=["data_sources", "project_context"],
                outputs=["data_summary", "raw_data"],
                parallel=True,
                parallel_group="data_gathering",
                priority=1
            ),
            WorkflowStep(
                agent_class=ArchitectureGuidelinesAgent,
                name="architectureguidelines",
                inputs=["architectural_guidelines", "project_context"],
                outputs=["guidelines_analysis", "architectural_standards", "design_patterns", "compliance_requirements"],
                parallel=True,
                parallel_group="data_gathering",
                priority=1
            ),
            # Phase 2: Parallel execution - Analysis phase (depends on Phase 1)
            WorkflowStep(
                agent_class=RequirementsAnalystAgent,
                name="requirementsanalyst",
                inputs=["data_summary", "raw_data", "project_context", "stakeholders"],
                outputs=["requirements_analysis", "functional_requirements", "non_functional_requirements", "constraints"],
                parallel=True,
                parallel_group="analysis",
                priority=2,
                dependencies=["datareader"]
            ),
            WorkflowStep(
                agent_class=ITSMExpertAgent,
                name="itsmexpert",
                inputs=["requirements_analysis", "functional_requirements", "non_functional_requirements", "service_criticality", "itsm_data_sources"],
                outputs=["itsm_recommendations", "sla_recommendations", "monitoring_strategy", "operational_processes"],
                parallel=True,
                parallel_group="analysis",
                priority=2,
                dependencies=["datareader"]  # Can start with basic requirements
            ),
            # Phase 3: Sequential execution - Final synthesis
            WorkflowStep(
                agent_class=ArchitectAgent,
                name="architect",
                inputs=["requirements_analysis", "functional_requirements", "non_functional_requirements", "constraints", "itsm_recommendations", "sla_recommendations", "monitoring_strategy", "guidelines_analysis", "architectural_standards", "design_patterns", "compliance_requirements"],
                outputs=["architecture_design", "technology_recommendations", "deployment_strategy", "final_solution_document"],
                parallel=False,
                priority=3,
                dependencies=["requirementsanalyst", "itsmexpert", "architectureguidelines"]
            )
        ]
    
    def _initialize_agents(self):
        """Initialize all agents with the LLM manager"""
        agent_classes = [
            ('datareader', DataReaderAgent),
            ('architectureguidelines', ArchitectureGuidelinesAgent),
            ('requirementsanalyst', RequirementsAnalystAgent), 
            ('architect', ArchitectAgent),
            ('itsmexpert', ITSMExpertAgent)
        ]

        for agent_name, agent_class in agent_classes:
            self.agents[agent_name] = agent_class(llm_manager=self.llm_manager)
    
    def execute_workflow(self, initial_input: Dict[str, Any], 
                        workflow: Optional[List[WorkflowStep]] = None) -> Dict[str, Any]:
        """Execute the multi-agent workflow with parallel processing"""
        if workflow is None:
            workflow = self.default_workflow
        
        start_time = time.time()
        self.workflow_results = initial_input.copy()
        self.execution_log = []
        
        self.logger.info(f"Starting parallel multi-agent workflow with {len(workflow)} steps")
        
        # Group steps by parallel groups and dependencies
        execution_phases = self._organize_execution_phases(workflow)
        
        for phase_index, phase_steps in enumerate(execution_phases):
            self.logger.info(f"Executing phase {phase_index + 1} with {len(phase_steps)} steps")
            
            if len(phase_steps) == 1 and not phase_steps[0].parallel:
                # Sequential execution for single non-parallel steps
                self._execute_sequential_step(phase_steps[0], phase_index + 1)
            else:
                # Parallel execution for multiple steps
                self._execute_parallel_steps(phase_steps, phase_index + 1)
        
        total_duration = time.time() - start_time
        
        # Extract the final solution document from architect agent output
        solution_document = self.workflow_results.get('final_solution_document', 
            self.workflow_results.get('architect_response', 'Solution document not generated'))
        
        final_results = {
            'solution_document': solution_document,
            'execution_summary': {
                'total_duration': total_duration,
                'steps_executed': len(workflow),
                'steps_successful': len([log for log in self.execution_log if log.get('status') == 'success']),
                'execution_log': self.execution_log,
                'parallel_phases': len(execution_phases)
            },
            'agent_outputs': self.workflow_results,
            'timestamp': datetime.now().isoformat()
        }
        
        self.logger.info(f"Parallel workflow completed in {total_duration:.2f}s")
        return final_results
    
    def _organize_execution_phases(self, workflow: List[WorkflowStep]) -> List[List[WorkflowStep]]:
        """Organize workflow steps into execution phases based on dependencies and parallel groups"""
        phases = []
        completed_steps = set()
        remaining_steps = workflow.copy()
        
        while remaining_steps:
            # Find steps that can be executed (dependencies satisfied)
            ready_steps = []
            for step in remaining_steps[:]:  # Copy to avoid modification during iteration
                if not step.dependencies or all(dep in completed_steps for dep in step.dependencies):
                    ready_steps.append(step)
                    remaining_steps.remove(step)
            
            if not ready_steps:
                # If no steps are ready, there might be a circular dependency
                self.logger.warning("Circular dependency detected or missing dependencies. Executing remaining steps sequentially.")
                phases.append(remaining_steps)
                break
            
            # Group ready steps by parallel groups
            parallel_groups = {}
            sequential_steps = []
            
            for step in ready_steps:
                if step.parallel and step.parallel_group:
                    if step.parallel_group not in parallel_groups:
                        parallel_groups[step.parallel_group] = []
                    parallel_groups[step.parallel_group].append(step)
                else:
                    sequential_steps.append(step)
            
            # Add parallel groups to phases
            for group_steps in parallel_groups.values():
                # Sort by priority (higher priority first)
                group_steps.sort(key=lambda x: x.priority, reverse=True)
                phases.append(group_steps)
            
            # Add sequential steps to phases
            for step in sequential_steps:
                phases.append([step])
            
            # Mark these steps as completed
            for step in ready_steps:
                completed_steps.add(step.name)
        
        return phases
    
    def _execute_sequential_step(self, step: WorkflowStep, phase_number: int):
        """Execute a single step sequentially"""
        self.logger.info(f"Executing sequential step: {step.name}")
        
        try:
            # Prepare input for this step
            step_input = self._prepare_step_input(step, self.workflow_results)
            
            # Get the agent
            agent = self.agents.get(step.name)
            if not agent:
                raise ValueError(f"Agent not found: {step.name}")
            
            # Execute the agent
            step_start = time.time()
            response = agent.process(step_input)
            step_duration = time.time() - step_start
            
            # Store results (thread-safe)
            with self.results_lock:
                self._store_step_results(step, response)
            
            # Log execution
            self.execution_log.append({
                'phase': phase_number,
                'agent': step.name,
                'duration': step_duration,
                'confidence': response.confidence,
                'status': 'success',
                'execution_type': 'sequential'
            })
            
            self.logger.info(f"Sequential step {step.name} completed in {step_duration:.2f}s")
            
        except Exception as e:
            self.logger.error(f"Error in sequential step {step.name}: {str(e)}")
            self.execution_log.append({
                'phase': phase_number,
                'agent': step.name,
                'error': str(e),
                'status': 'failed',
                'execution_type': 'sequential'
            })
    
    def _execute_parallel_steps(self, steps: List[WorkflowStep], phase_number: int):
        """Execute multiple steps in parallel"""
        self.logger.info(f"Executing {len(steps)} steps in parallel: {[s.name for s in steps]}")
        
        # Use ThreadPoolExecutor for parallel execution
        with concurrent.futures.ThreadPoolExecutor(max_workers=min(len(steps), self.max_parallel_workers)) as executor:
            # Submit all tasks
            future_to_step = {
                executor.submit(self._execute_single_step, step, phase_number): step 
                for step in steps
            }
            
            # Collect results as they complete
            for future in concurrent.futures.as_completed(future_to_step):
                step = future_to_step[future]
                try:
                    result = future.result()
                    self.logger.info(f"Parallel step {step.name} completed: {result.success}")
                except Exception as e:
                    self.logger.error(f"Parallel step {step.name} failed: {str(e)}")
    
    def _execute_single_step(self, step: WorkflowStep, phase_number: int) -> ParallelExecutionResult:
        """Execute a single step and return result (for parallel execution)"""
        step_start = time.time()
        
        try:
            # Prepare input for this step
            step_input = self._prepare_step_input(step, self.workflow_results)
            
            # Get the agent
            agent = self.agents.get(step.name)
            if not agent:
                raise ValueError(f"Agent not found: {step.name}")
            
            # Execute the agent
            response = agent.process(step_input)
            step_duration = time.time() - step_start
            
            # Store results (thread-safe)
            with self.results_lock:
                self._store_step_results(step, response)
            
            # Log execution
            self.execution_log.append({
                'phase': phase_number,
                'agent': step.name,
                'duration': step_duration,
                'confidence': response.confidence,
                'status': 'success',
                'execution_type': 'parallel'
            })
            
            return ParallelExecutionResult(
                step_name=step.name,
                success=True,
                response=response,
                duration=step_duration
            )
            
        except Exception as e:
            step_duration = time.time() - step_start
            self.logger.error(f"Error in parallel step {step.name}: {str(e)}")
            
            # Log execution
            self.execution_log.append({
                'phase': phase_number,
                'agent': step.name,
                'error': str(e),
                'status': 'failed',
                'execution_type': 'parallel'
            })
            
            return ParallelExecutionResult(
                step_name=step.name,
                success=False,
                response=None,
                duration=step_duration,
                error=str(e)
            )
    
    def _prepare_step_input(self, step: WorkflowStep, available_data: Dict[str, Any]) -> Dict[str, Any]:
        """Prepare input data for a workflow step"""
        step_input = {}
        
        for input_key in step.inputs:
            if input_key in available_data:
                step_input[input_key] = available_data[input_key]
            else:
                # Provide reasonable defaults for missing inputs
                default_value = self._get_default_input_value(input_key, step.name)
                if default_value is not None:
                    step_input[input_key] = default_value
                    self.logger.info(f"Using default value for input '{input_key}' in step '{step.name}'")
                else:
                    self.logger.warning(f"Input '{input_key}' not available for step '{step.name}' and no default provided")
        
        return step_input
    
    def _get_default_input_value(self, input_key: str, step_name: str) -> Any:
        """Get default values for missing inputs"""
        defaults = {
            'project_context': 'General business system modernization project',
            'stakeholders': ['Business Users', 'IT Team', 'Management'],
            'service_criticality': 'Medium',
            'data_summary': 'No data sources were successfully processed',
            'raw_data': {},
            'architectural_guidelines': {'directory': 'input_data/architectural_guidelines', 'file_patterns': ['*.pdf'], 'enabled': True},
            'guidelines_analysis': 'No architectural guidelines were processed',
            'architectural_standards': [],
            'design_patterns': [],
            'compliance_requirements': [],
            'itsm_data_sources': {'directory': 'input_data/itsm_data', 'file_patterns': ['*.pdf'], 'enabled': True},
            'requirements_analysis': 'Requirements analysis not available from previous step',
            'functional_requirements': 'Functional requirements not defined',
            'non_functional_requirements': 'Non-functional requirements not defined',
            'constraints': ['Budget constraints', 'Timeline constraints'],
            'architecture_design': 'Architecture design not available from previous step',
            'technology_recommendations': 'Technology recommendations not available'
        }
        
        return defaults.get(input_key)
    
    def _store_step_results(self, step: WorkflowStep, response: AgentResponse):
        """Store the results from a workflow step with proper output mapping"""
        # Store the main content in a generic response key
        self.workflow_results[f"{step.name}_response"] = response.content

        # Store metadata first (it might contain structured outputs)
        if response.metadata:
            for key, value in response.metadata.items():
                self.workflow_results[key] = value
        
        # Map agent-specific outputs to expected workflow keys
        self._map_agent_outputs(step, response)
        
        # Try to extract structured data from the response content for specific outputs
        self._extract_structured_outputs(step, response)
        
        # Ensure all defined outputs are captured with enhanced extraction
        for output_key in step.outputs:
            if output_key not in self.workflow_results:
                # Try multiple extraction strategies
                extracted_value = self._enhanced_output_extraction(step, output_key, response)
                if extracted_value:
                    self.workflow_results[output_key] = extracted_value
                else:
                    # Use intelligent defaults based on agent type and content
                    default_value = self._get_intelligent_default(step, output_key, response)
                    if default_value:
                        self.workflow_results[output_key] = default_value
                        self.logger.info(f"Using intelligent default for '{output_key}' from step '{step.name}'")
                    else:
                        self.logger.warning(f"Output key '{output_key}' from step '{step.name}' was not found and no suitable default available.")
    
    def _extract_structured_outputs(self, step: WorkflowStep, response: AgentResponse):
        """Extract structured outputs based on step type"""
        content = response.content.lower()
        
        # For data reader agent
        if step.name == "datareader":
            if 'data_summary' in step.outputs and 'data_summary' not in self.workflow_results:
                # Extract a summary from the content
                lines = response.content.split('\n')
                summary_lines = [line for line in lines[:10] if line.strip()]  # First 10 non-empty lines
                self.workflow_results['data_summary'] = '\n'.join(summary_lines)
        
        # For requirements analyst agent
        elif step.name == "requirementsanalyst":
            if 'constraints' in step.outputs and 'constraints' not in self.workflow_results:
                # Look for constraints in the content
                constraints = self._extract_list_from_content(response.content, ['constraint', 'limitation', 'requirement'])
                if constraints:
                    self.workflow_results['constraints'] = constraints
        
        # For architect agent
        elif step.name == "architect":
            if 'technology_recommendations' in step.outputs and 'technology_recommendations' not in self.workflow_results:
                # Look for technology mentions
                tech_keywords = ['azure', 'aws', 'docker', 'kubernetes', 'microservice', 'api', 'database', 'cloud']
                techs = self._extract_list_from_content(response.content, tech_keywords)
                if techs:
                    self.workflow_results['technology_recommendations'] = techs
    
    def _extract_output_from_content(self, output_key: str, content: str) -> Any:
        """Extract specific output from content based on key"""
        content_lower = content.lower()
        
        # Simple extraction based on keywords
        if 'constraint' in output_key:
            return self._extract_list_from_content(content, ['must', 'shall', 'requirement', 'constraint'])
        elif 'technology' in output_key:
            return self._extract_list_from_content(content, ['azure', 'aws', 'cloud', 'database', 'api'])
        elif 'sla' in output_key:
            return self._extract_sla_from_content(content)
        
        return None
    
    def _map_agent_outputs(self, step: WorkflowStep, response: AgentResponse):
        """Map agent-specific outputs to expected workflow output keys"""
        if step.name == "datareader":
            # Data Reader outputs are already well-mapped
            if 'data_summary' not in self.workflow_results:
                self.workflow_results['data_summary'] = response.content[:2000]  # First 2000 chars as summary
        
        elif step.name == "architectureguidelines":
            # Map Architecture Guidelines content to expected outputs
            content = response.content
            
            # Use main content as guidelines analysis - this is critical!
            self.workflow_results['guidelines_analysis'] = content
            
            # Extract metadata outputs if available
            if response.metadata:
                self.workflow_results['architectural_standards'] = response.metadata.get('architectural_standards', [])
                self.workflow_results['design_patterns'] = response.metadata.get('design_patterns', [])
                self.workflow_results['compliance_requirements'] = response.metadata.get('compliance_requirements', [])
        
        elif step.name == "requirementsanalyst":
            # Map Requirements Analyst content to expected outputs
            content = response.content
            
            # Use main content as requirements analysis
            self.workflow_results['requirements_analysis'] = content
            
            # Extract specific sections from the content
            self.workflow_results['functional_requirements'] = self._extract_section(content, 'functional requirements')
            self.workflow_results['non_functional_requirements'] = self._extract_section(content, 'non-functional requirements')
            self.workflow_results['constraints'] = self._extract_constraints_from_content(content)
            
        elif step.name == "itsmexpert":
            # Map ITSM Expert content to expected outputs
            content = response.content
            
            self.workflow_results['itsm_recommendations'] = content
            self.workflow_results['operational_processes'] = self._extract_section(content, 'operational')
            
            # Extract metadata outputs if available
            if response.metadata:
                self.workflow_results['sla_recommendations'] = response.metadata.get('sla_recommendations', {})
                self.workflow_results['monitoring_strategy'] = response.metadata.get('monitoring_strategy', {})
            
        elif step.name == "architect":
            # Map Architect content to expected outputs
            content = response.content
            
            self.workflow_results['architecture_design'] = content
            self.workflow_results['deployment_strategy'] = self._extract_section(content, 'deployment')
            
            # Extract metadata outputs if available
            if response.metadata:
                self.workflow_results['technology_recommendations'] = response.metadata.get('technology_recommendations', {})
            
            # Ensure final solution document is available
            self.workflow_results['final_solution_document'] = content
    
    def _extract_section(self, content: str, section_keyword: str) -> str:
        """Extract a specific section from content based on keywords"""
        lines = content.split('\n')
        section_lines = []
        in_section = False
        
        for line in lines:
            line_lower = line.lower()
            
            # Check if we're entering the desired section
            if section_keyword.lower() in line_lower and ('##' in line or '**' in line or ':' in line):
                in_section = True
                section_lines.append(line)
                continue
            
            # Check if we're leaving the section (new section starts)
            if in_section and ('##' in line or line.startswith('**')) and section_keyword.lower() not in line_lower:
                break
            
            # Collect lines while in section
            if in_section:
                section_lines.append(line)
        
        if section_lines:
            return '\n'.join(section_lines)
        
        # Fallback: return sentences containing the keyword
        sentences = content.split('.')
        relevant_sentences = [s.strip() for s in sentences if section_keyword.lower() in s.lower()]
        return '. '.join(relevant_sentences[:3]) + '.' if relevant_sentences else f"Content related to {section_keyword} not explicitly found."
    
    def _extract_constraints_from_content(self, content: str) -> List[str]:
        """Extract constraints from requirements analysis content"""
        constraint_keywords = ['constraint', 'limitation', 'must', 'shall', 'required', 'cannot', 'forbidden']
        lines = content.split('\n')
        constraints = []
        
        for line in lines:
            line_lower = line.lower()
            if any(keyword in line_lower for keyword in constraint_keywords):
                cleaned = line.strip('- *•').strip()
                if cleaned and len(cleaned) > 15:  # Avoid very short extractions
                    constraints.append(cleaned)
        
        # If no explicit constraints found, extract from sections
        if not constraints:
            constraints_section = self._extract_section(content, 'constraint')
            if constraints_section and len(constraints_section) > 50:
                # Split into bullet points or sentences
                if '•' in constraints_section or '-' in constraints_section:
                    constraints = [c.strip() for c in constraints_section.split('•') if c.strip()]
                    if not constraints:
                        constraints = [c.strip() for c in constraints_section.split('-') if c.strip()]
                else:
                    constraints = [c.strip() for c in constraints_section.split('.') if c.strip() and len(c.strip()) > 15]
        
        return constraints[:10]  # Limit to 10 constraints
    
    def _enhanced_output_extraction(self, step: WorkflowStep, output_key: str, response: AgentResponse) -> Any:
        """Enhanced extraction strategy for missing output keys"""
        content = response.content
        
        # Strategy 1: Look for the key in metadata with variations
        for meta_key in response.metadata.keys():
            if output_key.lower().replace('_', '') in meta_key.lower().replace('_', ''):
                return response.metadata[meta_key]
        
        # Strategy 2: Extract based on output key semantics
        if 'requirements' in output_key:
            return self._extract_section(content, 'requirements')
        elif 'architecture' in output_key:
            return self._extract_section(content, 'architecture')
        elif 'design' in output_key:
            return self._extract_section(content, 'design')
        elif 'strategy' in output_key:
            return self._extract_section(content, 'strategy')
        elif 'recommendations' in output_key:
            return self._extract_section(content, 'recommendation')
        elif 'constraints' in output_key:
            return self._extract_constraints_from_content(content)
        
        # Strategy 3: Use content sections based on patterns
        return self._extract_output_from_content(output_key, content)
    
    def _get_intelligent_default(self, step: WorkflowStep, output_key: str, response: AgentResponse) -> Any:
        """Generate intelligent defaults based on step type and available content"""
        content = response.content
        
        if step.name == "requirementsanalyst":
            if output_key == 'requirements_analysis':
                return content  # Use full content as requirements analysis
            elif output_key == 'functional_requirements':
                return [
                    "Multi-user access capability",
                    "Performance requirements (< 2 second response time)",
                    "Data processing and storage functionality",
                    "Integration with existing systems",
                    "User interface and experience requirements"
                ]
            elif output_key == 'non_functional_requirements':
                return [
                    "Security: Role-based access control",
                    "Performance: < 2 second response time",
                    "Availability: 99.9% uptime",
                    "Scalability: Support multiple concurrent users",
                    "Compliance: GDPR and data protection requirements"
                ]
            elif output_key == 'constraints':
                return self._extract_constraints_from_content(content) or [
                    "Budget constraints",
                    "Timeline constraints",
                    "Technology constraints",
                    "Compliance requirements"
                ]
        
        elif step.name == "architect":
            if output_key == 'architecture_design':
                return content  # Use full content as architecture design
            elif output_key == 'deployment_strategy':
                return "Cloud-native deployment with containerization, CI/CD pipeline, and automated scaling capabilities."
        
        elif step.name == "itsmexpert":
            if output_key == 'itsm_recommendations':
                return content  # Use full content as ITSM recommendations
        
        return None
    
    def _extract_list_from_content(self, content: str, keywords: List[str]) -> List[str]:
        """Extract list items from content based on keywords"""
        extracted = []
        lines = content.split('\n')
        
        for line in lines:
            line_lower = line.lower()
            if any(keyword in line_lower for keyword in keywords):
                # Clean up the line
                cleaned = line.strip('- *•').strip()
                if cleaned and len(cleaned) > 10:  # Avoid very short extractions
                    extracted.append(cleaned)
        
        return extracted[:5]  # Limit to 5 items
    
    def _extract_sla_from_content(self, content: str) -> Dict[str, Any]:
        """Extract SLA information from content"""
        sla_info = {}
        content_lower = content.lower()
        
        # Look for availability percentages
        import re
        availability_match = re.search(r'(\d{2,3}\.\d+)%.*availability', content_lower)
        if availability_match:
            sla_info['availability'] = f"{availability_match.group(1)}%"
        
        # Look for response time
        response_time_match = re.search(r'(\d+)\s*(second|minute|millisecond)', content_lower)
        if response_time_match:
            sla_info['response_time'] = f"< {response_time_match.group(1)} {response_time_match.group(2)}s"
        
        # Look for recovery time
        recovery_match = re.search(r'(\d+)\s*(hour|minute).*recovery', content_lower)
        if recovery_match:
            sla_info['recovery_time_objective'] = f"{recovery_match.group(1)} {recovery_match.group(2)}"
        
        return sla_info if sla_info else None
    

    
    def get_execution_summary(self) -> Dict[str, Any]:
        """Get a summary of the workflow execution"""
        successful_steps = [log for log in self.execution_log if log.get('status') == 'success']
        failed_steps = [log for log in self.execution_log if log.get('status') == 'failed']
        
        return {
            'total_steps': len(self.execution_log),
            'successful_steps': len(successful_steps),
            'failed_steps': len(failed_steps),
            'success_rate': len(successful_steps) / len(self.execution_log) if self.execution_log else 0,
            'total_duration': sum(log.get('duration', 0) for log in successful_steps),
            'average_confidence': sum(log.get('confidence', 0) for log in successful_steps) / len(successful_steps) if successful_steps else 0,
            'execution_log': self.execution_log
        }
    
    def export_results(self, output_file: str, format: str = 'json'):
        """Export workflow results to a file"""
        if format.lower() == 'json':
            with open(output_file, 'w') as f:
                json.dump(self.workflow_results, f, indent=2, default=str)
        else:
            raise ValueError(f"Unsupported export format: {format}")
    
    def add_custom_agent(self, name: str, agent_instance):
        """Add a custom agent to the orchestrator"""
        self.agents[name] = agent_instance
    
    def create_custom_workflow(self, steps: List[Dict[str, Any]]) -> List[WorkflowStep]:
        """Create a custom workflow from step definitions with parallel support"""
        workflow = []
        for step_config in steps:
            agent_class = globals().get(step_config['agent_class'])
            if not agent_class:
                raise ValueError(f"Agent class not found: {step_config['agent_class']}")
            
            step = WorkflowStep(
                agent_class=agent_class,
                name=step_config['name'],
                inputs=step_config['inputs'],
                outputs=step_config['outputs'],
                parallel=step_config.get('parallel', False),
                dependencies=step_config.get('dependencies', []),
                parallel_group=step_config.get('parallel_group'),
                priority=step_config.get('priority', 0)
            )
            workflow.append(step)
        
        return workflow
    
    def create_parallel_workflow(self, workflow_type: str = "balanced") -> List[WorkflowStep]:
        """Create optimized parallel workflows based on type"""
        if workflow_type == "balanced":
            # Balanced parallel execution with 3 phases
            return [
                # Phase 1: Data gathering (parallel)
                WorkflowStep(
                    agent_class=DataReaderAgent,
                    name="datareader",
                    inputs=["data_sources", "project_context"],
                    outputs=["data_summary", "raw_data"],
                    parallel=True,
                    parallel_group="data_gathering",
                    priority=1
                ),
                WorkflowStep(
                    agent_class=ArchitectureGuidelinesAgent,
                    name="architectureguidelines",
                    inputs=["architectural_guidelines", "project_context"],
                    outputs=["guidelines_analysis", "architectural_standards", "design_patterns", "compliance_requirements"],
                    parallel=True,
                    parallel_group="data_gathering",
                    priority=1
                ),
                # Phase 2: Analysis (parallel)
                WorkflowStep(
                    agent_class=RequirementsAnalystAgent,
                    name="requirementsanalyst",
                    inputs=["data_summary", "raw_data", "project_context", "stakeholders"],
                    outputs=["requirements_analysis", "functional_requirements", "non_functional_requirements", "constraints"],
                    parallel=True,
                    parallel_group="analysis",
                    priority=2,
                    dependencies=["datareader"]
                ),
                WorkflowStep(
                    agent_class=ITSMExpertAgent,
                    name="itsmexpert",
                    inputs=["requirements_analysis", "functional_requirements", "non_functional_requirements", "service_criticality", "itsm_data_sources"],
                    outputs=["itsm_recommendations", "sla_recommendations", "monitoring_strategy", "operational_processes"],
                    parallel=True,
                    parallel_group="analysis",
                    priority=2,
                    dependencies=["datareader"]
                ),
                # Phase 3: Synthesis (sequential)
                WorkflowStep(
                    agent_class=ArchitectAgent,
                    name="architect",
                    inputs=["requirements_analysis", "functional_requirements", "non_functional_requirements", "constraints", "itsm_recommendations", "sla_recommendations", "monitoring_strategy", "guidelines_analysis", "architectural_standards", "design_patterns", "compliance_requirements"],
                    outputs=["architecture_design", "technology_recommendations", "deployment_strategy", "final_solution_document"],
                    parallel=False,
                    priority=3,
                    dependencies=["requirementsanalyst", "itsmexpert", "architectureguidelines"]
                )
            ]
        elif workflow_type == "max_parallel":
            # Maximum parallelization (more aggressive)
            return [
                # Phase 1: All independent agents in parallel
                WorkflowStep(
                    agent_class=DataReaderAgent,
                    name="datareader",
                    inputs=["data_sources", "project_context"],
                    outputs=["data_summary", "raw_data"],
                    parallel=True,
                    parallel_group="independent",
                    priority=1
                ),
                WorkflowStep(
                    agent_class=ArchitectureGuidelinesAgent,
                    name="architectureguidelines",
                    inputs=["architectural_guidelines", "project_context"],
                    outputs=["guidelines_analysis", "architectural_standards", "design_patterns", "compliance_requirements"],
                    parallel=True,
                    parallel_group="independent",
                    priority=1
                ),
                # Phase 2: Analysis agents in parallel (with minimal dependencies)
                WorkflowStep(
                    agent_class=RequirementsAnalystAgent,
                    name="requirementsanalyst",
                    inputs=["data_summary", "raw_data", "project_context", "stakeholders"],
                    outputs=["requirements_analysis", "functional_requirements", "non_functional_requirements", "constraints"],
                    parallel=True,
                    parallel_group="analysis",
                    priority=2,
                    dependencies=["datareader"]
                ),
                WorkflowStep(
                    agent_class=ITSMExpertAgent,
                    name="itsmexpert",
                    inputs=["requirements_analysis", "functional_requirements", "non_functional_requirements", "service_criticality", "itsm_data_sources"],
                    outputs=["itsm_recommendations", "sla_recommendations", "monitoring_strategy", "operational_processes"],
                    parallel=True,
                    parallel_group="analysis",
                    priority=2,
                    dependencies=["datareader"]
                ),
                # Phase 3: Final synthesis
                WorkflowStep(
                    agent_class=ArchitectAgent,
                    name="architect",
                    inputs=["requirements_analysis", "functional_requirements", "non_functional_requirements", "constraints", "itsm_recommendations", "sla_recommendations", "monitoring_strategy", "guidelines_analysis", "architectural_standards", "design_patterns", "compliance_requirements"],
                    outputs=["architecture_design", "technology_recommendations", "deployment_strategy", "final_solution_document"],
                    parallel=False,
                    priority=3,
                    dependencies=["requirementsanalyst", "itsmexpert", "architectureguidelines"]
                )
            ]
        else:
            # Default to balanced
            return self.default_workflow
    
    def get_performance_metrics(self) -> Dict[str, Any]:
        """Get performance metrics for the parallel execution"""
        successful_steps = [log for log in self.execution_log if log.get('status') == 'success']
        parallel_steps = [log for log in successful_steps if log.get('execution_type') == 'parallel']
        sequential_steps = [log for log in successful_steps if log.get('execution_type') == 'sequential']
        
        total_parallel_time = sum(log.get('duration', 0) for log in parallel_steps)
        total_sequential_time = sum(log.get('duration', 0) for log in sequential_steps)
        
        # Calculate theoretical speedup
        theoretical_sequential_time = total_parallel_time + total_sequential_time
        actual_parallel_time = max(log.get('duration', 0) for log in parallel_steps) if parallel_steps else 0
        actual_total_time = actual_parallel_time + total_sequential_time
        
        speedup = theoretical_sequential_time / actual_total_time if actual_total_time > 0 else 1.0
        
        return {
            'total_steps': len(self.execution_log),
            'parallel_steps': len(parallel_steps),
            'sequential_steps': len(sequential_steps),
            'theoretical_sequential_time': theoretical_sequential_time,
            'actual_parallel_time': actual_parallel_time,
            'total_sequential_time': total_sequential_time,
            'speedup_factor': speedup,
            'parallel_efficiency': speedup / len(parallel_steps) if parallel_steps else 1.0,
            'average_confidence': sum(log.get('confidence', 0) for log in successful_steps) / len(successful_steps) if successful_steps else 0
        }
