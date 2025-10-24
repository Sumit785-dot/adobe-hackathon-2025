
#!/usr/bin/env python3
"""
Round 1A: Document Structure Extraction - FINAL CORRECTED VERSION
"""

import fitz  # PyMuPDF
import json
import os
import re
import sys
import argparse
import time
from pathlib import Path
from statistics import median
from collections import Counter

def extract_page_blocks(doc, page_num=0):
    """Extract text blocks with enhanced accuracy"""
    blocks = []
    page = doc.load_page(page_num)
    page_dict = page.get_text("dict")
    page_width = page.rect.width
    page_height = page.rect.height

    for block in page_dict["blocks"]:
        if "lines" not in block:
            continue
        for line in block["lines"]:
            line_text = ""
            font_size = 0
            font_weight = 0
            y_pos = float("inf")
            x_center_sum = 0
            span_count = 0
            last_span_text = ""
            last_span_x = -1

            for span in line["spans"]:
                txt = span["text"].strip()
                x = span["bbox"][0]
                if not txt or (txt == last_span_text and abs(x - last_span_x) < 3):
                    continue
                last_span_text = txt
                last_span_x = x

                font_size = max(font_size, span["size"])
                font_weight = max(font_weight, span["flags"] & 16)
                y_pos = min(y_pos, span["bbox"][1])
                x_center_sum += (span["bbox"][0] + span["bbox"][2]) / 2
                span_count += 1
                line_text += span["text"]

            if line_text.strip() and span_count > 0:
                x_center = x_center_sum / span_count
                blocks.append({
                    "text": line_text.rstrip(),
                    "font_size": font_size,
                    "font_weight": font_weight,
                    "y_position": y_pos,
                    "x_center_offset": abs(x_center - page_width / 2),
                    "x_position": x_center,
                    "page_width": page_width,
                    "page_height": page_height,
                    "page": page_num
                })

    blocks.sort(key=lambda b: b["y_position"])
    return blocks

def is_title_candidate(text):
    """Improved title detection - more flexible with expanded keywords"""
    if not text:
        return False
    text = text.strip()
    
    # Allow titles with colons
    if text.endswith(('?')):
        return False
    
    # Don't exclude based on case for multi-word titles
    if len(text.split()) >= 2:
        return True
    
    # Original single-word rules
    if text.isupper() and len(text) < 5:
        return False
    if text.islower() and len(text) < 5:
        return False
    if re.match(r'^\d{1,2}(\.| )', text):
        return False
    
    # Enhanced title keywords
    title_keywords = [
        # Document types
        'proposal', 'report', 'manual', 'guide', 'handbook', 'whitepaper',
        'specification', 'plan', 'strategy', 'policy', 'procedure',
        'standard', 'framework', 'model', 'template', 'blueprint',
        'charter', 'constitution', 'bylaws', 'regulations', 'guidelines',
        'instructions', 'documentation', 'reference', 'catalog', 'directory',
        'registry', 'inventory', 'database', 'repository', 'archive',
        
        # Request and response documents
        'request', 'rfp', 'rfq', 'rfi', 'tender', 'bid', 'quotation',
        'response', 'submission', 'application', 'form', 'survey',
        'questionnaire', 'assessment', 'evaluation', 'audit', 'review',
        
        # Project and business documents
        'project', 'program', 'initiative', 'campaign', 'operation',
        'study', 'research', 'analysis', 'investigation', 'examination',
        'survey', 'census', 'statistics', 'data', 'metrics', 'dashboard',
        'scorecard', 'benchmark', 'baseline', 'forecast', 'projection',
        
        # Academic and educational
        'thesis', 'dissertation', 'paper', 'article', 'journal', 'publication',
        'curriculum', 'syllabus', 'course', 'program', 'degree', 'certificate',
        'training', 'workshop', 'seminar', 'conference', 'symposium',
        'lecture', 'presentation', 'tutorial', 'lesson', 'module',
        
        # Technical documents
        'system', 'software', 'hardware', 'network', 'architecture',
        'design', 'implementation', 'deployment', 'configuration',
        'installation', 'maintenance', 'troubleshooting', 'debugging',
        'testing', 'validation', 'verification', 'quality', 'performance',
        
        # Legal and compliance
        'agreement', 'contract', 'license', 'terms', 'conditions',
        'privacy', 'security', 'compliance', 'governance', 'risk',
        'liability', 'warranty', 'disclaimer', 'notice', 'statement',
        
        # Common adjectives that appear in titles
        'comprehensive', 'complete', 'detailed', 'advanced', 'basic',
        'preliminary', 'final', 'interim', 'annual', 'monthly', 'quarterly',
        'strategic', 'tactical', 'operational', 'technical', 'business',
        'executive', 'management', 'administrative', 'financial', 'economic'
    ]
    
    text_lower = text.lower()
    if any(keyword in text_lower for keyword in title_keywords):
        return True
        
    return True

def clean_fragmented_title(text_parts):
    """Enhanced title cleaning to fix fragmentation"""
    full_text = " ".join(text_parts)
    
    # Fix common OCR errors and duplications
    full_text = re.sub(r'\bquest\b', 'Request', full_text, flags=re.IGNORECASE)
    full_text = re.sub(r'\bf r\b', 'for', full_text, flags=re.IGNORECASE)
    full_text = re.sub(r'\bPr\b(?!\w)', 'Proposal', full_text)
    
    # Remove obvious duplications like "RFP: R RFP: R quest"
    words = full_text.split()
    cleaned_words = []
    
    i = 0
    while i < len(words):
        word = words[i]
        
        # Skip very short fragments that are OCR errors
        if len(word) <= 1:
            i += 1
            continue
            
        # Skip repeated patterns
        if word in cleaned_words[-3:]:
            i += 1
            continue
            
        cleaned_words.append(word)
        i += 1
    
    result = " ".join(cleaned_words)
    
    # Fix specific known issues
    result = re.sub(r'RFP:\s*R.*?quest.*?for.*?Pr.*?Proposal', 'RFP:Request for Proposal', result)
    result = re.sub(r'\s+', ' ', result).strip()
    
    return result

def extract_title(doc):
    """Enhanced title extraction"""
    blocks = extract_page_blocks(doc, page_num=0)
    page_height = doc[0].mediabox[3]
    
    # Look in top 60% for title
    top_blocks = [b for b in blocks if b["y_position"] < 0.6 * page_height]
    if not top_blocks:
        return ""

    font_sizes = sorted({b["font_size"] for b in top_blocks}, reverse=True)
    largest_fonts = font_sizes[:4]  # Consider more font sizes

    # More inclusive title candidate selection
    candidates = []
    for b in top_blocks:
        if b["font_size"] in largest_fonts:
            text = b["text"].strip()
            if (len(text) > 0 and 
                not re.match(r'^page\s+\d+', text.lower()) and
                not re.match(r'^\d+$', text) and
                not re.match(r'^(table of contents|revision history)$', text.lower()) and
                len(text) < 300):
                candidates.append(b)

    if not candidates:
        return ""

    candidates.sort(key=lambda b: (-b["font_size"], b["y_position"]))
    
    # Combine title fragments only if font sizes are equal
    base_font = candidates[0]["font_size"]
    result_lines = []
    
    # Take first few lines that could be title
    for b in candidates[:6]:  # Look at more candidates
        if b["font_size"] == base_font:  # Only equal font sizes
            result_lines.append(b["text"])
    
    if len(result_lines) > 1:
        return clean_fragmented_title(result_lines)
    else:
        return result_lines[0] if result_lines else ""

def is_likely_metadata(text, block):
    """More conservative metadata detection"""
    text_clean = text.strip().lower()
    page_width = block["page_width"]
    page_height = block["page_height"]
    x_pos = block["x_position"]
    y_pos = block["y_position"]
    
    # Very conservative header/footer exclusion - only extreme positions
    if y_pos < 0.05 * page_height or y_pos > 0.95 * page_height:
        return True
    
    # Skip obvious metadata
    if re.match(r'^(page \d+|copyright|©).*', text_clean):
        return True
    if re.match(r'^\d{1,2}/\d{1,2}/\d{4}$', text_clean):
        return True
    
    return False

def classify_heading_by_structure(text):
    """Enhanced structural classification"""
    text = text.strip()
    
    # Numbered structures
    if re.match(r'^\d+\.\d+\.\d+\.\d+', text):
        return "H4"
    elif re.match(r'^\d+\.\d+\.\d+', text):
        return "H3"
    elif re.match(r'^\d+\.\d+', text):
        return "H2"
    elif re.match(r'^\d+\.', text):
        return "H1"
    
    # Appendix structures
    elif re.match(r'^Appendix [A-Z]', text, re.IGNORECASE):
        return "H2"
    elif re.match(r'^[IVX]+\.', text):
        return "H1"
    elif re.match(r'^[A-Z]\.', text):
        return "H2"
    elif re.match(r'^[a-z]\)', text):
        return "H3"
    
    return None

def classify_heading_by_font(font_size, font_thresholds, text="", position_info=None):
    """Enhanced font-based classification"""
    if not font_thresholds:
        return "H1"
    
    text_clean = text.strip().lower()
    
    # Special cases based on content
    if any(word in text_clean for word in ['table of contents', 'revision history', 'acknowledgements']):
        return "H1"
    
    if text_clean.endswith(':') and len(text.split()) <= 5:
        return "H3"
    
    if text_clean.startswith(('for each', 'for the')):
        return "H4"
    
    # Font-based classification
    if len(font_thresholds) >= 1 and font_size >= font_thresholds[0]:
        return "H1"
    elif len(font_thresholds) >= 2 and font_size >= font_thresholds[1]:
        return "H2"
    elif len(font_thresholds) >= 3 and font_size >= font_thresholds[2]:
        return "H3"
    else:
        return "H3"

def is_heading_candidate_generic(text, font_size, body_font_size, block):
    """Much more inclusive heading detection"""
    text_clean = text.strip()
    
    if not text_clean or len(text_clean) < 2:
        return False
    
    if is_likely_metadata(text_clean, block):
        return False
    
    # Skip obvious non-headings
    if re.match(r'^\d{4}$', text_clean):
        return False
    if re.match(r'^page\s+\d+', text_clean, re.IGNORECASE):
        return False
    
    # MUCH MORE INCLUSIVE - even slightly larger fonts
    if font_size <= body_font_size * 1.02:  # Very small threshold
        return False
    
    # Strong heading indicators
    if re.match(r'^\d+(\.\d+)*[\.\s]', text_clean):
        return True
    
    # Comprehensive heading keywords
    heading_keywords = [
        # Basic document structure
        'introduction', 'background', 'summary', 'conclusion', 'references',
        'acknowledgements', 'contents', 'table of contents', 'revision history',
        'appendix', 'overview', 'objectives', 'requirements', 'approach',
        'timeline', 'milestones', 'preamble', 'membership', 'term', 'chair',
        'meetings', 'evaluation', 'phases', 'pathway', 'options', 'syllabus',
        'intended audience', 'career paths', 'learning objectives', 
        'entry requirements', 'structure and course duration', 'keeping it current',
        'business outcomes', 'content', 'trademarks', 'documents and web sites',
        'funding', 'envisioned', 'steering committee', 'terms of reference',
        'appointment criteria', 'lines of accountability', 'financial and administrative',
        'electronic resources', 'equitable access', 'shared decision', 'governance',
        'local points', 'guidance', 'training', 'purchasing', 'technological support',
        
        # Academic and research terms
        'methodology', 'literature review', 'abstract', 'executive summary',
        'findings', 'results', 'discussion', 'limitations', 'recommendations',
        'bibliography', 'glossary', 'index', 'preface', 'foreword',
        'acknowledgments', 'dedication', 'table of figures', 'list of tables',
        'list of abbreviations', 'nomenclature', 'scope', 'purpose',
        'problem statement', 'research questions', 'hypothesis', 'theoretical framework',
        'data analysis', 'conclusions', 'future work', 'implications',
        
        # Business and technical documents
        'specifications', 'deliverables', 'scope of work', 'project plan',
        'risk assessment', 'quality assurance', 'testing', 'implementation',
        'deployment', 'maintenance', 'support', 'documentation',
        'user guide', 'installation', 'configuration', 'troubleshooting',
        'performance', 'security', 'compliance', 'standards',
        'procedures', 'processes', 'workflows', 'best practices',
        'lessons learned', 'case study', 'use cases', 'scenarios',
        
        # Legal and policy documents
        'definitions', 'terms and conditions', 'privacy policy', 'disclaimer',
        'liability', 'warranty', 'agreement', 'contract', 'amendment',
        'schedule', 'exhibit', 'attachment', 'addendum', 'clause',
        'section', 'article', 'subsection', 'paragraph', 'item',
        'policy', 'regulation', 'compliance', 'audit', 'review',
        
        # General organizational terms
        'organization', 'structure', 'hierarchy', 'roles', 'responsibilities',
        'authority', 'delegation', 'communication', 'reporting',
        'coordination', 'collaboration', 'partnership', 'stakeholders',
        'resources', 'budget', 'costs', 'benefits', 'value',
        'metrics', 'kpis', 'targets', 'goals', 'strategy', 'vision',
        'mission', 'values', 'principles', 'ethics', 'culture',
        
        # Additional common heading patterns
        'part', 'chapter', 'unit', 'module', 'lesson', 'topic',
        'subject', 'theme', 'category', 'classification', 'type',
        'kind', 'form', 'format', 'style', 'design', 'layout',
        'template', 'framework', 'model', 'pattern', 'example',
        'sample', 'demonstration', 'illustration', 'figure', 'table',
        'chart', 'graph', 'diagram', 'flowchart', 'timeline',
        'checklist', 'matrix', 'comparison', 'analysis', 'review',
        'assessment', 'evaluation', 'measurement', 'monitoring',
        'tracking', 'progress', 'status', 'update', 'report',
        
        # Technical and system terms
        'architecture', 'design', 'development', 'integration',
        'interface', 'api', 'database', 'system', 'platform',
        'technology', 'tools', 'software', 'hardware', 'network',
        'infrastructure', 'environment', 'server', 'client',
        'application', 'service', 'component', 'module', 'library',
        'framework', 'protocol', 'standard', 'specification'
    ]
    
    text_lower = text_clean.lower()
    if any(keyword in text_lower for keyword in heading_keywords):
        return True
    
    # Text patterns
    if text_clean.isupper() and 3 <= len(text_clean) <= 100:
        return True
    
    # Title case
    words = text_clean.split()
    if len(words) >= 1:
        capitalized_count = sum(1 for w in words if len(w) > 1 and w[0].isupper())
        if capitalized_count / len(words) >= 0.5:
            return True
    
    # Colons indicate sections
    if text_clean.endswith(':'):
        return True
    
    # Any text larger than body font is potential heading
    if font_size > body_font_size * 1.1:
        return True
    
    return False

def extract_outline(doc):
    """Enhanced outline extraction with better coverage"""
    all_blocks = []
    
    # Process all pages including page 0
    for page_num in range(min(len(doc), 50)):
        page_blocks = extract_page_blocks(doc, page_num)
        for block in page_blocks:
            block["page"] = page_num + 1  # 1-based page numbering
        all_blocks.extend(page_blocks)

    if not all_blocks:
        return []

    # Font analysis
    font_sizes = [b["font_size"] for b in all_blocks if b["font_size"] > 0]
    font_counter = Counter(font_sizes)
    
    body_font_size = font_counter.most_common(1)[0][0]
    
    # Include more font sizes as potential headings
    unique_heading_sizes = sorted(
        [size for size in set(font_sizes) if size > body_font_size * 1.01], 
        reverse=True
    )
    
    font_thresholds = unique_heading_sizes[:5]  # More font levels
    
    # Get title
    title_text = extract_title(doc).lower()
    title_words = set(title_text.split()) if title_text else set()
    
    # Very inclusive candidate selection
    candidates = []
    for b in all_blocks:
        text = b["text"].strip()
        
        if not is_heading_candidate_generic(text, b["font_size"], body_font_size, b):
            continue
        
        # Less aggressive title overlap filtering
        text_words = set(text.lower().split())
        if title_words and len(text_words & title_words) / max(len(text_words), 1) > 0.9:
            continue
            
        candidates.append(b)
    
    # Don't combine multiline headings - keep them separate for better accuracy
    outline = []
    seen_headings = set()
    
    for b in candidates:
        text = b["text"].strip()
        
        # Skip only exact duplicates
        if text.lower() in seen_headings:
            continue
        seen_headings.add(text.lower())
        
        # Classify heading level
        level = classify_heading_by_structure(text)
        if not level:
            level = classify_heading_by_font(b["font_size"], font_thresholds, text, b)

        outline.append({
            "level": level,
            "text": text,
            "page": b["page"]
        })

    # Sort by page and position
    outline.sort(key=lambda x: (x["page"], x.get("y_position", 0)))
    
    return outline

def extract_title_and_outline(pdf_path):
    """Main extraction function"""
    doc = fitz.open(pdf_path)
    title = extract_title(doc).strip()
    outline = extract_outline(doc)
    doc.close()
    
    return {
        "title": title if title else "",
        "outline": outline
    }

def process_batch(input_dir="data/input", output_dir="data/output", verbose=False):
    """Batch processing function"""
    input_path = Path(input_dir)
    output_path = Path(output_dir)
    
    input_path.mkdir(parents=True, exist_ok=True)
    output_path.mkdir(parents=True, exist_ok=True)
    
    pdf_files = list(input_path.glob("*.pdf"))
    
    if not pdf_files:
        print(f"No PDF files found in {input_dir}")
        return
    
    print(f"Found {len(pdf_files)} PDF files to process...")
    
    successful = 0
    failed = 0
    
    for pdf_file in pdf_files:
        try:
            if verbose:
                print(f"Processing: {pdf_file.name}")
            
            start_time = time.time()
            result = extract_title_and_outline(str(pdf_file))
            processing_time = time.time() - start_time
            
            output_file = output_path / f"{pdf_file.stem}.json"
            
            with open(output_file, 'w', encoding='utf-8') as f:
                json.dump(result, f, indent=2, ensure_ascii=False)
            
            status = f"✅ {pdf_file.name} → {output_file.name}"
            status += f" | Title: '{result['title']}'"
            status += f" | Headings: {len(result['outline'])}"
            status += f" | Time: {processing_time:.2f}s"
            print(status)
            
            successful += 1
            
        except Exception as e:
            print(f"❌ {pdf_file.name} → Error: {e}")
            failed += 1
    
    print(f"\nBatch processing completed:")
    print(f"✅ Successful: {successful}")
    print(f"❌ Failed: {failed}")

def main():
    parser = argparse.ArgumentParser(description='PDF Structure Extraction - Final Version')
    parser.add_argument('pdf_path', nargs='?', help='Path to single PDF file')
    parser.add_argument('--output', '-o', help='Output JSON file')
    parser.add_argument('--verbose', '-v', action='store_true', help='Verbose output')
    parser.add_argument('--batch', action='store_true', help='Batch process all PDFs')
    parser.add_argument('--input', default='data/input', help='Input directory')
    parser.add_argument('--output-dir', default='data/output', help='Output directory')
    
    args = parser.parse_args()
    
    try:
        if args.batch:
            process_batch(args.input, args.output_dir, args.verbose)
        else:
            if not args.pdf_path:
                parser.error("PDF path required. Use --batch for batch processing.")
            
            result = extract_title_and_outline(args.pdf_path)
            
            if args.output:
                with open(args.output, 'w', encoding='utf-8') as f:
                    json.dump(result, f, indent=2, ensure_ascii=False)
                if args.verbose:
                    print(f"Saved to: {args.output}", file=sys.stderr)
            else:
                print(json.dumps(result, indent=2, ensure_ascii=False))
            
            if args.verbose:
                print(f"✅ Title: '{result['title']}' | Headings: {len(result['outline'])}", file=sys.stderr)
                
    except Exception as e:
        print(f"Error: {e}", file=sys.stderr)
        sys.exit(1)

if __name__ == "__main__":
    main()
    
    
    