#!/usr/bin/env python3
"""Generate the public Grav page from the «Ссылки» worksheet."""

import argparse
from pathlib import Path
from urllib.parse import urlsplit

from openpyxl import load_workbook

SOURCE = Path.home() / 'Documents/disks/nextcloud/kik-misis/общая/Учебная работа/Курсовые работы/2026-2027/Курсовые_26-27.xlsx'
PAGE = Path('pages/01.basics/01.титульные-листы-курсовых/docs.md')


def generate(source):
    workbook = load_workbook(source, data_only=True, read_only=False)
    try:
        sheet = workbook['Ссылки']
        expected = ['Дисциплина', 'Преподаватель', 'Направление', 'Семестр', 'Количество - Группа', 'Ссылка']
        headers = [str(sheet.cell(1, col).value or '').strip() for col in range(1, 7)]
        if headers != expected:
            raise ValueError(f'Unexpected columns: {headers}')
        rows = []
        missing = 0
        seen = set()
        for cells in sheet.iter_rows(min_row=2, max_col=6):
            values = [cell.value for cell in cells]
            if not any(value is not None for value in values):
                continue
            name, teacher, direction, semester, groups, link = values
            link = cells[5].hyperlink.target if cells[5].hyperlink and cells[5].hyperlink.target else link
            if not link:
                missing += 1
                continue
            url = urlsplit(str(link).strip())
            if url.scheme != 'https' or url.hostname != 'zt2.titul24.ru' or not url.path.startswith('/form/') or url.username or url.password or url.query or url.fragment:
                raise ValueError(f'Invalid form URL in row {cells[0].row}')
            if not all((name, teacher, direction, semester)) or not isinstance(groups, int) or groups < 1:
                raise ValueError(f'Incomplete data in row {cells[0].row}')
            key = (str(name).strip(), str(direction).strip(), str(semester).strip())
            if key in seen:
                raise ValueError(f'Duplicate discipline in row {cells[0].row}')
            seen.add(key)
            fields = [' '.join(str(value).split()).replace('|', '\\|') for value in (name, teacher, direction, semester)]
            if not fields[3].lower().endswith('семестр'):
                fields[3] += ' семестр'
            rows.append('| ' + ' | '.join([*fields, str(groups), f'[Открыть форму]({link.strip()})']) + ' |')
        if not rows:
            raise ValueError('No valid form links; existing page preserved')
        intro = '''---
title: Титульные листы курсовых работ 2026–2027
taxonomy:
    category: основные сведения
---

Выберите дисциплину, направление и семестр. Откройте форму для генерации титульного листа.

| Дисциплина | Преподаватель | Направление | Семестр | Количество групп | Форма |
| --- | --- | --- | --- | ---: | --- |
'''
        return intro + '\n'.join(rows) + '\n', len(rows), missing
    finally:
        workbook.close()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--source', type=Path, default=SOURCE)
    parser.add_argument('--page', type=Path, default=PAGE)
    parser.add_argument('--write', action='store_true')
    args = parser.parse_args()
    content, count, missing = generate(args.source)
    print(f'Forms: {count}; rows without links: {missing}')
    if args.write:
        args.page.parent.mkdir(parents=True, exist_ok=True)
        args.page.write_text(content, encoding='utf-8')
    else:
        print(content, end='')


if __name__ == '__main__':
    main()
