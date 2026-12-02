# Document Generation Instructions - Enhanced with Example Analysis

## Template Variable Mapping Based on Windows Server Platform Example

This file maps template variables to agent outputs based on analysis of the Windows Server Platform example document.

### Basic Document Variables
- **project_name**: Use provided project name
- **generation_date**: Current date/time
- **version**: "1.0"
- **executive_summary**: Extract from datareader_response, architect_response
- **proposed_solution**: Extract from architect_response, confluence_data

### Introduction Section
- **scope_and_objective**: Extract from datareader_response, confluence_data
- **architectural_decisions**: Extract from architect_response
- **glossary**: Extract from all sources (technical terms, acronyms)

### Requirements Section
- **functional_requirements**: Extract from requirementsanalyst_response
- **user_stories**: Extract from requirementsanalyst_response
- **access_requirements**: Extract from requirementsanalyst_response
- **usability_requirements**: Extract from requirementsanalyst_response
- **group_alignment_requirements**: Extract from requirementsanalyst_response
- **document_management_requirements**: Extract from requirementsanalyst_response
- **functional_logging_requirements**: Extract from requirementsanalyst_response
- **reporting_requirements**: Extract from requirementsanalyst_response
- **compliance_requirements**: Extract from confluence_data, architectureguidelines_response
- **data_lifecycle_requirements**: Extract from confluence_data, architectureguidelines_response

### Security Section
- **security_considerations**: Extract from architect_response, confluence_data
- **identification_requirements**: Extract from architect_response
- **authorization_requirements**: Extract from architect_response
- **communication_security**: Extract from architect_response
- **data_protection**: Extract from architect_response
- **traceability_requirements**: Extract from confluence_data, itsmexpert_response
- **sso_requirements**: Extract from architect_response

### Non-Functional Requirements
- **non_functional_requirements**: Extract from requirementsanalyst_response, architect_response
- **availability_requirements**: Extract from itsmexpert_response
- **performance_requirements**: Extract from requirementsanalyst_response
- **scalability_requirements**: Extract from architect_response
- **manageability_requirements**: Extract from itsmexpert_response
- **physical_requirements**: Extract from architect_response
- **maintainability_requirements**: Extract from itsmexpert_response

### Migration and Context
- **migration_requirements**: Extract from architect_response
- **current_system_context**: Extract from datareader_response
- **constraints_assumptions**: Extract from all sources

### Solution Architecture
- **solution_general_description**: Extract from architect_response
- **architecture_overview**: Extract from architect_response
- **system_components**: Extract from architect_response
- **core_components**: Extract from architect_response
- **supporting_components**: Extract from architect_response
- **use_case_realization**: Extract from architect_response
- **functional_realization**: Extract from architect_response
- **security_realization**: Extract from architect_response
- **operational_realization**: Extract from architect_response
- **other_nfr_realization**: Extract from architect_response
- **migration_solution**: Extract from architect_response
- **integration_architecture**: Extract from architect_response

### Data Management
- **business_information_model**: Extract from architect_response
- **logical_data_model**: Extract from architect_response
- **physical_data_model**: Extract from architect_response
- **data_lifecycle_management**: Extract from architect_response
- **data_flows**: Extract from architect_response

### Implementation
- **implementation_components**: Extract from architect_response
- **infrastructure_communication**: Extract from architect_response
- **platform_development**: Extract from architect_response
- **operations_development**: Extract from architect_response
- **security_infrastructure**: Extract from architect_response
- **test_environments**: Extract from architect_response
- **quality_assurance**: Extract from architect_response
- **quality_risk_mitigation**: Extract from architect_response
- **test_data_strategy**: Extract from architect_response
- **deployment_strategy**: Extract from architect_response

### Technology Stack
- **technology_stack_details**: Extract from architect_response
- **technology_recommendations**: Extract from architect_response

### Operations and Service Management
- **service_management**: Extract from itsmexpert_response
- **monitoring_strategy**: Extract from itsmexpert_response
- **support_maintenance**: Extract from itsmexpert_response

### Development Summary
- **development_summary**: Extract from architect_response, itsmexpert_response

## Content Quality Standards Based on Example Analysis

### 1. Executive Summary Structure
- **Product Description**: Clear purpose and scope statement
- **Architecture Overview**: High-level technical approach
- **Key Benefits**: Business value and outcomes
- **Implementation Approach**: Brief methodology overview

### 2. Requirements Quality
- **Use Cases**: Detailed use case descriptions with actors
- **User Stories**: Value-driven, user-focused descriptions
- **Functional Requirements**: Specific, measurable requirements
- **Non-Functional Requirements**: Quantified performance criteria
- **Security Requirements**: Compliance and security standards

### 3. Solution Architecture Quality
- **Component Descriptions**: Detailed technical component descriptions
- **Integration Patterns**: Clear integration approaches
- **Use Case Realization**: How requirements are implemented
- **Security Implementation**: Specific security measures
- **Operational Considerations**: Management and monitoring approaches

### 4. Data Management Quality
- **Data Models**: Logical and physical data structures
- **Data Lifecycle**: Storage, retention, and archival policies
- **Data Flows**: Information flow patterns
- **Compliance**: Data governance and privacy requirements

### 5. Implementation Quality
- **Component Overview**: Detailed technical components
- **Infrastructure**: Network and communication patterns
- **Testing Strategy**: Comprehensive testing approach
- **Deployment**: Clear deployment methodology

## Content Extraction Rules

1. **Source Priority**: Use the first available source in the order listed
2. **Content Format**: Return clean, formatted content without extra headers
3. **Fallback**: If no content found, return "Content will be provided during implementation phase"
4. **Deduplication**: Avoid repeating the same content across sections
5. **Length**: Keep content concise but meaningful (200-500 words per section)
6. **Quality**: Ensure content matches the professional standard of the example document

## Special Handling

### SLA Recommendations
- **sla_recommendations**: Extract from itsmexpert_response as structured data
- **availability**: Use sla_recommendations.availability if available, else "99.9% uptime during business hours"

### Architectural Decisions
- **architectural_decisions**: Extract as list of decision objects with title, description, rationale, alternatives

### Use Case Realization
- **use_case_realization**: Include detailed use case descriptions with actors, scenarios, and outcomes
- **functional_realization**: Show how functional requirements are implemented
- **security_realization**: Demonstrate security requirement implementation

### Component Descriptions
- **implementation_components**: Provide detailed technical component descriptions
- **infrastructure_communication**: Include network diagrams and communication patterns
- **deployment_strategy**: Clear deployment methodology and procedures
