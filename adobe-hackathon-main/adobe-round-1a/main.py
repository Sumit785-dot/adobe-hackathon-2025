#!/usr/bin/env python3
import os
import json
import sys
from text import extract_title_and_outline  # Import the function directly

def main():
    # Get input PDF path
    if len(sys.argv) > 1:
        pdf_path = sys.argv[1]
    else:
        pdf_files = [f for f in os.listdir('.') if f.endswith('.pdf')]
        if pdf_files:
            pdf_path = pdf_files[0]
        else:
            print(json.dumps({"title": "", "outline": []}, indent=4))
            return
    
    if not pdf_path or not os.path.exists(pdf_path):
        print(json.dumps({"title": "", "outline": []}, indent=4))
        return
    
    try:
        # Use the function directly (no class instantiation needed)
        result = extract_title_and_outline(pdf_path)
        
        schema_result = {
            "title": result.get("title", "").strip(),
            "outline": result.get("outline", [])
        }
        
        validated_outline = []
        for item in schema_result["outline"]:
            if isinstance(item, dict) and all(key in item for key in ["level", "text", "page"]):
                validated_outline.append({
                    "level": str(item["level"]),
                    "text": str(item["text"]).strip(),
                    "page": int(item["page"])
                })
        
        schema_result["outline"] = validated_outline
        print(json.dumps(schema_result, indent=4, ensure_ascii=False))
        
    except Exception as e:
        print(json.dumps({"title": "", "outline": []}, indent=4))

if __name__ == "__main__":
    main()
