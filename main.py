"""
Main entry point for the Multi-Agent LLM System
"""
import os
import json
import logging
from typing import Dict, Any, Optional
from dotenv import load_dotenv
import typer
from rich.console import Console
from rich.table import Table
from rich.progress import Progress, SpinnerColumn, TextColumn
from rich.panel import Panel

from orchestrator import MultiAgentOrchestrator, WorkflowStep
from document_generator import EnhancedDocumentGenerator as DocumentGenerator

# Import LLM manager
try:
    from llm_manager import LLMManager, create_llm_from_env
    HAS_LLM_MANAGER = True
except ImportError:
    HAS_LLM_MANAGER = False

# Load environment variables
load_dotenv()

# Setup logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)

# Setup Rich console
console = Console()
app = typer.Typer(help="Multi-Agent LLM System for Solution Architecture")

class MultiAgentSystem:
    """Main system class that coordinates all components"""
    
    def __init__(self, llm_manager: Optional[LLMManager] = None, max_parallel_workers: int = 4):
        # Setup LLM manager
        if llm_manager:
            self.llm_manager = llm_manager
        elif HAS_LLM_MANAGER:
            try:
                self.llm_manager = create_llm_from_env()
                console.print(f"[green]Initialized with {self.llm_manager.config.provider.value} provider[/green]")
            except Exception as e:
                console.print(f"[red]Failed to initialize LLM manager: {e}[/red]")
                self.llm_manager = None
        else:
            console.print("[yellow]LLM manager not available. System will run in mock mode.[/yellow]")
            self.llm_manager = None
        
        # Initialize orchestrator with parallel processing
        self.orchestrator = MultiAgentOrchestrator(self.llm_manager, max_parallel_workers)
        self.document_generator = DocumentGenerator()
        self.console = Console()
    
    def _display_performance_metrics(self):
        """Display performance metrics for parallel execution"""
        try:
            metrics = self.orchestrator.get_performance_metrics()
            
            # Create performance table
            table = Table(title="🚀 Parallel Execution Performance Metrics")
            table.add_column("Metric", style="cyan")
            table.add_column("Value", style="green")
            
            table.add_row("Total Steps", str(metrics['total_steps']))
            table.add_row("Parallel Steps", str(metrics['parallel_steps']))
            table.add_row("Sequential Steps", str(metrics['sequential_steps']))
            table.add_row("Speedup Factor", f"{metrics['speedup_factor']:.2f}x")
            table.add_row("Parallel Efficiency", f"{metrics['parallel_efficiency']:.2f}")
            table.add_row("Theoretical Sequential Time", f"{metrics['theoretical_sequential_time']:.2f}s")
            table.add_row("Actual Parallel Time", f"{metrics['actual_parallel_time']:.2f}s")
            table.add_row("Total Sequential Time", f"{metrics['total_sequential_time']:.2f}s")
            table.add_row("Average Confidence", f"{metrics['average_confidence']:.2f}")
            
            self.console.print(table)
            
            # Performance summary
            if metrics['speedup_factor'] > 1.5:
                self.console.print(f"[green]✅ Excellent parallel performance! {metrics['speedup_factor']:.2f}x speedup achieved.[/green]")
            elif metrics['speedup_factor'] > 1.2:
                self.console.print(f"[yellow]⚡ Good parallel performance: {metrics['speedup_factor']:.2f}x speedup.[/yellow]")
            else:
                self.console.print(f"[blue]📊 Parallel execution completed with {metrics['speedup_factor']:.2f}x speedup.[/blue]")
                
        except Exception as e:
            self.console.print(f"[red]Failed to display performance metrics: {e}[/red]")
    
    def run_analysis(self, config: Dict[str, Any], format: str = "md") -> Dict[str, Any]:
        """Run the complete multi-agent analysis"""
        
        with Progress(
            SpinnerColumn(),
            TextColumn("[progress.description]{task.description}"),
            console=self.console,
        ) as progress:
            
            task = progress.add_task("Running multi-agent analysis...", total=None)
            
            # Execute the workflow with parallel processing
            results = self.orchestrator.execute_workflow(config)
            
            # Display performance metrics
            self._display_performance_metrics()
            
            progress.update(task, description="Generating solution document...")
            
            # Generate solution document
            project_name = config.get('project_context', 'Multi-Agent System Project')

                        # Get template configuration
            document_template = config.get('document_template', {})
            template_name = document_template.get('template_name', 'enterprise_architecture_template.md')

            agent_outputs = results['agent_outputs']

            # Validate that agent_outputs is a dictionary
            if not isinstance(agent_outputs, dict):
                self.console.print(f"[red]Error: agent_outputs should be a dict, but got {type(agent_outputs)}[/red]")
                if isinstance(agent_outputs, str):
                    self.console.print(f"[yellow]Content preview: {agent_outputs[:200]}...[/yellow]")
                raise ValueError(f"agent_outputs must be a dictionary, got {type(agent_outputs)}")

            solution_doc = self.document_generator.generate_solution_document(
                agent_outputs,  # Pass agent_outputs as workflow_results
                project_name,
                template_name
            )
            
            # Save the document
            output_dir = config.get('output_dir', 'output')
            # Ensure format is a string - handle various cases
            if hasattr(format, '__name__') and str(format) == "<built-in function format>":
                # It's the Python built-in format function, default to 'md' for markdown
                format_str = 'md'
            elif hasattr(format, '__name__'):
                # It's a function, get its name
                format_str = getattr(format, '__name__', 'md')
            elif isinstance(format, str):
                format_str = format.lower()
            else:
                # Convert to string and clean it
                format_str = str(format).lower().strip('<>').replace('built-in function ', '')

            doc_path = self.document_generator.save_document(
                solution_doc,
                f"{project_name.replace(' ', '_')}_solution.{format_str}",
                output_dir,
                format=format_str
            )
            
            results['solution_document_path'] = doc_path
            results['solution_document_content'] = solution_doc
            
            progress.update(task, description="Analysis complete!")
        
        return results
    
    def display_results_summary(self, results: Dict[str, Any]):
        """Display a summary of the analysis results"""
        
        # Execution Summary
        exec_summary = results.get('execution_summary', {})
        
        summary_table = Table(title="Execution Summary")
        summary_table.add_column("Metric", style="cyan")
        summary_table.add_column("Value", style="green")
        
        summary_table.add_row("Total Duration", f"{exec_summary.get('total_duration', 0):.2f} seconds")
        summary_table.add_row("Steps Executed", str(exec_summary.get('steps_executed', 0)))
        summary_table.add_row("Steps Successful", str(exec_summary.get('steps_successful', 0)))
        
        console.print(summary_table)
        console.print()
        
        # Agent Results
        agent_table = Table(title="Agent Results")
        agent_table.add_column("Agent", style="cyan")
        agent_table.add_column("Status", style="green")
        agent_table.add_column("Duration", style="yellow")
        agent_table.add_column("Confidence", style="magenta")
        
        for log_entry in exec_summary.get('execution_log', []):
            status = "✅ Success" if log_entry.get('status') == 'success' else "❌ Failed"
            duration = f"{log_entry.get('duration', 0):.2f}s"
            confidence = f"{log_entry.get('confidence', 0):.2f}"
            
            agent_table.add_row(
                log_entry.get('agent', 'Unknown'),
                status,
                duration,
                confidence
            )
        
        console.print(agent_table)
        console.print()
        
        # Document Path
        if 'solution_document_path' in results:
            console.print(Panel(
                f"Solution document saved to: {results['solution_document_path']}",
                title="Output",
                style="green"
            ))

def create_sample_config() -> Dict[str, Any]:
    """Create a sample configuration for testing"""
    return {
        'project_context': 'Business Process Optimization Project',
        'data_sources': [
            {
                'name': 'business_data',
                'type': 'excel',
                'config': {
                    'file_path': 'sample_data/customers.xlsx',
                    'sheet_name': 'customers'
                },
                'enabled': True
            },
            {
                'name': 'requirements_docs',
                'type': 'pdf',
                'config': {
                    'directory': 'sample_data'
                },
                'enabled': True
            },
            {
                'name': 'project_documentation',
                'type': 'text',
                'config': {
                    'directory': 'input_data',
                    'file_patterns': ['*.txt', '*.md', '*.json']
                },
                'enabled': True
            }
        ],
        'stakeholders': [
            'Business Users',
            'IT Operations',
            'Project Manager',
            'Technical Lead'
        ],
        'service_criticality': 'High',
        'output_dir': 'output'
    }

@app.command()
def run(
    config_file: str = typer.Option(None, "--config", "-c", help="Configuration file path"),
    output_dir: str = typer.Option("output", "--output", "-o", help="Output directory"),
    format: str = typer.Option("md", "--format", "-f", help="Output format (md or pdf)"),
    sample: bool = typer.Option(False, "--sample", "-s", help="Use sample configuration"),
    parallel_workers: int = typer.Option(4, "--workers", "-w", help="Maximum parallel workers"),
    workflow_type: str = typer.Option("balanced", "--workflow", help="Workflow type: balanced, max_parallel, sequential")
):
    """Run the multi-agent analysis"""
    
    console.print(Panel.fit(
        "Multi-Agent LLM System\nfor Solution Architecture",
        style="bold blue"
    ))
    
    # Initialize the system with parallel processing
    try:
        llm_manager = create_llm_from_env() if HAS_LLM_MANAGER else None
        system = MultiAgentSystem(llm_manager=llm_manager, max_parallel_workers=parallel_workers)
    except Exception as e:
        console.print(f"[yellow]Warning: Could not initialize LLM manager: {e}[/yellow]")
        console.print("[yellow]System will run in mock mode[/yellow]")
        system = MultiAgentSystem(llm_manager=None, max_parallel_workers=parallel_workers)
    
    # Configure workflow type
    if workflow_type == "sequential":
        system.orchestrator.default_workflow = [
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
    elif workflow_type == "max_parallel":
        system.orchestrator.default_workflow = system.orchestrator.create_parallel_workflow("max_parallel")
    else:  # balanced
        system.orchestrator.default_workflow = system.orchestrator.create_parallel_workflow("balanced")
    
    console.print(f"[blue]Using {workflow_type} workflow with {parallel_workers} parallel workers[/blue]")
    
    # Load configuration
    if sample:
        config = create_sample_config()
        console.print("Using sample configuration", style="yellow")
    elif config_file and os.path.exists(config_file):
        with open(config_file, 'r') as f:
            config = json.load(f)
        console.print(f"Loaded configuration from {config_file}", style="green")
    else:
        console.print("No configuration provided. Using sample configuration.", style="yellow")
        config = create_sample_config()
    
    # Set output directory
    config['output_dir'] = output_dir
    
    try:
        # Run the analysis
        results = system.run_analysis(config, format)
        
        # Display results
        system.display_results_summary(results)
        
        console.print("\n✅ Analysis completed successfully!", style="bold green")
        
    except Exception as e:
        console.print(f"\n❌ Error during analysis: {str(e)}", style="bold red")
        raise typer.Exit(1)

@app.command()
def create_config(output_file: str = "config.json"):
    """Create a sample configuration file"""
    config = create_sample_config()
    
    with open(output_file, 'w') as f:
        json.dump(config, f, indent=2)
    
    console.print(f"Sample configuration created: {output_file}", style="green")

@app.command()
def validate_config(config_file: str):
    """Validate a configuration file"""
    try:
        with open(config_file, 'r') as f:
            config = json.load(f)
        
        # Basic validation
        required_fields = ['project_context', 'data_sources']
        missing_fields = [field for field in required_fields if field not in config]
        
        if missing_fields:
            console.print(f"❌ Missing required fields: {', '.join(missing_fields)}", style="red")
            raise typer.Exit(1)
        
        console.print(f"✅ Configuration file {config_file} is valid", style="green")
        
    except FileNotFoundError:
        console.print(f"❌ Configuration file not found: {config_file}", style="red")
        raise typer.Exit(1)
    except json.JSONDecodeError as e:
        console.print(f"❌ Invalid JSON in configuration file: {e}", style="red")
        raise typer.Exit(1)

if __name__ == "__main__":
    app()
