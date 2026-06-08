import sys, os, glob, json
sys.stdout = open('verify_enhanced.txt', 'w', encoding='utf-8')
from docx import Document

docx_files = glob.glob('output/*.docx')
print('Files:', docx_files)
doc = Document(docx_files[0])

para_count = len(doc.paragraphs)
table_count = len(doc.tables)
img_count = len(doc.inline_shapes)

print(f'Paragraphs: {para_count}')
print(f'Tables: {table_count}')
print(f'Images: {img_count}')

# Count non-empty paragraphs (actual content)
non_empty = sum(1 for p in doc.paragraphs if p.text.strip())
print(f'Non-empty paragraphs: {non_empty}')

# Show key data points
print('\n=== Key paragraphs ===')
for p in doc.paragraphs:
    t = p.text.strip()
    if '54' in t and '条' in t and '微博' in t:
        print(f'  Posts data: {t[:120]}')
    if '208' in t and '节点' in t:
        print(f'  Nodes: {t[:120]}')
    if '地球镜头A' in t:
        print(f'  Broker: {t[:120]}')
    if '0.032855' in t:
        print(f'  Betweenness: {t[:120]}')
    if '14' in t and '社区' in t:
        print(f'  Communities: {t[:120]}')
    if '鸽' in t or '结' in t:
        print(f'  Content: {t[:120]}')

# Show table captions
print('\n=== Tables ===')
for i, table in enumerate(doc.tables):
    # First cell of first row is usually caption
    first_cell = table.rows[0].cells[0].text.strip()
    print(f'  Table {i+1}: {first_cell[:60]}... rows={len(table.rows)}, cols={len(table.columns)}')

# Show image captions (paragraphs containing '图')
print('\n=== Image captions ===')
for p in doc.paragraphs:
    t = p.text.strip()
    if t.startswith('图') and len(t) < 60:
        print(f'  {t}')

# Count total characters
total_chars = sum(len(p.text) for p in doc.paragraphs)
print(f'\nTotal characters: {total_chars}')
print(f'Estimated pages (chars/1500): {total_chars/1500:.1f}')
