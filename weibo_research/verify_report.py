import sys
sys.stdout = open('report_text.txt', 'w', encoding='utf-8')
from docx import Document
doc = Document('/d/pycharm/cc/weibo_research/output/数字声援信息扩散机制研究报告.docx')
for i, para in enumerate(doc.paragraphs):
    if para.text.strip():
        print(f'[{i}] {para.style.name}: {para.text[:150]}')
print(f'\n\nTotal paragraphs: {len(doc.paragraphs)}')
print(f'Tables: {len(doc.tables)}')
print(f'Images: {len(doc.inline_shapes)}')
