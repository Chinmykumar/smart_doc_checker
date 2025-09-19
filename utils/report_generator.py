# backend/utils/report_generator.py

def generate_report(text, contradictions=None):
    """
    Generate a simple report based on the given text and contradictions detected.
    
    Args:
        text (str): The text to include in the report.
        contradictions (list, optional): List of contradictions found, default is None.
        
    Returns:
        dict: A report dictionary with summary.
    """
    if contradictions is None:
        contradictions = []

    report = {
        "text_length": len(text),
        "num_contradictions": len(contradictions),
        "contradictions": contradictions,
        "summary": text[:200] + ("..." if len(text) > 200 else "")
    }
    return report

# Optional: test block
if __name__ == "__main__":
    sample_text = "This is a sample text for testing the report generator."
    sample_contradictions = ["Contradiction 1", "Contradiction 2"]
    print(generate_report(sample_text, sample_contradictions))
