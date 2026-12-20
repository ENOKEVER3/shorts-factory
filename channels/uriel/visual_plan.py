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


# Broader, well-indexed wording for the same subject, tried only after the precise
# query finds nothing. Each alternate still passes the strict provider subject check.
ALTERNATES = {
    'portrait': ['face', 'person'],
    'computer': ['laptop', 'technology'],
    'crowd': ['people'],
    'security camera': ['surveillance', 'camera'],
    'dna laboratory': ['dna', 'laboratory'],
    'airport cargo': ['cargo'],
    'underground tunnel': ['tunnel'],
    'concrete wall': ['wall'],
    'street lights': ['street'],
    'prison cell': ['prison', 'jail'],
    'prison': ['jail'],
    'art museum': ['museum', 'painting'],
    'mobile phone': ['smartphone', 'phone'],
    'banknotes': ['money', 'cash'],
    'jewelry': ['jewellery', 'diamond'],
    'courthouse': ['court', 'justice'],
    'airport': ['airplane'],
    'ship': ['boat'],
    'cinema': ['film'],
    'police': ['police officer', 'police car'],
}

# Multi-word legacy queries rarely appear whole in free photo labels.
LEGACY_ALTERNATES = (
    (r'facial recognition|face', ['face', 'portrait']),
    (r'screen|code|blockchain|email|server|floppy|computer|laptop', ['computer', 'laptop']),
    (r'microscope', ['microscope', 'laboratory']),
    (r'x-ray', ['x-ray']),
    (r'skeleton', ['skeleton']),
    (r'\blab\b|laboratory|forensic', ['laboratory']),
    (r'safe deposit|vault', ['vault', 'safe']),
    (r'courtroom|courthouse', ['courthouse', 'court']),
    (r'police', ['police']),
    (r'bank', ['bank']),
    (r'handwriting|signature', ['handwriting', 'signature']),
    (r'hotel', ['hotel']),
    (r'forest|cabin', ['forest']),
    (r'apartment', ['apartment', 'building']),
    (r'paris|eiffel', ['paris']),
    (r'\bmap\b|gps', ['map']),
    (r'airport', ['airport']),
    (r'museum', ['museum']),
    (r'prison', ['prison']),
    (r'financial|finance', ['finance', 'bank']),
    (r'skyline|city', ['skyline', 'city']),
    (r'wanted', ['police']),
    (r'ankle monitor', ['handcuffs']),
    # Evidence and investigation wording that free photo labels rarely carry whole.
    (r'tweezers', ['tweezers', 'forensic']),
    (r'fibers?|carpet', ['carpet', 'fabric']),
    (r'bullet|casing', ['bullet', 'ammunition']),
    (r'glove', ['gloves', 'forensic']),
    (r'evidence', ['evidence', 'forensic', 'laboratory']),
    (r'crime scene tape', ['crime scene', 'police tape', 'police']),
    (r'crime scene', ['crime scene', 'forensic', 'police']),
    (r'fingerprint', ['fingerprint']),
    (r'magnifying', ['magnifying glass', 'magnifier']),
    (r'\bdna\b', ['dna', 'laboratory']),
    (r'polygraph', ['polygraph', 'lie detector', 'interrogation']),
    (r'interrogation|interview room', ['interrogation', 'police']),
    (r'heart rate', ['heart monitor', 'heartbeat']),
    (r'fire dog|k9', ['police dog', 'dog']),
    (r'fire investigator', ['firefighter', 'fire']),
    (r'fire|burned', ['fire', 'firefighter']),
    (r'investigator headphones|headphones', ['headphones']),
    (r'waveform|audio', ['waveform', 'audio']),
    (r'recording studio|microphone', ['microphone', 'studio']),
    (r'investigator|detective|fbi|marshals?|agents?|officer', ['detective', 'police']),
    (r'security guard|guard|bouncer', ['security guard', 'guard']),
    (r'cctv|camera|footage|surveillance', ['security camera', 'surveillance', 'camera']),
    (r'security', ['security']),
    (r'hard drive', ['hard drive', 'computer']),
    (r'smartphone|phone', ['smartphone', 'phone']),
    (r'cell tower|antenna', ['cell tower', 'antenna']),
    (r'drone', ['drone']),
    (r'jet|airplane', ['airplane', 'jet']),
    # Money and valuables.
    (r'bitcoin|crypto', ['bitcoin', 'cryptocurrency']),
    (r'stock market|wall street', ['stock market', 'finance']),
    (r'gold', ['gold']),
    (r'diamond|jewel', ['diamond', 'jewelry']),
    (r'watch', ['wristwatch', 'watch']),
    (r'luxury car', ['luxury car', 'car']),
    (r'luxury', ['luxury']),
    (r'\batm\b', ['atm']),
    (r'payment card|gift card', ['credit card', 'gift card']),
    (r'cash register', ['store', 'shop']),
    (r'cash|money', ['money', 'cash']),
    (r'store|checkout', ['store', 'shop']),
    (r'calculator', ['calculator']),
    (r'handshake', ['handshake']),
    # Papers, identity and art.
    (r'passport|identity|\bid\b', ['passport', 'id card']),
    (r'newspaper', ['newspaper']),
    (r'cipher|letter', ['letter', 'handwriting']),
    (r'book|manuscript', ['book', 'manuscript']),
    (r'documents?|records|papers|archive|court', ['documents', 'paperwork']),
    (r'frame', ['picture frame', 'frame']),
    (r'painting|painter|\bart\b|gallery', ['painting', 'art']),
    (r'statue|sculpture|carving|memorial', ['statue', 'sculpture']),
    # Vehicles and roads.
    (r'tire|tyre', ['tire', 'tyre']),
    (r'truck', ['truck']),
    (r'car keys', ['car keys', 'keys']),
    (r'\bcar\b|license plate', ['car']),
    (r'highway|road', ['highway', 'road']),
    (r'train|railway', ['railway', 'train']),
    (r'\bbus\b', ['bus']),
    (r'ship|naval|steamer', ['ship']),
    (r'canoe', ['canoe', 'boat']),
    (r'harbor|waterfront|lighthouse', ['harbor', 'harbour']),
    (r'coast|beach|\bsea\b', ['coast', 'beach']),
    # Places and buildings.
    (r'london|thames|surrey', ['london', 'england']),
    (r'norway|oslo', ['norway']),
    (r'florence|italy|sicily', ['italy']),
    (r'spanish', ['spain']),
    (r'brazil', ['brazil']),
    (r'stockholm', ['stockholm', 'sweden']),
    (r'antwerp', ['antwerp', 'belgium']),
    (r'charleston', ['charleston']),
    (r'chicago', ['chicago']),
    (r'boston', ['boston']),
    (r'san francisco', ['san francisco']),
    (r'los angeles', ['los angeles']),
    (r'colombia', ['colombia']),
    (r'army|military|uniform|wartime', ['military', 'army']),
    (r'castle', ['castle']),
    (r'jail|exercise yard', ['jail', 'prison']),
    (r'federal building|office|corporate|business', ['office', 'office building']),
    (r'theater|theatre', ['theater', 'theatre']),
    (r'stadium', ['stadium']),
    (r'conference', ['conference', 'crowd']),
    (r'farmhouse', ['farmhouse', 'farm']),
    (r'village', ['village']),
    (r'street|neighborhood', ['street']),
    (r'tunnel', ['tunnel']),
    (r'corridor', ['corridor', 'hallway']),
    (r'landscape|mountains', ['landscape', 'mountains']),
    (r'gas lamp', ['street lamp', 'lamp']),
    (r'safe|lock', ['safe', 'padlock', 'lock']),
    (r'door', ['door']),
    (r'radio', ['radio']),
    (r'equipment case', ['suitcase', 'briefcase']),
    # Remaining specific subjects.
    (r'dentist', ['dentist', 'dental']),
    (r'doctor|medical', ['doctor', 'medical']),
    (r'blowfly|insect|larvae', ['fly', 'insect']),
    (r'boots', ['boots', 'mud']),
    (r'family tree', ['genealogy', 'family']),
    (r'family table', ['dining table', 'table']),
    (r'gymnastics', ['gymnastics']),
    (r'dark room', ['darkness', 'dark']),
)


def _context_query(script, sentence):
    """Resolve ambiguous words using the story's known subject.

    Ridges, records and millions describe fingerprints/database scale in a
    fingerprint story, not court documents or money. Faces, patterns and data
    in a facial-recognition story are faces, not screens. Never relax the
    provider subject filter.
    """
    title = script.get('title', '')
    if re.search(r'\bfingerprints?\b', title, re.I):
        if re.search(r'\b(?:computer|databases?)\b', sentence, re.I):
            return 'computer'
        return 'fingerprint'
    if re.search(r'\bfacial recognition\b', title, re.I):
        if re.search(r'\bcrowds?\b', sentence, re.I):
            return 'crowd'
        if re.search(r'\bpolice\b', sentence, re.I):
            return 'police'
        if re.search(r'\b(?:software|databases?|algorithms?|computers?)\b', sentence, re.I):
            return 'computer'
        return 'portrait'
    return None


def _with_alternates(photo):
    """Attach same-subject fallbacks; unknown single-word queries stay untouched."""
    query = photo.get('query', '')
    extra = list(ALTERNATES.get(query, []))
    if not extra and ' ' in query:
        extra = next((list(a) for pattern, a in LEGACY_ALTERNATES if re.search(pattern, query, re.I)), [])
    extra = [q for q in dict.fromkeys(extra) if q != query]
    return {**photo, 'alternates': extra} if extra else photo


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
            resolved.append((f'Illustrative real photo: {query}', _with_alternates({'source': 'stock', 'query': query})))
        else:
            resolved.append((visual, _with_alternates(photo) if photo and photo.get('source') != 'nasa' else photo))
    return resolved