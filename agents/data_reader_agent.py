"""
Data Reader Agent - Responsible for reading data from local files (PDF, Excel, Text, Confluence pages)
"""
import json
from typing import Dict, Any, List
from dataclasses import dataclass
import time
import logging
import os
import glob
from .base_agent import BaseAgent, AgentResponse

# Optional imports with fallbacks
try:
    import pandas as pd
    HAS_PANDAS = True
except ImportError:
    HAS_PANDAS = False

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

# Selenium imports for Confluence
try:
    from selenium import webdriver
    from selenium.webdriver.edge.options import Options
    from selenium.webdriver.common.by import By
    from selenium.webdriver.support.ui import WebDriverWait
    from selenium.webdriver.support import expected_conditions as EC
    from selenium.common.exceptions import TimeoutException, NoSuchElementException
    HAS_SELENIUM = True
except ImportError:
    HAS_SELENIUM = False

# Image processing imports for LLM vision capabilities
try:
    from PIL import Image
    import base64
    import io
    HAS_PIL = True
except ImportError:
    HAS_PIL = False

try:
    import pytesseract
    HAS_OCR = True
except ImportError:
    HAS_OCR = False

@dataclass
class DataSource:
    """Configuration for a data source"""
    name: str
    type: str  # 'excel', 'pdf', 'text'
    config: Dict[str, Any]
    enabled: bool = True
    description: str = ""

class DataReaderAgent(BaseAgent):
    """Agent responsible for reading data from local files (PDF, Excel, Text, Confluence Pages)"""
    
    def __init__(self, name: str = "DataReader", **kwargs):
        super().__init__(name, **kwargs)
        self.supported_sources = ['excel', 'pdf', 'text', 'confluence']
        self.data_cache = {}
    
    def get_system_prompt(self) -> str:
        return """You are a Data Reader Agent specialized in extracting and processing information from local files including Excel spreadsheets, PDF documents, and text files.
        
        Your responsibilities:
        - Read and parse data from Excel files, PDFs, and text files
        - Extract relevant information for business analysis
        - Provide structured summaries of the collected data
        - Identify key insights and patterns in the data
        - Present data in a format suitable for downstream agents
        """
    
    def process(self, input_data: Dict[str, Any]) -> AgentResponse:
        """Process data reading requests"""
        start_time = time.time()
        
        data_sources = input_data.get('data_sources', [])
        request_context = input_data.get('context', 'General data extraction')
        
        collected_data = {}
        errors = []
        
        for source_config in data_sources:
            try:
                data_source = DataSource(**source_config)
                if data_source.enabled:
                    data = self._read_from_source(data_source)
                    collected_data[data_source.name] = data
            except Exception as e:
                errors.append(f"Error reading from {source_config.get('name', 'unknown')}: {str(e)}")
        
        # Classify and organize collected data
        classified_data = self._classify_content(collected_data)
        
        # Generate comprehensive executive summary
        executive_summary = self._generate_executive_summary(classified_data, request_context)
        
        # Create content summary that preserves actual content from sources
        content_summary = self._create_content_summary(collected_data, classified_data, request_context)
        
        processing_time = time.time() - start_time
        
        return AgentResponse(
            agent_name=self.name,
            content=content_summary,
            metadata={
                'sources_processed': len(collected_data),
                'errors': errors,
                'raw_data': collected_data,
                'classified_data': classified_data,
                'executive_summary': executive_summary
            },
            confidence=0.9 if not errors else 0.7,
            processing_time=processing_time
        )

    def _classify_content(self, collected_data: Dict[str, Any]) -> Dict[str, Any]:
        """Classify collected data into different categories"""
        classified = {
            'requirements': [],
            'logical_design': [],
            'implementation': [],
            'service_design': [],
            'architecture': [],
            'compliance': [],
            'project_overview': [],
            'other': []
        }
        
        for source_name, data in collected_data.items():
            if isinstance(data, dict) and 'content' in data:
                content = data['content']
                classification = self._classify_single_content(content, source_name)
                
                for category, items in classification.items():
                    if items:
                        classified[category].extend(items)
        
        return classified

    def _classify_single_content(self, content: str, source_name: str) -> Dict[str, List[str]]:
        """Classify a single piece of content into categories"""
        content_lower = content.lower()
        classification = {
            'requirements': [],
            'logical_design': [],
            'implementation': [],
            'service_design': [],
            'architecture': [],
            'compliance': [],
            'project_overview': [],
            'other': []
        }
        
        # Split content into sections/paragraphs
        sections = self._split_content_into_sections(content)
        
        for section in sections:
            if len(section.strip()) < 50:  # Skip very short sections
                continue
                
            section_lower = section.lower()
            
            # Requirements classification
            if any(keyword in section_lower for keyword in [
                'requirement', 'need', 'must', 'should', 'shall', 'user story', 
                'acceptance criteria', 'functional requirement', 'non-functional',
                'business requirement', 'stakeholder', 'use case'
            ]):
                classification['requirements'].append(section)
            
            # Logical Design classification - Focus on Chapter 3 Solution Design
            elif any(keyword in section_lower for keyword in [
                'logical architecture', 'capability', 'logical design', 'conceptual',
                'business capability', 'logical component', 'logical view',
                'domain model', 'conceptual model', 'logical structure',
                'solution design', 'solution architecture', 'solution component',
                'system component', 'component design', 'solution approach',
                'solution pattern', 'design pattern', 'solution structure',
                'solution framework', 'solution model', 'solution view',
                'business solution', 'technical solution', 'solution strategy',
                'solution methodology', 'solution approach', 'solution concept'
            ]):
                classification['logical_design'].append(section)
            
            # Implementation classification - Focus on Chapter 5 Implementation
            elif any(keyword in section_lower for keyword in [
                'implementation', 'deployment', 'development', 'coding', 'programming',
                'technical implementation', 'build', 'deploy', 'install', 'configure',
                'setup', 'installation', 'technical details', 'code', 'api',
                'implementation plan', 'implementation strategy', 'implementation phase',
                'implementation timeline', 'implementation milestone', 'implementation deliverable',
                'implementation approach', 'implementation methodology', 'implementation process',
                'implementation procedure', 'implementation step', 'implementation task',
                'implementation activity', 'implementation work', 'implementation effort',
                'implementation resource', 'implementation team', 'implementation schedule',
                'implementation roadmap', 'implementation guide', 'implementation manual',
                'implementation instruction', 'implementation detail', 'implementation specification',
                'implementation requirement', 'implementation standard', 'implementation practice',
                'implementation best practice', 'implementation guideline', 'implementation policy',
                'implementation framework', 'implementation model', 'implementation pattern',
                'implementation template', 'implementation checklist', 'implementation criteria',
                'implementation success', 'implementation completion', 'implementation execution',
                'implementation operation', 'implementation maintenance', 'implementation support'
            ]):
                classification['implementation'].append(section)
            
            # Service Design classification
            elif any(keyword in section_lower for keyword in [
                'service', 'microservice', 'api', 'service design', 'service architecture',
                'service layer', 'service interface', 'service contract', 'sla',
                'service level', 'service management', 'service operation'
            ]):
                classification['service_design'].append(section)
            
            # Architecture classification
            elif any(keyword in section_lower for keyword in [
                'architecture', 'architectural', 'design pattern', 'system design',
                'infrastructure', 'platform', 'framework', 'technology stack',
                'architectural pattern', 'system architecture', 'solution architecture'
            ]):
                classification['architecture'].append(section)
            
            # Compliance classification
            elif any(keyword in section_lower for keyword in [
                'compliance', 'regulatory', 'governance', 'policy', 'standard',
                'audit', 'security', 'privacy', 'gdpr', 'sox', 'pci', 'iso'
            ]):
                classification['compliance'].append(section)
            
            # Project Overview classification
            elif any(keyword in section_lower for keyword in [
                'project', 'overview', 'summary', 'objective', 'goal', 'purpose',
                'scope', 'background', 'introduction', 'executive summary'
            ]):
                classification['project_overview'].append(section)
            
            else:
                classification['other'].append(section)
        
        return classification

    def _split_content_into_sections(self, content: str) -> List[str]:
        """Split content into meaningful sections"""
        # Split by double newlines first
        sections = content.split('\n\n')
        
        # Further split by single newlines if sections are too long
        final_sections = []
        for section in sections:
            if len(section) > 500:  # If section is too long, split by single newlines
                sub_sections = section.split('\n')
                current_section = ""
                for sub_section in sub_sections:
                    if len(current_section + sub_section) > 500:
                        if current_section.strip():
                            final_sections.append(current_section.strip())
                        current_section = sub_section
                    else:
                        current_section += "\n" + sub_section if current_section else sub_section
                if current_section.strip():
                    final_sections.append(current_section.strip())
            else:
                final_sections.append(section.strip())
        
        return [s for s in final_sections if s.strip()]

    def _generate_executive_summary(self, classified_data: Dict[str, Any], context: str) -> str:
        """Generate a comprehensive executive summary (2000-3000 words)"""
        summary_parts = []
        
        # Project Overview
        if classified_data['project_overview']:
            summary_parts.append("## Project Overview")
            summary_parts.append(self._summarize_sections(classified_data['project_overview'], 300))
        
        # Requirements Summary
        if classified_data['requirements']:
            summary_parts.append("## Key Requirements")
            summary_parts.append(self._summarize_sections(classified_data['requirements'], 400))
        
        # Architecture Summary
        if classified_data['architecture'] or classified_data['logical_design']:
            summary_parts.append("## Solution Architecture")
            arch_content = classified_data['architecture'] + classified_data['logical_design']
            summary_parts.append(self._summarize_sections(arch_content, 400))
        
        # Service Design Summary
        if classified_data['service_design']:
            summary_parts.append("## Service Design")
            summary_parts.append(self._summarize_sections(classified_data['service_design'], 300))
        
        # Implementation Summary
        if classified_data['implementation']:
            summary_parts.append("## Implementation Approach")
            summary_parts.append(self._summarize_sections(classified_data['implementation'], 300))
        
        # Compliance Summary
        if classified_data['compliance']:
            summary_parts.append("## Compliance and Governance")
            summary_parts.append(self._summarize_sections(classified_data['compliance'], 200))
        
        # Generate comprehensive summary using LLM
        full_summary = '\n\n'.join(summary_parts)
        if len(full_summary) > 1000:  # If we have substantial content, use LLM to refine
            prompt = f"""Create a comprehensive executive summary (2000-3000 words) for the following project data:

Context: {context}

Project Data:
{full_summary}

Please provide a well-structured executive summary that:
1. Clearly explains the project objectives and scope
2. Summarizes key requirements and business needs
3. Describes the proposed solution architecture
4. Outlines implementation approach and timeline
5. Addresses compliance and governance requirements
6. Provides clear next steps and recommendations

Format the summary with clear headings and bullet points where appropriate."""

            return self._generate_response(prompt, self.get_system_prompt())
        
        return full_summary

    def _summarize_sections(self, sections: List[str], max_length: int) -> str:
        """Summarize a list of sections to fit within max_length"""
        if not sections:
            return ""
        
        # Combine sections and truncate if necessary
        combined = ' '.join(sections)
        if len(combined) <= max_length:
            return combined
        
        # Truncate intelligently
        truncated = combined[:max_length]
        last_period = truncated.rfind('.')
        if last_period > max_length * 0.8:  # If we can find a good break point
            return truncated[:last_period + 1]
        
        return truncated + "..."

    def _generate_detailed_summary(self, classified_data: Dict[str, Any], context: str) -> str:
        """Generate detailed summary with classifications"""
        summary_parts = []
        
        # Executive Summary
        executive_summary = self._generate_executive_summary(classified_data, context)
        summary_parts.append(f"# Executive Summary\n{executive_summary}")
        
        # Detailed Classifications
        for category, sections in classified_data.items():
            if sections:
                summary_parts.append(f"\n## {category.replace('_', ' ').title()}")
                summary_parts.append(f"Found {len(sections)} relevant sections:")
                for i, section in enumerate(sections[:5], 1):  # Limit to first 5 sections
                    summary_parts.append(f"\n### Section {i}")
                    summary_parts.append(section[:500] + "..." if len(section) > 500 else section)
        
        return '\n\n'.join(summary_parts)
    
    def _create_content_summary(self, collected_data: Dict[str, Any], classified_data: Dict[str, Any], context: str) -> str:
        """Create a content summary that preserves actual content from sources"""
        summary_parts = []
        
        # Add executive summary
        if classified_data.get('project_overview'):
            summary_parts.append("## Project Overview")
            project_content = ' '.join(classified_data['project_overview'][:2])
            summary_parts.append(project_content[:1000] + "..." if len(project_content) > 1000 else project_content)
        
        # Add actual content from each source
        for source_name, source_data in collected_data.items():
            if isinstance(source_data, dict) and 'content' in source_data:
                content = source_data['content']
                if content and len(content.strip()) > 100:
                    summary_parts.append(f"## Content from {source_name}")
                    # Truncate very long content but preserve the actual content
                    truncated_content = content[:2000] + "..." if len(content) > 2000 else content
                    summary_parts.append(truncated_content)
        
        # Add classified content by category
        for category, items in classified_data.items():
            if items and category != 'project_overview':  # Already handled above
                summary_parts.append(f"## {category.replace('_', ' ').title()}")
                for i, item in enumerate(items[:2]):  # Limit to first 2 items per category
                    if item.strip() and len(item.strip()) > 50:
                        summary_parts.append(f"### {category.replace('_', ' ').title()} Item {i+1}")
                        truncated_item = item[:1000] + "..." if len(item) > 1000 else item
                        summary_parts.append(truncated_item)
        
        return '\n\n'.join(summary_parts)
    
    def _read_from_source(self, data_source: DataSource) -> Dict[str, Any]:
        """Read data from a specific source"""
        if data_source.type == 'excel':
            return self._read_excel(data_source.config)
        elif data_source.type == 'pdf':
            return self._read_pdf(data_source.config)
        elif data_source.type == 'text':
            return self._read_text_files(data_source.config)
        elif data_source.type == 'confluence':
            return self._read_confluence(data_source.config)
        else:
            raise ValueError(f"Unsupported data source type: {data_source.type}. Supported types: {self.supported_sources}")
    
    def _read_excel(self, config: Dict[str, Any]) -> Dict[str, Any]:
        """Read data from Excel files"""
        file_path = config.get('file_path')
        sheet_name = config.get('sheet_name', 0)
        
        if not os.path.exists(file_path):
            return {'error': f'File not found: {file_path}'}
        
        try:
            if HAS_PANDAS:
                df = pd.read_excel(file_path, sheet_name=sheet_name)
                return {
                    'type': 'excel',
                    'file_path': file_path,
                    'shape': df.shape,
                    'columns': df.columns.tolist(),
                    'sample_data': df.head().to_dict('records'),
                    'summary_stats': df.describe().to_dict() if len(df.select_dtypes(include='number').columns) > 0 else {}
                }
            else:
                return {
                    'type': 'excel',
                    'file_path': file_path,
                    'error': 'Pandas not available for Excel processing',
                    'mock_data': 'Excel file would be processed here'
                }
        except Exception as e:
            return {'error': f'Error reading Excel file: {str(e)}'}
    

    
    def _create_summary_prompt(self, collected_data: Dict[str, Any], context: str) -> str:
        """Create a prompt for summarizing collected data"""
        return f"""
        Based on the following collected data from multiple sources, provide a comprehensive summary:
        
        Context: {context}
        
        Data Sources:
        {json.dumps(collected_data, indent=2, default=str)}
        
        Please provide:
        1. Overview of data collected from each source
        2. Key insights and patterns identified
        3. Data quality assessment
        4. Recommendations for further analysis
        5. Structured summary suitable for business analysts and architects
        
        Format your response in a clear, professional manner that can be easily consumed by other agents in the system.
        """
    
    def _read_pdf(self, config: Dict[str, Any]) -> Dict[str, Any]:
        """Read data from PDF files"""
        file_path = config.get('file_path')
        directory = config.get('directory', '.')
        
        # Handle both single file and directory scanning
        pdf_files = []
        if file_path:
            if os.path.exists(file_path) and file_path.lower().endswith('.pdf'):
                pdf_files = [file_path]
        else:
            if os.path.exists(directory):
                pdf_files = glob.glob(os.path.join(directory, '*.pdf'))
        
        if not pdf_files:
            return {'error': f'No PDF files found in directory: {directory}'}
        
        collected_pdfs = []
        
        for pdf_path in pdf_files:
            try:
                pdf_data = self._extract_pdf_content(pdf_path)
                if pdf_data:
                    collected_pdfs.append(pdf_data)
                    self.logger.info(f"Successfully processed PDF: {os.path.basename(pdf_path)}")
            except Exception as e:
                self.logger.error(f"Error processing PDF {pdf_path}: {e}")
        
        return {
            'type': 'pdf',
            'directory': directory,
            'files_processed': len(collected_pdfs),
            'collected_content': collected_pdfs
        }
    
    def _extract_pdf_content(self, pdf_path: str) -> Dict[str, Any]:
        """Extract content from a single PDF file using available libraries"""
        filename = os.path.basename(pdf_path)
        
        # Try pdfplumber first (more accurate for text extraction)
        if HAS_PDFPLUMBER:
            try:
                text_content = self._extract_with_pdfplumber(pdf_path)
                if text_content:
                    return {
                        'filename': filename,
                        'filepath': pdf_path,
                        'content': text_content,
                        'size': len(text_content),
                        'extraction_method': 'pdfplumber',
                        'title': filename.replace('_', ' ').replace('.pdf', ''),
                        'page_count': self._get_pdf_page_count_pdfplumber(pdf_path)
                    }
            except Exception as e:
                self.logger.warning(f"pdfplumber failed for {filename}: {e}")
        
        # Fallback to PyPDF2
        if HAS_PYPDF2:
            try:
                text_content = self._extract_with_pypdf2(pdf_path)
                if text_content:
                    return {
                        'filename': filename,
                        'filepath': pdf_path,
                        'content': text_content,
                        'size': len(text_content),
                        'extraction_method': 'PyPDF2',
                        'title': filename.replace('_', ' ').replace('.pdf', ''),
                        'page_count': self._get_pdf_page_count_pypdf2(pdf_path)
                    }
            except Exception as e:
                self.logger.warning(f"PyPDF2 failed for {filename}: {e}")
        
        # If no PDF libraries available, return error
        return {
            'filename': filename,
            'filepath': pdf_path,
            'error': 'No PDF processing libraries available. Install PyPDF2 or pdfplumber.',
            'size': 0,
            'extraction_method': 'none'
        }
    
    def _extract_with_pdfplumber(self, pdf_path: str) -> str:
        """Extract text using pdfplumber (more accurate)"""
        import pdfplumber
        text_content = []
        
        with pdfplumber.open(pdf_path) as pdf:
            for page in pdf.pages:
                text = page.extract_text()
                if text:
                    text_content.append(text)
        
        return '\n\n'.join(text_content)
    
    def _extract_with_pypdf2(self, pdf_path: str) -> str:
        """Extract text using PyPDF2 (fallback option)"""
        import PyPDF2
        text_content = []
        
        with open(pdf_path, 'rb') as file:
            pdf_reader = PyPDF2.PdfReader(file)
            for page in pdf_reader.pages:
                text = page.extract_text()
                if text:
                    text_content.append(text)
        
        return '\n\n'.join(text_content)
    
    def _get_pdf_page_count_pdfplumber(self, pdf_path: str) -> int:
        """Get page count using pdfplumber"""
        try:
            import pdfplumber
            with pdfplumber.open(pdf_path) as pdf:
                return len(pdf.pages)
        except:
            return 0
    
    def _get_pdf_page_count_pypdf2(self, pdf_path: str) -> int:
        """Get page count using PyPDF2"""
        try:
            import PyPDF2
            with open(pdf_path, 'rb') as file:
                pdf_reader = PyPDF2.PdfReader(file)
                return len(pdf_reader.pages)
        except:
            return 0
    
    def _read_text_files(self, config: Dict[str, Any]) -> Dict[str, Any]:
        """Read data from text files (txt, md, csv, json, etc.)"""
        directory = config.get('directory', '.')
        file_patterns = config.get('file_patterns', ['*.txt', '*.md', '*.csv', '*.json'])
        encoding = config.get('encoding', 'utf-8')
        
        if not os.path.exists(directory):
            return {'error': f'Directory not found: {directory}'}
        
        collected_files = []
        
        try:
            for pattern in file_patterns:
                file_pattern = os.path.join(directory, pattern)
                matching_files = glob.glob(file_pattern)
                
                for file_path in matching_files:
                    try:
                        with open(file_path, 'r', encoding=encoding) as f:
                            content = f.read()
                        
                        filename = os.path.basename(file_path)
                        
                        collected_files.append({
                            'filename': filename,
                            'filepath': file_path,
                            'content': content,
                            'size': len(content),
                            'title': filename.replace('_', ' ').replace('.txt', '').replace('.md', '').replace('.csv', '').replace('.json', '')
                        })
                        
                        self.logger.info(f"Read file: {filename} ({len(content)} characters)")
                        
                    except Exception as e:
                        self.logger.error(f"Error reading file {file_path}: {e}")
            
            return {
                'type': 'text_files',
                'directory': directory,
                'files_read': len(collected_files),
                'collected_content': collected_files
            }
            
        except Exception as e:
            self.logger.error(f"Error reading text files: {e}")
            return {'error': f'Error reading text files: {str(e)}'}

    def _read_confluence(self, config: Dict[str, Any]) -> Dict[str, Any]:
        """Read data from Confluence pages using web scraping with SSO authentication"""
        space = config.get('space')
        pages = config.get('pages', [])
        webdriver_path = config.get('webdriver_path')

        # Get SSO configuration from environment variables
        confluence_url = os.getenv('CONFLUENCE_URL', 'https://confluence.example.com/')
        username = os.getenv('CONFLUENCE_USERNAME')

        if not space or not pages:
            return {'error': 'Confluence space and pages must be specified'}

        if not confluence_url or not username:
            return {
                'error': 'Confluence SSO configuration missing. Set CONFLUENCE_URL and CONFLUENCE_USERNAME environment variables.',
                'mock_data': 'Confluence pages would be scraped with SSO authentication here'
            }

        self.logger.info(f"Confluence configuration: URL={confluence_url}, Username={username}, Space={space}")

        # Check if selenium is available
        if not HAS_SELENIUM:
            return {
                'error': 'Selenium not installed. Install with: pip install selenium',
                'mock_data': 'Confluence pages would be scraped with SSO here'
            }

        collected_pages = []
        errors = []

        # Set up Edge WebDriver options for SSO authentication
        edge_options = Options()
        # Don't run headless for SSO - user may need to authenticate
        headless = os.getenv('WEBDRIVER_HEADLESS', 'false').lower() == 'true'
        if headless:
            edge_options.add_argument('--headless')
        edge_options.add_argument('--disable-gpu')
        edge_options.add_argument('--no-sandbox')
        edge_options.add_argument('--disable-dev-shm-usage')
        edge_options.add_argument('--disable-web-security')
        edge_options.add_argument('--allow-running-insecure-content')
        edge_options.add_argument('--disable-features=VizDisplayCompositor')

        # Set user data directory for session persistence
        user_data_dir = os.path.join(os.getcwd(), 'selenium_user_data')
        edge_options.add_argument(f'--user-data-dir={user_data_dir}')

        driver = None
        try:
            if webdriver_path and os.path.exists(webdriver_path):
                service = webdriver.EdgeService(executable_path=webdriver_path)
                driver = webdriver.Edge(service=service, options=edge_options)
            else:
                # Try to use Edge from PATH
                driver = webdriver.Edge(options=edge_options)

            # First, authenticate with SSO
            self._authenticate_confluence(driver, confluence_url, username)

            for page_title in pages:
                try:
                    # Try direct page access first (if you have page IDs)
                    page_url = self._construct_page_url(confluence_url, space, page_title)

                    self.logger.info(f"Attempting to access Confluence page: {page_title}")
                    self.logger.info(f"Page URL: {page_url}")

                    driver.get(page_url)

                    # Wait for page to load and handle authentication redirects
                    try:
                        # Wait for either content or login page
                        WebDriverWait(driver, 15).until(
                            lambda driver: (
                                driver.find_elements(By.CSS_SELECTOR, '.wiki-content, .page-content, .content') or
                                driver.find_elements(By.CSS_SELECTOR, '[data-testid*="login"], #loginButton, .login-form') or
                                'Page Not Found' in driver.title or
                                'Error' in driver.title
                            )
                        )
                    except TimeoutException:
                        self.logger.warning(f"Timeout waiting for page {page_title} to load")

                    # Check if we need to authenticate
                    if self._needs_authentication(driver):
                        self.logger.info(f"Authentication required for {page_title}, attempting SSO login")
                        self._handle_sso_redirect(driver, username)

                        # Wait again after authentication
                        time.sleep(3)
                        driver.get(page_url)

                        try:
                            WebDriverWait(driver, 10).until(
                                lambda driver: driver.find_elements(By.CSS_SELECTOR, '.wiki-content, .page-content, .content')
                            )
                        except TimeoutException:
                            pass

                    # Extract page content with enhanced selectors
                    page_content = self._extract_page_content(driver, page_title)

                    if page_content and len(page_content.strip()) > 100:  # Minimum content threshold
                        collected_pages.append({
                            'page_title': page_title,
                            'url': page_url,
                            'content': page_content,
                            'size': len(page_content),
                            'extraction_method': 'selenium_webdriver_sso',
                            'extraction_timestamp': time.time()
                        })
                        self.logger.info(f"Successfully extracted {len(page_content)} characters from: {page_title}")
                    else:
                        error_msg = f"Insufficient content extracted from {page_title}"
                        errors.append(error_msg)
                        self.logger.warning(error_msg)

                except Exception as e:
                    error_msg = f"Error accessing Confluence page {page_title}: {str(e)}"
                    errors.append(error_msg)
                    self.logger.error(error_msg)

        except Exception as e:
            return {'error': f'Error setting up Confluence web scraping: {str(e)}'}
        finally:
            if driver:
                driver.quit()

        return {
            'type': 'confluence',
            'space': space,
            'pages_requested': len(pages),
            'pages_collected': len(collected_pages),
            'collected_content': collected_pages,
            'errors': errors,
            'authentication_method': 'sso_with_edge_webdriver',
            'extraction_timestamp': time.time()
        }

    def _authenticate_confluence(self, driver, confluence_url: str, username: str):
        """Authenticate with Confluence using SSO approach"""
        try:
            # First, try to access the main Confluence page to trigger authentication
            driver.get(confluence_url)

            # Wait for login page or main dashboard
            try:
                WebDriverWait(driver, 10).until(
                    lambda driver: (
                        driver.find_elements(By.CSS_SELECTOR, '[data-testid*="login"], #loginButton, .login-form') or
                        driver.find_elements(By.CSS_SELECTOR, '.dashboard, .space-directory, #main-content')
                    )
                )
            except TimeoutException:
                self.logger.warning("Timeout waiting for Confluence login/dashboard page")

            # If login page is detected, attempt authentication
            if self._needs_authentication(driver):
                self.logger.info("Login page detected, attempting SSO authentication")

                # For SSO, we mainly rely on the browser's session persistence
                # and manual authentication through the browser
                login_successful = False

                # Approach 1: Form-based SSO login (username only)
                try:
                    login_successful = self._login_with_form(driver, username)
                except Exception as e:
                    self.logger.warning(f"Form-based SSO login failed: {e}")

                # Approach 2: Wait for manual SSO authentication
                if not login_successful:
                    self.logger.info("Waiting for SSO authentication (user may need to complete manually)")
                    try:
                        # Wait up to 30 seconds for user to complete SSO
                        WebDriverWait(driver, 30).until(
                            lambda driver: not self._needs_authentication(driver)
                        )
                        login_successful = True
                        self.logger.info("SSO authentication completed")
                    except TimeoutException:
                        self.logger.warning("SSO authentication timeout - proceeding anyway")

                if login_successful:
                    self.logger.info("Confluence SSO authentication successful")
                else:
                    self.logger.warning("SSO authentication not completed, but proceeding anyway")

            else:
                self.logger.info("No login page detected, assuming already authenticated or session active")

        except Exception as e:
            self.logger.error(f"Error during Confluence authentication: {e}")

    def _login_with_basic_auth(self, driver, confluence_url: str, username: str, api_token: str) -> bool:
        """Attempt basic authentication with API token"""
        try:
            # Construct URL with basic auth
            from urllib.parse import urlparse, urlunparse
            parsed_url = urlparse(confluence_url)
            auth_url = urlunparse((
                parsed_url.scheme,
                f"{username}:{api_token}@{parsed_url.netloc}",
                parsed_url.path,
                parsed_url.params,
                parsed_url.query,
                parsed_url.fragment
            ))

            driver.get(auth_url)

            # Wait for successful authentication
            try:
                WebDriverWait(driver, 10).until(
                    lambda driver: (
                        driver.find_elements(By.CSS_SELECTOR, '.dashboard, .space-directory') and
                        not driver.find_elements(By.CSS_SELECTOR, '[data-testid*="login"], .login-form')
                    )
                )
                return True
            except TimeoutException:
                return False

        except Exception as e:
            self.logger.error(f"Basic auth login failed: {e}")
            return False

    def _login_with_form(self, driver, username: str) -> bool:
        """Attempt form-based SSO login (username only)"""
        try:
            # Look for username/email field
            username_selectors = [
                '#username', '#email', '#os_username', '#userName',
                'input[name="username"]', 'input[name="email"]',
                'input[name="os_username"]', 'input[type="email"]'
            ]

            # Look for login/continue button (SSO doesn't usually need password field)
            login_selectors = [
                '#loginButton', '#login', '#continue', 'button[type="submit"]',
                'input[type="submit"]', '.login-button', '.continue-button',
                'button[data-testid*="login"]', 'button[data-testid*="continue"]'
            ]

            username_field = None
            for selector in username_selectors:
                try:
                    username_field = driver.find_element(By.CSS_SELECTOR, selector)
                    break
                except NoSuchElementException:
                    continue

            login_button = None
            for selector in login_selectors:
                try:
                    login_button = driver.find_element(By.CSS_SELECTOR, selector)
                    break
                except NoSuchElementException:
                    continue

            if username_field:
                username_field.clear()
                username_field.send_keys(username)
                time.sleep(1)

                if login_button:
                    login_button.click()
                else:
                    # Try pressing Enter on username field for SSO
                    username_field.send_keys('\n')

                # Wait for SSO redirect or authentication to complete
                try:
                    WebDriverWait(driver, 15).until(
                        lambda driver: (
                            driver.find_elements(By.CSS_SELECTOR, '.dashboard, .space-directory') or
                            'login.microsoftonline.com' in driver.current_url or
                            'sso' in driver.current_url.lower() or
                            not driver.find_elements(By.CSS_SELECTOR, '[data-testid*="login"], .login-form')
                        )
                    )
                    
                    # If redirected to SSO, that's considered success for now
                    if 'sso' in driver.current_url.lower() or 'login.microsoftonline.com' in driver.current_url:
                        self.logger.info("Successfully redirected to SSO login page")
                        return True
                    
                    return True
                except TimeoutException:
                    return False
            else:
                self.logger.warning("No username field found for form-based login")
                return False

        except Exception as e:
            self.logger.error(f"Form-based login failed: {e}")
            return False

    def _login_with_api_token_header(self, driver, username: str, api_token: str) -> bool:
        """Attempt login using API token in request headers"""
        try:
            # Use Chrome DevTools Protocol to set authorization header
            import base64

            # Create basic auth header
            credentials = base64.b64encode(f"{username}:{api_token}".encode()).decode()

            # Execute JavaScript to set authorization header for future requests
            driver.execute_cdp_cmd('Network.enable', {})
            driver.execute_cdp_cmd('Network.setExtraHTTPHeaders', {
                'headers': {
                    'Authorization': f'Basic {credentials}'
                }
            })

            return True

        except Exception as e:
            self.logger.error(f"API token header approach failed: {e}")
            return False

    def _needs_authentication(self, driver) -> bool:
        """Check if the current page requires authentication"""
        try:
            # Check for login page indicators
            login_indicators = [
                '[data-testid*="login"]', '#loginButton', '.login-form',
                '#username', '#password', '#os_username', '#os_password',
                '.login-page', '.auth-form'
            ]

            for indicator in login_indicators:
                try:
                    if driver.find_elements(By.CSS_SELECTOR, indicator):
                        return True
                except:
                    continue

            # Check page title for login/auth keywords
            title_keywords = ['login', 'sign in', 'authenticate', 'access denied', 'unauthorized']
            page_title = driver.title.lower()

            for keyword in title_keywords:
                if keyword in page_title:
                    return True

            return False

        except Exception as e:
            self.logger.warning(f"Error checking authentication status: {e}")
            return False

    def _handle_sso_redirect(self, driver, username: str):
        """Handle SSO redirect authentication"""
        try:
            # Wait for SSO redirect or login form
            WebDriverWait(driver, 10).until(
                lambda driver: (
                    driver.find_elements(By.CSS_SELECTOR, '[data-testid*="login"], #loginButton, .login-form') or
                    driver.find_elements(By.CSS_SELECTOR, '.dashboard, .space-directory')
                )
            )

            # If still on login page, try authentication
            if self._needs_authentication(driver):
                if self._login_with_form(driver, username):
                    self.logger.info("SSO redirect handled successfully")
                else:
                    self.logger.warning("SSO redirect authentication failed")
            else:
                self.logger.info("SSO redirect completed automatically")

        except Exception as e:
            self.logger.error(f"Error handling SSO redirect: {e}")

    def _construct_page_url(self, confluence_url: str, space: str, page_identifier: str) -> str:
        """Construct the direct URL for a Confluence page"""
        # Clean the URLs
        base_url = confluence_url.rstrip('/')
        clean_space = space.strip()

        # Check if page_identifier is a numeric ID (like "2290780156")
        if page_identifier.isdigit():
            # Use direct page ID URL pattern
            return f"{base_url}/spaces/{clean_space}/pages/{page_identifier}"
        else:
            # Use page title patterns for backward compatibility
            url_patterns = [
                f"{base_url}/display/{clean_space}/{page_identifier.replace(' ', '+')}",
                f"{base_url}/wiki/spaces/{clean_space}/pages/search?query={page_identifier.replace(' ', '+')}",
                f"{base_url}/spaces/{clean_space}/pages?q={page_identifier.replace(' ', '+')}",
                f"{base_url}/wiki/spaces/{clean_space}/pages/{page_identifier.replace(' ', '_')}"
            ]
            # For now, return the most generic pattern
            return url_patterns[1]  # Search pattern is most reliable

    def _extract_page_content(self, driver, page_title: str) -> str:
        """Extract page content using comprehensive selectors"""
        try:
            # Enhanced content selectors for different Confluence versions
            content_selectors = [
                # Modern Confluence
                '.page-content',
                '.wiki-content',
                '.content',

                # Older Confluence versions
                '#main-content',
                '#content',
                '.pageSection',

                # Generic content areas
                'article',
                'main',
                '.container',

                # Fallback
                'body'
            ]

            page_content = ""
            best_content = ""

            for selector in content_selectors:
                try:
                    elements = driver.find_elements(By.CSS_SELECTOR, selector)
                    if elements:
                        for element in elements:
                            content = element.text.strip()
                            if content and len(content) > len(best_content):
                                best_content = content
                                break
                except Exception as e:
                    self.logger.debug(f"Selector {selector} failed: {e}")
                    continue

            # Clean up the content
            if best_content:
                # Remove navigation elements, footers, etc.
                lines = best_content.split('\n')
                filtered_lines = []

                for line in lines:
                    line = line.strip()
                    if line and len(line) > 3:  # Filter out very short lines
                        # Skip common navigation/footer text
                        skip_keywords = [
                            'skip to content', 'navigation', 'footer', 'copyright',
                            'terms of use', 'privacy policy', 'last modified',
                            'view page source', 'edit this page'
                        ]

                        if not any(keyword in line.lower() for keyword in skip_keywords):
                            filtered_lines.append(line)

                page_content = '\n'.join(filtered_lines)

            return page_content

        except Exception as e:
            self.logger.error(f"Error extracting page content for {page_title}: {e}")
            return ""

    def _process_image_content(self, image_path: str) -> str:
        """Process image content using LLM vision capabilities and OCR"""
        try:
            if not HAS_PIL:
                return "Image processing not available (PIL not installed)"
            
            # Load and process image
            with Image.open(image_path) as img:
                # Convert to RGB if necessary
                if img.mode != 'RGB':
                    img = img.convert('RGB')
                
                # Resize if too large (max 2048x2048 for LLM processing)
                max_size = 2048
                if img.width > max_size or img.height > max_size:
                    img.thumbnail((max_size, max_size), Image.Resampling.LANCZOS)
                
                # Convert to base64 for LLM processing
                buffer = io.BytesIO()
                img.save(buffer, format='JPEG', quality=85)
                img_base64 = base64.b64encode(buffer.getvalue()).decode()
                
                # Use OCR as fallback if available
                ocr_text = ""
                if HAS_OCR:
                    try:
                        ocr_text = pytesseract.image_to_string(img)
                    except Exception as e:
                        print(f"OCR failed: {e}")
                
                # Return structured image information
                return f"""**Image Analysis:**
- File: {image_path}
- Dimensions: {img.width}x{img.height}
- Format: {img.format}
- Mode: {img.mode}

**OCR Text Extraction:**
{ocr_text if ocr_text else "OCR not available or no text detected"}

**Image Content Description:**
[This image contains visual information that would be processed by LLM vision capabilities. The base64 encoded image data is available for LLM analysis.]

**Base64 Data Length:** {len(img_base64)} characters
"""
                
        except Exception as e:
            return f"Error processing image {image_path}: {str(e)}"

    def _extract_images_from_pdf(self, pdf_path: str) -> List[str]:
        """Extract images from PDF for processing"""
        extracted_images = []
        
        if not HAS_PYPDF2 and not HAS_PDFPLUMBER:
            return extracted_images
        
        try:
            if HAS_PDFPLUMBER:
                # Use pdfplumber for better image extraction
                import pdfplumber
                with pdfplumber.open(pdf_path) as pdf:
                    for page_num, page in enumerate(pdf.pages):
                        # Extract images from page
                        if hasattr(page, 'images') and page.images:
                            for img in page.images:
                                # This is a simplified approach - in practice, you'd extract the actual image data
                                extracted_images.append(f"Image from page {page_num + 1}: {img}")
            
            elif HAS_PYPDF2:
                # Use PyPDF2 for basic image extraction
                import PyPDF2
                with open(pdf_path, 'rb') as file:
                    pdf_reader = PyPDF2.PdfReader(file)
                    for page_num, page in enumerate(pdf_reader.pages):
                        if '/XObject' in page['/Resources']:
                            xObject = page['/Resources']['/XObject'].get_object()
                            for obj in xObject:
                                if xObject[obj]['/Subtype'] == '/Image':
                                    extracted_images.append(f"Image from page {page_num + 1}: {obj}")
        
        except Exception as e:
            print(f"Error extracting images from PDF {pdf_path}: {e}")
        
        return extracted_images

    def _classify_image_content(self, image_description: str) -> Dict[str, List[str]]:
        """Classify image content into relevant categories"""
        classification = {
            'requirements': [],
            'logical_design': [],
            'implementation': [],
            'service_design': [],
            'architecture': [],
            'compliance': [],
            'project_overview': [],
            'other': []
        }
        
        image_lower = image_description.lower()
        
        # Classify based on image content description
        if any(keyword in image_lower for keyword in [
            'requirement', 'user story', 'use case', 'acceptance criteria', 'functional requirement'
        ]):
            classification['requirements'].append(image_description)
        
        elif any(keyword in image_lower for keyword in [
            'architecture', 'diagram', 'design', 'component', 'system', 'solution'
        ]):
            classification['architecture'].append(image_description)
        
        elif any(keyword in image_lower for keyword in [
            'implementation', 'deployment', 'process', 'workflow', 'procedure'
        ]):
            classification['implementation'].append(image_description)
        
        elif any(keyword in image_lower for keyword in [
            'service', 'api', 'microservice', 'sla', 'operation'
        ]):
            classification['service_design'].append(image_description)
        
        elif any(keyword in image_lower for keyword in [
            'compliance', 'security', 'policy', 'governance', 'audit'
        ]):
            classification['compliance'].append(image_description)
        
        elif any(keyword in image_lower for keyword in [
            'project', 'overview', 'summary', 'objective', 'goal'
        ]):
            classification['project_overview'].append(image_description)
        
        else:
            classification['other'].append(image_description)
        
        return classification
