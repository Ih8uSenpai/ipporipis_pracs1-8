# Практическая работа 3

Массовая отправка email по CSV-файлу с индивидуальными вложениями и журналом `send.txt`.

## Формат CSV

```text
recipient@example.com;file1.docx;file2.pdf
another@example.com;file3.txt
```

Первое значение в строке - адресат, последующие значения - пути к файлам.

## Запуск

```powershell
pip install -r ..\requirements.txt
python main.py
```

Можно проверить работу на `sample_recipients.csv`. При включенном проверочном режиме письма не уходят наружу, но лог формируется.
