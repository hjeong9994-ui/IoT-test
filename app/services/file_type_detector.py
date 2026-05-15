from pathlib import Path
import mimetypes
import magic

SIGNATURES = {
    b"%PDF": "pdf",
    b"\xff\xd8\xff": "jpeg",
    b"\x89PNG\r\n\x1a\n": "png",
    b"II*\x00": "tiff",
    b"MM\x00*": "tiff",
}


class FileTypeDetector:
    @staticmethod
    def detect(path: Path, client_mime: str | None = None) -> dict:
        raw = path.read_bytes()[:32]
        ext = path.suffix.lower().replace(".", "")
        guessed_mime = mimetypes.guess_type(path.name)[0]
        libmagic_mime = magic.from_file(str(path), mime=True)

        signature_result = "unknown"
        detected_by_sig = None
        for sig, kind in SIGNATURES.items():
            if raw.startswith(sig):
                signature_result = "matched"
                detected_by_sig = kind
                break

        if b"ftypheic" in raw or b"ftypheif" in raw:
            signature_result = "matched"
            detected_by_sig = "heic"

        detected = detected_by_sig or ext or (libmagic_mime.split("/")[-1] if libmagic_mime else "unknown")

        return {
            "extension": ext,
            "mime_type": client_mime or libmagic_mime or guessed_mime or "application/octet-stream",
            "libmagic_mime": libmagic_mime,
            "detected_file_type": detected,
            "file_signature_result": signature_result,
        }
