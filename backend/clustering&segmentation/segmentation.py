import spacy
import re
from typing import Tuple, List, Dict
import numpy as np
from sklearn.cluster import DBSCAN, KMeans
from sentence_transformers import SentenceTransformer
from sklearn.metrics.pairwise import cosine_similarity
from transformers import T5ForConditionalGeneration, T5Tokenizer

# Load SpaCy model for linguistic parsing
nlp = spacy.load("en_core_web_md")

def segment_prompt_advanced(prompt: str) -> Tuple[str, List[str]]:
    """
    Segment a prompt into primary and complementary parts using linguistic structure.
    
    Args:
        prompt: The input prompt text
        
    Returns:
        A tuple of (primary_part, complementary_parts)
    """
    # Clean and preprocess the prompt
    prompt = prompt.strip()
    
    # Parse the prompt with SpaCy
    doc = nlp(prompt)
    
    # Try to identify main clauses and dependent clauses
    main_clause = ""
    complementary_parts = []
    
    # First attempt: Use sentence segmentation if available
    sentences = list(doc.sents)
    
    if len(sentences) > 1:
        # Multiple sentences - first is likely the primary part
        main_clause = sentences[0].text
        complementary_parts = [sent.text for sent in sentences[1:]]
    else:
        # Single sentence - try clause separation based on syntax
        # Look for coordinating conjunctions, commas, colons, semicolons
        split_points = []
        for i, token in enumerate(doc):
            if token.pos_ == "CCONJ" or token.text in [",", ":", ";"]:
                split_points.append(i)
        
        if split_points:
            # Use the first major split point
            main_clause = doc[:split_points[0]].text
            current_start = split_points[0] + 1
            
            # Process remaining split points
            for point in split_points[1:] + [len(doc)]:
                if current_start < point:
                    part_text = doc[current_start:point].text.strip()
                    if part_text:
                        complementary_parts.append(part_text)
                current_start = point + 1
        else:
            # Fall back to heuristic: First 1/3 of text is primary if long enough
            if len(prompt) > 30:
                split_index = len(prompt) // 3
                main_clause = prompt[:split_index]
                remainder = prompt[split_index:].strip()
                if remainder:
                    complementary_parts = [remainder]
            else:
                # For short prompts with no clear split, just use the whole thing as primary
                main_clause = prompt
    
    # Clean up the segments
    main_clause = re.sub(r'^[,;:\s]+|[,;:\s]+$', '', main_clause).strip()
    complementary_parts = [re.sub(r'^[,;:\s]+|[,;:\s]+$', '', part).strip() 
                          for part in complementary_parts if part.strip()]
    
    # For cases where the segmentation produced empty or very short primary parts
    if len(main_clause) < 10 and complementary_parts:
        main_clause = complementary_parts[0]
        complementary_parts = complementary_parts[1:]
    
    return main_clause, complementary_parts