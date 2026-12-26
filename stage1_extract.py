from pathlib import Path
from zipfile import ZipFile
from pypdf import PdfReader

base = Path(__file__).resolve().parent / 'stage1'
raw = base / 'original'
raw.mkdir(parents=True, exist_ok=True)
with ZipFile(r'E:\AccioJob Hackathon.zip') as archive:
    for member in archive.infolist():
        target = (raw / member.filename).resolve()
        if not target.is_relative_to(raw.resolve()):
            raise ValueError(f'Unsafe archive path: {member.filename}')
    archive.extractall(raw)
    for member in archive.infolist():
        print(member.filename, member.file_size)
for name in ['README.md', 'questions.md', 'cost_sheet.json', 'cost_rider_by_hour.csv', 'stores.csv']:
    print('\n---', name, '---\n', (raw / name).read_text(encoding='utf-8-sig'))
reader = PdfReader(r'E:\Problem Overview.pdf')
base.joinpath('problem_overview_text.txt').write_text('\n\n'.join(f'Page {i+1}\n{p.extract_text()}' for i,p in enumerate(reader.pages)), encoding='utf-8')
