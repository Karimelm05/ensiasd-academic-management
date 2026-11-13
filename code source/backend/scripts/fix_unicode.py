"""Remove all non-ASCII characters from Python files"""
import re

files_to_fix = [
    'app/services/advanced_timetable_generator.py',
    'scripts/test_advanced_generation.py'
]

replacements = {
    '🎓': '[ACADEMIC]',
    '📚': '[BOOKS]',
    '📅': '[CALENDAR]',
    '📆': '[DATE]',
    '📖': '[BOOK]',
    '🏫': '[SCHOOL]',
    '👥': '[GROUPS]',
    '⚠️': '[WARN]',
    '⚠': '[WARN]',
    '📝': '[NOTE]',
    '🔗': '[LINK]',
    '📊': '[CHART]',
    '✅': '[OK]',
    '✓': '[OK]',
    '🔒': '[LOCK]',
    '🔧': '[TOOL]',
    '🚀': '[ROCKET]',
    '🔍': '[SEARCH]',
    '❌': '[ERROR]',
    '✗': '[X]',
    '⏱️': '[TIMER]',
    '🔄': '[REFRESH]',
    '1️⃣': '1.',
    '2️⃣': '2.',
    '3️⃣': '3.',
    '4️⃣': '4.',
    '5️⃣': '5.',
    '6️⃣': '6.',
}

for file_path in files_to_fix:
    try:
        with open(file_path, 'r', encoding='utf-8') as f:
            content = f.read()
        
        for old, new in replacements.items():
            content = content.replace(old, new)
        
        # Remove any remaining emoji/special characters
        # Replace with [EMOJI]
        content = re.sub(r'[^\x00-\x7F]+', '[EMOJI]', content)
        
        with open(file_path, 'w', encoding='utf-8') as f:
            f.write(content)
        
        print(f"Fixed: {file_path}")
    except Exception as e:
        print(f"Error fixing {file_path}: {e}")

print("\nAll files fixed!")
