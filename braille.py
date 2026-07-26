import re

# English Grade 1 Braille Mapping
ENGLISH_LOWER = {
    'a': '⠁', 'b': '⠃', 'c': '⠉', 'd': '⠙', 'e': '⠑', 'f': '⠋', 'g': '⠛',
    'h': '⠓', 'i': '⠊', 'j': '⠚', 'k': '⠅', 'l': '⠇', 'm': '⠍', 'n': '⠝',
    'o': '⠕', 'p': '⠏', 'q': '⠟', 'r': '⠗', 's': '⠎', 't': '⠞', 'u': '⠥',
    'v': '⠧', 'w': '⠺', 'x': '⠭', 'y': '⠽', 'z': '⠵'
}

ENGLISH_DIGITS = {
    '1': '⠁', '2': '⠃', '3': '⠉', '4': '⠙', '5': '⠑',
    '6': '⠋', '7': '⠛', '8': '⠓', '9': '⠊', '0': '⠚'
}

ENGLISH_PUNCT = {
    '.': '⠲', ',': '⠂', '!': '⠔', '?': '⠢', ';': '⠆',
    ':': '⠒', '-': '⠤', "'": '⠄', '"': '⠐⠂', '(': '⠐⠣',
    ')': '⠐⠜', '/': '⠸⠌', '@': '⠈⠁', '#': '⠼', '$': '⠸⠎'
}

CAPITAL_PREFIX = '⠠'
NUMBER_PREFIX = '⠼'

# Hindi Bharati Braille Mapping (Devanagari)
HINDI_BRAILLE = {
    # Swar (Vowels)
    'अ': '⠁', 'आ': '⠌', 'इ': '⠊', 'ई': '⠔', 'उ': '⠥', 'ऊ': '⠍',
    'ऋ': '⠯', 'ए': '⠑', 'ऐ': '⠌', 'ओ': '⠕', 'औ': '⠪', 'ऑ': '⠪', 'ॲ': '⠁',
    
    # Matras
    'ा': '⠌', 'ि': '⠊', 'ी': '⠔', 'ु': '⠥', 'ू': '⠍',
    'ृ': '⠯', 'े': '⠑', 'ै': '⠌', 'ो': '⠕', 'ौ': '⠪', 'ॉ': '⠪', 'ॅ': '⠑',
    
    # Diacritics
    'ं': '⠰', 'ः': '⠠', 'ँ': '⠔', '्': '⠈', '़': '⠠',
    
    # Consonants (Vyanjan)
    'क': '⠅', 'ख': '⠨', 'ग': '⠛', 'घ': '⠣', 'ङ': '⠻',
    'च': '⠉', 'छ': '⠡', 'ज': '⠚', 'झ': '⠹', 'ञ': '⠒',
    'ट': '⠾', 'ठ': '⠿', 'ड': '⠫', 'ढ': '⠿', 'ण': '⠼',
    'त': '⠞', 'थ': '⠹', 'द': '⠙', 'ध': '⠮', 'न': '⠝',
    'प': '⠏', 'फ': '⠋', 'ब': '⠃', 'भ': '⠸', 'म': '⠍',
    'य': '⠽', 'र': '⠗', 'ल': '⠇', 'व': '⠺',
    'श': '⠯', 'ष': '⠯', 'स': '⠎', 'ह': '⠓', 'ळ': '⠷',
    
    # Multi-character Conjuncts & Nukta Letters
    'ड़': '⠫', 'ढ़': '⠿', 'क़': '⠅', 'ख़': '⠨', 'ग़': '⠛', 'ज़': '⠚', 'फ़': '⠋',
    'क्ष': '⠅⠯', 'त्र': '⠞⠗', 'ज्ञ': '⠚⠒', 'श्र': '⠯⠗',
    
    # Hindi & Common Punctuation
    '।': '⠲', '॥': '⠲⠲', '.': '⠲', ',': '⠂', '!': '⠔', '?': '⠢',
    ';': '⠆', ':': '⠒', '-': '⠤', "'": '⠄', '"': '⠐⠂', '(': '⠐⠣', ')': '⠐⠜'
}

# Hindi Devanagari & ASCII Digits map (without pre-baked NUMBER_PREFIX)
HINDI_DIGITS = {
    '०': '⠚', '१': '⠁', '२': '⠃', '३': '⠉', '४': '⠙',
    '५': '⠑', '६': '⠋', '७': '⠛', '८': '⠓', '९': '⠊',
    '0': '⠚', '1': '⠁', '2': '⠃', '3': '⠉', '4': '⠙',
    '5': '⠑', '6': '⠋', '7': '⠛', '8': '⠓', '9': '⠊'
}

def detect_language(text: str) -> str:
    """Detect if text contains Devanagari (Hindi) or English script."""
    hindi_chars = len(re.findall(r'[\u0900-\u097F]', text))
    english_chars = len(re.findall(r'[a-zA-Z]', text))
    if hindi_chars > english_chars:
        return 'hi'
    return 'en'

def text_to_braille_english(text: str) -> str:
    """Convert English text to Grade 1 Braille."""
    result = []
    in_number = False
    
    for char in text:
        if char.isupper():
            if in_number:
                in_number = False
            lower_char = char.lower()
            if lower_char in ENGLISH_LOWER:
                result.append(CAPITAL_PREFIX + ENGLISH_LOWER[lower_char])
            else:
                result.append(char)
        elif char.islower():
            if in_number:
                in_number = False
            if char in ENGLISH_LOWER:
                result.append(ENGLISH_LOWER[char])
            else:
                result.append(char)
        elif char.isdigit():
            if not in_number:
                result.append(NUMBER_PREFIX)
                in_number = True
            result.append(ENGLISH_DIGITS[char])
        elif char in ENGLISH_PUNCT:
            in_number = False
            result.append(ENGLISH_PUNCT[char])
        elif char == ' ':
            in_number = False
            result.append(' ')
        elif char == '\n':
            in_number = False
            result.append('\n')
        else:
            in_number = False
            result.append(char)
            
    return ''.join(result)

def text_to_braille_hindi(text: str) -> str:
    """Convert Hindi (Devanagari) text to Bharati Braille."""
    result = []
    in_number = False
    i = 0
    length = len(text)
    
    while i < length:
        # Check 2-character conjuncts & nukta letters first
        if i + 1 < length and text[i:i+2] in HINDI_BRAILLE:
            in_number = False
            result.append(HINDI_BRAILLE[text[i:i+2]])
            i += 2
            continue
            
        char = text[i]
        
        if char in HINDI_DIGITS:
            if not in_number:
                result.append(NUMBER_PREFIX)
                in_number = True
            result.append(HINDI_DIGITS[char])
        elif char in HINDI_BRAILLE:
            in_number = False
            result.append(HINDI_BRAILLE[char])
        elif char.isupper():
            in_number = False
            lower_char = char.lower()
            if lower_char in ENGLISH_LOWER:
                result.append(CAPITAL_PREFIX + ENGLISH_LOWER[lower_char])
            else:
                result.append(char)
        elif char in ENGLISH_LOWER:
            in_number = False
            result.append(ENGLISH_LOWER[char])
        else:
            in_number = False
            result.append(char)
            
        i += 1
        
    return ''.join(result)

def text_to_braille(text: str, lang: str = 'auto') -> dict:
    """
    Main conversion entry point.
    Returns dict with braille output, detected language, and text statistics.
    """
    if not text:
        return {
            'braille': '',
            'language': 'en',
            'stats': {'chars': 0, 'words': 0, 'lines': 0, 'reading_time_sec': 0}
        }
        
    detected_lang = detect_language(text) if lang == 'auto' else lang
    
    if detected_lang == 'hi':
        braille_out = text_to_braille_hindi(text)
    else:
        braille_out = text_to_braille_english(text)
        
    words = text.split()
    lines = text.splitlines()
    word_count = len(words)
    char_count = len(text)
    line_count = len(lines) if lines else 0
    reading_time_sec = round(word_count / 3.33) if word_count > 0 else 0
    
    return {
        'braille': braille_out,
        'language': detected_lang,
        'stats': {
            'chars': char_count,
            'words': word_count,
            'lines': line_count,
            'reading_time_sec': reading_time_sec
        }
    }

def get_braille_reference_chart() -> dict:
    """Return dictionary of Braille references for UI display."""
    english_chart = [
        {'char': 'A / a', 'braille': '⠁'}, {'char': 'B / b', 'braille': '⠃'},
        {'char': 'C / c', 'braille': '⠉'}, {'char': 'D / d', 'braille': '⠙'},
        {'char': 'E / e', 'braille': '⠑'}, {'char': 'F / f', 'braille': '⠋'},
        {'char': 'G / g', 'braille': '⠛'}, {'char': 'H / h', 'braille': '⠓'},
        {'char': 'I / i', 'braille': '⠊'}, {'char': 'J / j', 'braille': '⠚'},
        {'char': 'K / k', 'braille': '⠅'}, {'char': 'L / l', 'braille': '⠇'},
        {'char': 'M / m', 'braille': '⠍'}, {'char': 'N / n', 'braille': '⠝'},
        {'char': 'O / o', 'braille': '⠕'}, {'char': 'P / p', 'braille': '⠏'},
        {'char': 'Q / q', 'braille': '⠟'}, {'char': 'R / r', 'braille': '⠗'},
        {'char': 'S / s', 'braille': '⠎'}, {'char': 'T / t', 'braille': '⠞'},
        {'char': 'U / u', 'braille': '⠥'}, {'char': 'V / v', 'braille': '⠧'},
        {'char': 'W / w', 'braille': '⠺'}, {'char': 'X / x', 'braille': '⠭'},
        {'char': 'Y / y', 'braille': '⠽'}, {'char': 'Z / z', 'braille': '⠵'},
        {'char': '1', 'braille': '⠼⠁'}, {'char': '2', 'braille': '⠼⠃'},
        {'char': '3', 'braille': '⠼⠉'}, {'char': '4', 'braille': '⠼⠙'},
        {'char': '5', 'braille': '⠼⠑'}, {'char': '6', 'braille': '⠼⠋'},
        {'char': '7', 'braille': '⠼⠛'}, {'char': '8', 'braille': '⠼⠓'},
        {'char': '9', 'braille': '⠼⠊'}, {'char': '0', 'braille': '⠼⠚'}
    ]
    
    hindi_chart = [
        {'char': 'अ', 'braille': '⠁'}, {'char': 'आ / ा', 'braille': '⠌'},
        {'char': 'इ / ि', 'braille': '⠊'}, {'char': 'ई / ी', 'braille': '⠔'},
        {'char': 'उ / ु', 'braille': '⠥'}, {'char': 'ऊ / ू', 'braille': '⠍'},
        {'char': 'ए / े', 'braille': '⠑'}, {'char': 'ओ / ो', 'braille': '⠕'},
        {'char': 'क', 'braille': '⠅'}, {'char': 'ख', 'braille': '⠨'},
        {'char': 'ग', 'braille': '⠛'}, {'char': 'घ', 'braille': '⠣'},
        {'char': 'च', 'braille': '⠉'}, {'char': 'छ', 'braille': '⠡'},
        {'char': 'ज', 'braille': '⠚'}, {'char': 'झ', 'braille': '⠹'},
        {'char': 'ट', 'braille': '⠾'}, {'char': 'ठ', 'braille': '⠿'},
        {'char': 'ड', 'braille': '⠫'}, {'char': 'ढ', 'braille': '⠿'},
        {'char': 'त', 'braille': '⠞'}, {'char': 'थ', 'braille': '⠹'},
        {'char': 'द', 'braille': '⠙'}, {'char': 'ध', 'braille': '⠮'},
        {'char': 'न', 'braille': '⠝'}, {'char': 'प', 'braille': '⠏'},
        {'char': 'फ', 'braille': '⠋'}, {'char': 'ब', 'braille': '⠃'},
        {'char': 'भ', 'braille': '⠸'}, {'char': 'म', 'braille': '⠍'},
        {'char': 'य', 'braille': '⠽'}, {'char': 'र', 'braille': '⠗'},
        {'char': 'ल', 'braille': '⠇'}, {'char': 'व', 'braille': '⠺'},
        {'char': 'स', 'braille': '⠎'}, {'char': 'ह', 'braille': '⠓'},
        {'char': '। (पूर्ण विराम)', 'braille': '⠲'}, {'char': '१२३', 'braille': '⠼⠁⠃⠉'}
    ]
    
    return {'english': english_chart, 'hindi': hindi_chart}
