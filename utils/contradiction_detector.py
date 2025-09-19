import re
import spacy
from sentence_transformers import SentenceTransformer, util
from datetime import datetime

# Load models
nlp = spacy.load("en_core_web_sm")
sentence_model = SentenceTransformer('all-MiniLM-L6-v2')

def detect_contradictions(documents):
    contradictions = []
    
    # Extract sentences with context
    all_sentences = []
    for doc in documents:
        sentences = extract_sentences_with_context(doc['content'], doc['filename'])
        all_sentences.extend(sentences)
    
    # Rule-based detection for numbers, dates, percentages
    contradictions.extend(detect_numeric_contradictions(all_sentences))
    
    # Semantic similarity detection for meaning-based contradictions
    contradictions.extend(detect_semantic_contradictions(all_sentences))
    
    return contradictions

def extract_sentences_with_context(text, filename):
    doc = nlp(text)
    sentences = []
    
    for sent in doc.sents:
        # Look for numerical values, dates, percentages
        has_relevant_data = any(ent.label_ in ['DATE', 'TIME', 'PERCENT', 'MONEY', 'QUANTITY'] for ent in sent.ents)
        has_important_words = any(token.text.lower() in ['must', 'require', 'deadline', 'policy', 'rule'] for token in sent)
        
        if has_relevant_data or has_important_words:
            sentences.append({
                'text': sent.text,
                'filename': filename,
                'entities': [{'text': ent.text, 'label': ent.label_} for ent in sent.ents]
            })
    
    return sentences

def detect_numeric_contradictions(sentences):
    contradictions = []
    
    # Group sentences by type of data they contain
    percentage_sentences = [s for s in sentences if any(e['label'] == 'PERCENT' for e in s['entities'])]
    date_sentences = [s for s in sentences if any(e['label'] in ['DATE', 'TIME'] for e in s['entities'])]
    quantity_sentences = [s for s in sentences if any(e['label'] in ['MONEY', 'QUANTITY'] for e in s['entities'])]
    
    # Check for percentage contradictions
    percentage_values = {}
    for sent in percentage_sentences:
        for ent in sent['entities']:
            if ent['label'] == 'PERCENT':
                value = extract_numeric_value(ent['text'])
                key = generate_context_key(sent['text'])
                
                if key in percentage_values:
                    if abs(percentage_values[key]['value'] - value) > 1:  # More than 1% difference
                        contradictions.append({
                            'type': 'percentage',
                            'severity': 'high',
                            'message': f"Different percentage values found: {percentage_values[key]['value']}% vs {value}%",
                            'sources': [
                                {'text': percentage_values[key]['sentence'], 'file': percentage_values[key]['filename']},
                                {'text': sent['text'], 'file': sent['filename']}
                            ]
                        })
                else:
                    percentage_values[key] = {'value': value, 'sentence': sent['text'], 'filename': sent['filename']}
    
    # Similar logic for dates and quantities...
    
    return contradictions

def detect_semantic_contradictions(sentences):
    contradictions = []
    # Implementation using sentence transformers to find semantic contradictions
    return contradictions

def extract_numeric_value(text):
    # Extract numeric value from text like "75%"
    numbers = re.findall