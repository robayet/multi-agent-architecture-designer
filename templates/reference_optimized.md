# Document Generation Instructions - Optimized for No Duplication

## Template Variable Mapping - Single Source per Variable

This file maps template variables to agent outputs with strict one-to-one mapping to prevent duplication.

### Basic Document Variables
- **project_name**: Use provided project name
- **generation_date**: Current date/time
- **version**: "1.0"
- **executive_summary**: Extract from datareader_response (project overview)
- **proposed_solution**: Extract from architect_response (solution description only)

### Chapter 1: Introduction
- **scope_and_objective**: Extract from datareader_response (project scope)
- **architectural_decisions**: Extract from architect_response (key decisions only)
- **glossary**: Extract from all sources (unique technical terms only)

### Chapter 2: Requirements and Prerequisites
- **functional_requirements**: Extract from requirementsanalyst_response (functional requirements summary)
- **user_stories**: Extract from requirementsanalyst_response (user stories and use cases)
- **access_requirements**: Extract from requirementsanalyst_response (access control requirements)
- **usability_requirements**: Extract from requirementsanalyst_response (usability requirements)
- **group_alignment_requirements**: Extract from requirementsanalyst_response (multi-user requirements)
- **document_management_requirements**: Extract from requirementsanalyst_response (document handling)
- **functional_logging_requirements**: Extract from requirementsanalyst_response (logging requirements)
- **reporting_requirements**: Extract from requirementsanalyst_response (reporting needs)
- **compliance_requirements**: Extract from confluence_data (compliance requirements)
- **data_lifecycle_requirements**: Extract from confluence_data (data management requirements)

### Security Requirements (Chapter 2.2)
- **security_considerations**: Extract from architect_response (security overview)
- **identification_requirements**: Extract from architect_response (authentication requirements)
- **authorization_requirements**: Extract from architect_response (authorization requirements)
- **communication_security**: Extract from architect_response (data in transit security)
- **data_protection**: Extract from architect_response (data at rest security)
- **traceability_requirements**: Extract from itsmexpert_response (audit requirements)
- **sso_requirements**: Extract from architect_response (single sign-on requirements)

### Non-Functional Requirements (Chapter 2.3)
- **non_functional_requirements**: Extract from requirementsanalyst_response (NFR summary)
- **availability_requirements**: Extract from itsmexpert_response (availability needs)
- **performance_requirements**: Extract from requirementsanalyst_response (performance needs)
- **scalability_requirements**: Extract from architect_response (scalability needs)
- **manageability_requirements**: Extract from itsmexpert_response (management needs)
- **physical_requirements**: Extract from architect_response (physical constraints)
- **maintainability_requirements**: Extract from itsmexpert_response (maintenance needs)

### Migration and Context (Chapter 2.4-2.6)
- **migration_requirements**: Extract from architect_response (migration needs)
- **current_system_context**: Extract from datareader_response (current system description)
- **constraints_assumptions**: Extract from requirementsanalyst_response (constraints and assumptions)

### Chapter 3: Solution Architecture (HOW requirements are realized)
- **solution_general_description**: Extract from architect_response (solution overview)
- **architecture_overview**: Extract from architect_response (architecture description)
- **system_components**: Extract from architect_response (component overview)
- **core_components**: Extract from architect_response (core system components)
- **supporting_components**: Extract from architect_response (supporting components)
- **use_case_realization**: Extract from architect_response (how use cases are implemented)
- **functional_realization**: Extract from architect_response (how functional requirements are met)
- **security_realization**: Extract from architect_response (how security requirements are met)
- **operational_realization**: Extract from architect_response (how operational requirements are met)
- **other_nfr_realization**: Extract from architect_response (how other NFRs are met)
- **migration_solution**: Extract from architect_response (migration approach)
- **integration_architecture**: Extract from architect_response (integration approach)

### Chapter 4: Data Management
- **business_information_model**: Extract from architect_response (business data model)
- **logical_data_model**: Extract from architect_response (logical data structure)
- **physical_data_model**: Extract from architect_response (physical data structure)
- **storage_requirements**: Extract from architect_response (storage needs)
- **data_lifecycle_management**: Extract from confluence_data (data lifecycle)
- **data_flows**: Extract from architect_response (data flow diagrams)

### Chapter 5: Implementation (Solution and Implementation Focus)
- **implementation_components**: Extract from architect_response (implementation components)
- **infrastructure_communication**: Extract from architect_response (infrastructure needs)
- **platform_development**: Extract from architect_response (platform requirements)
- **operations_development**: Extract from architect_response (operational setup)
- **security_infrastructure**: Extract from architect_response (security infrastructure)
- **test_environments**: Extract from architect_response (testing setup)
- **quality_assurance**: Extract from itsmexpert_response (QA approach)
- **quality_risk_mitigation**: Extract from itsmexpert_response (risk mitigation)
- **test_data_strategy**: Extract from itsmexpert_response (test data approach)
- **deployment_strategy**: Extract from architect_response (deployment approach)

### Chapter 6: Technology Stack
- **technology_stack_details**: Extract from architect_response (technology choices)
- **technology_recommendations**: Extract from architect_response (technology recommendations)

### Chapter 7: Operations and Service Management
- **service_management**: Extract from itsmexpert_response (service management approach)
- **monitoring_strategy**: Extract from itsmexpert_response (monitoring approach)
- **support_maintenance**: Extract from itsmexpert_response (support approach)

### Chapter 8: Development Summary
- **development_summary**: Extract from architect_response (development overview)
- **development_tasks**: Extract from architect_response (development tasks)

## Content Deduplication Rules

1. **Single Source**: Each template variable maps to exactly one source
2. **No Cross-References**: Variables should not reference other template variables
3. **Unique Content**: Each section should have unique, non-overlapping content
4. **Chapter Focus**:
   - Chapter 2: WHAT is required (requirements)
   - Chapter 3: HOW requirements are realized (solution architecture)
   - Chapter 5: HOW to implement the solution (implementation details)

## Content Enhancement Guidelines

1. **Requirements (Ch2)**: Focus on business needs, user stories, constraints
2. **Solution Architecture (Ch3)**: Focus on technical approach, components, realization logic
3. **Implementation (Ch5)**: Focus on deployment, infrastructure, operational aspects
4. **Avoid Repetition**: If content appears in multiple chapters, ensure it's from different perspectives
