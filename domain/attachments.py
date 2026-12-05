import base64
import binascii
import io
import re
import zipfile
from pathlib import PurePath

from domain.model import https_url, require, string, uid

MAX_FILE = 20 * 1024 * 1024
EXTENSIONS = {".pdf", ".docx", ".txt", ".png", ".jpg", ".jpeg", ".zip"}

def valid_content(extension, content):
    if extension == ".pdf":
        return content.startswith(b"%PDF-") and b"%%EOF" in content[-2048:]
    if extension == ".png":
        return content.startswith(b"\x89PNG\r\n\x1a\n") and content[12:16] == b"IHDR" and content[-8:-4] == b"IEND"
    if extension in (".jpg", ".jpeg"):
        return content.startswith(b"\xff\xd8\xff") and content.endswith(b"\xff\xd9")
    if extension == ".txt":
        try:
            value = content.decode("utf-8-sig")
            return all(ord(c) >= 32 or c in "\t\n\r" for c in value)
        except UnicodeError:
            return False
    if not content.startswith((b"PK\x03\x04", b"PK\x05\x06")):
        return False
    try:
        with zipfile.ZipFile(io.BytesIO(content)) as archive:
            entries = archive.namelist()
            executable = (".exe", ".dll", ".msi", ".com", ".bat", ".cmd", ".ps1", ".sh", ".scr", ".app", ".jar")
            if any(name.lower().endswith(executable) for name in entries):
                return False
            if extension == ".docx":
                return {"[Content_Types].xml", "word/document.xml"}.issubset(entries) and not any(
                    name.lower().endswith("vbaproject.bin") for name in entries)
            return True
    except (ValueError, zipfile.BadZipFile):
        return False

def attachments(db, data, retained=()):
    link = https_url(data)
    raw = data.get("files", [])
    require(isinstance(raw, list) and len(raw)+len(retained) <= 5, "파일은 최대 5개까지 첨부할 수 있습니다.")
    files = list(retained)
    for item in raw:
        require(isinstance(item, dict), "첨부 파일 형식을 확인해 주세요.")
        name = string(item, "name", "파일 이름", 180)
        require(not re.search(r'[/\\:*?"<>|\x00-\x1f]', name), "첨부 파일 이름을 확인해 주세요.")
        extension = PurePath(name).suffix.lower()
        require(extension in EXTENSIONS, "PDF, DOCX, TXT, PNG, JPG, JPEG, ZIP 파일을 첨부해 주세요.")
        raw_content = item.get("content")
        require(isinstance(raw_content, str) and len(raw_content) <= ((MAX_FILE+2)//3)*4, "파일당 최대 용량은 20 MiB입니다.")
        try:
            content = base64.b64decode(raw_content, validate=True)
        except (ValueError, binascii.Error):
            require(False, "첨부 파일 인코딩을 확인해 주세요.")
        require(0 < len(content) <= MAX_FILE, "첨부는 비어 있지 않은 20 MiB 이하 파일이어야 합니다.")
        require(valid_content(extension, content), f"{name}의 내용이 확장자와 일치하지 않습니다.")
        ident = uid()
        db.save(ident, content)
        files.append(dict(id=ident, name=name, size=len(content)))
    require(link or files, "파일 또는 HTTPS 링크를 입력해 주세요.")
    return dict(url=link, files=files)
