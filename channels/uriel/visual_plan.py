"""Repair legacy three-picture rotations with explicit sentence subjects, free only.

Curated non-rotating plans are preserved. Stock photographs illustrate the subject;
they are not documentary evidence of the named historical event.
"""
import re

# Concrete things a free photograph can show, not imaginary crime reconstructions.
SUBJECTS = (
    (r'camera|cctv|surveillance', 'security camera'),
    (r'fingerprint', 'fingerprint'),
    (r'\bdna\b|genetic', 'dna laboratory'),
    (r'phone|call|contacts', 'mobile phone'),
    (r'passport|extradit|treaty|citizen', 'passport'),
    (r'tunnel|underground|dig|dug', 'underground tunnel'),
    (r'grille|window|concrete|vent', 'concrete wall'),
    (r'jewel|diamond|gem', 'jewelry'),
    (r'\b(?:cash|money|banknotes?|dollars?|pounds?)\b', 'banknotes'),
    (r'cargo', 'airport cargo'),
    (r'airport|flight|plane', 'airport'),
    (r'power|street light|electric', 'street lights'),
    (r'convict|court|trial|prosecut|treaties', 'courthouse'),
    (r'bed|inmate|cell|prisoner', 'prison cell'),
    (r'guard|prison|escape', 'prison'),
    (r'police|arrest|patrol', 'police'),
    (r'newspaper|reported|news', 'newspaper'),
    (r'painting|artwork|museum|gallery', 'art museum'),
    (r'boat|ship|sail', 'ship'),
    (r'border|country|countries|travel', 'border'),
    (r'film|movie|goodfellas', 'cinema'),
    (r'investigat|suspect|witness|insider|organised crime|killed|died', 'police'),
)


def _context_query(script, sentence):
    """Resolve ambiguous evidence words within a known fingerprint story.

    Ridges, records and millions describe fingerprints/database scale here,
    not court documents or money. Never relax the provider subject filter.
    """
    if re.search(r'\bfingerprints?\b', script.get('title', ''), re.I):
        if re.search(r'\b(?:computer|databases?)\b', sentence, re.I):
            return 'computer'
        return 'fingerprint'
    return None


def resolve(script, plan):
    """Replace only repetitive legacy plans, never change narration or story IDs."""
    queries = [p.get('query', '') if p else '' for _, p in plan]
    if len(plan) < 6 or len(set(queries)) > 3:
        return plan
    resolved = []
    for sentence, (visual, photo) in zip(script['sentences'], plan):
        query = _context_query(script, sentence) or next(
            (q for pattern, q in SUBJECTS if re.search(pattern, sentence, re.I)), None)
        # No guess when a concrete subject cannot be resolved: retain the explicit plan.
        if query:
            resolved.append((f'Illustrative real photo: {query}', {'source': 'stock', 'query': query}))
        else:
            resolved.append((visual, photo))
    return resolved