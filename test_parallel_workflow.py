#!/usr/bin/env python3
"""
Test script to demonstrate parallel workflow performance improvements
"""
import time
import json
import os
from orchestrator import MultiAgentOrchestrator, WorkflowStep
from agents import DataReaderAgent, RequirementsAnalystAgent, ArchitectAgent, ITSMExpertAgent, ArchitectureGuidelinesAgent

def test_workflow_performance():
    """Test different workflow configurations and measure performance"""
    print("🧪 Testing Parallel Workflow Performance")
    print("=" * 50)
    
    # Create test configuration
    test_config = {
        'project_context': 'Test Project for Performance Analysis',
        'data_sources': {'directory': 'input_data', 'file_patterns': ['*.txt', '*.md'], 'enabled': True},
        'architectural_guidelines': {'directory': 'input_data/architectural_guidelines', 'file_patterns': ['*.pdf'], 'enabled': True},
        'itsm_data_sources': {'directory': 'input_data/itsm_data', 'file_patterns': ['*.pdf'], 'enabled': True},
        'stakeholders': ['Business Users', 'IT Team', 'Management'],
        'service_criticality': 'High'
    }
    
    # Test configurations
    workflows = {
        'Sequential': 'sequential',
        'Balanced Parallel': 'balanced', 
        'Max Parallel': 'max_parallel'
    }
    
    results = {}
    
    for workflow_name, workflow_type in workflows.items():
        print(f"\n🔄 Testing {workflow_name} Workflow...")
        
        # Initialize orchestrator
        orchestrator = MultiAgentOrchestrator(max_parallel_workers=4)
        
        # Configure workflow
        if workflow_type == 'sequential':
            # Use sequential workflow
            orchestrator.default_workflow = [
                WorkflowStep(
                    agent_class=DataReaderAgent,
                    name="datareader",
                    inputs=["data_sources", "project_context"],
                    outputs=["data_summary", "raw_data"],
                    parallel=False
                ),
                WorkflowStep(
                    agent_class=ArchitectureGuidelinesAgent,
                    name="architectureguidelines",
                    inputs=["architectural_guidelines", "project_context"],
                    outputs=["guidelines_analysis", "architectural_standards", "design_patterns", "compliance_requirements"],
                    parallel=False
                ),
                WorkflowStep(
                    agent_class=RequirementsAnalystAgent,
                    name="requirementsanalyst",
                    inputs=["data_summary", "raw_data", "project_context", "stakeholders"],
                    outputs=["requirements_analysis", "functional_requirements", "non_functional_requirements", "constraints"],
                    parallel=False
                ),
                WorkflowStep(
                    agent_class=ITSMExpertAgent,
                    name="itsmexpert",
                    inputs=["requirements_analysis", "functional_requirements", "non_functional_requirements", "service_criticality", "itsm_data_sources"],
                    outputs=["itsm_recommendations", "sla_recommendations", "monitoring_strategy", "operational_processes"],
                    parallel=False
                ),
                WorkflowStep(
                    agent_class=ArchitectAgent,
                    name="architect",
                    inputs=["requirements_analysis", "functional_requirements", "non_functional_requirements", "constraints", "itsm_recommendations", "sla_recommendations", "monitoring_strategy", "guidelines_analysis", "architectural_standards", "design_patterns", "compliance_requirements"],
                    outputs=["architecture_design", "technology_recommendations", "deployment_strategy", "final_solution_document"],
                    parallel=False
                )
            ]
        else:
            # Use parallel workflows
            orchestrator.default_workflow = orchestrator.create_parallel_workflow(workflow_type)
        
        # Execute workflow
        start_time = time.time()
        try:
            workflow_results = orchestrator.execute_workflow(test_config)
            execution_time = time.time() - start_time
            
            # Get performance metrics
            metrics = orchestrator.get_performance_metrics()
            
            results[workflow_name] = {
                'execution_time': execution_time,
                'metrics': metrics,
                'success': True
            }
            
            print(f"✅ {workflow_name} completed in {execution_time:.2f}s")
            print(f"   Speedup: {metrics['speedup_factor']:.2f}x")
            print(f"   Parallel Steps: {metrics['parallel_steps']}")
            print(f"   Sequential Steps: {metrics['sequential_steps']}")
            
        except Exception as e:
            results[workflow_name] = {
                'execution_time': time.time() - start_time,
                'error': str(e),
                'success': False
            }
            print(f"❌ {workflow_name} failed: {e}")
    
    # Display comparison
    print("\n📊 Performance Comparison")
    print("=" * 50)
    
    successful_results = {k: v for k, v in results.items() if v['success']}
    
    if len(successful_results) > 1:
        baseline_time = min(r['execution_time'] for r in successful_results.values())
        
        for workflow_name, result in successful_results.items():
            speedup = baseline_time / result['execution_time']
            efficiency = result['metrics']['parallel_efficiency']
            print(f"{workflow_name:20} | {result['execution_time']:6.2f}s | {speedup:5.2f}x | Efficiency: {efficiency:.2f}")
    
    # Save results
    with open('parallel_workflow_test_results.json', 'w') as f:
        json.dump(results, f, indent=2, default=str)
    
    print(f"\n💾 Results saved to parallel_workflow_test_results.json")
    
    return results

if __name__ == "__main__":
    test_workflow_performance()
