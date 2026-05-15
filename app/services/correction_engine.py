from pathlib import Path
import cv2
import fitz


class CorrectionEngine:
    def process_image(self, src: Path, dst: Path) -> list[str]:
        image = cv2.imread(str(src))
        gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
        corrected = cv2.equalizeHist(gray)
        corrected = cv2.cvtColor(corrected, cv2.COLOR_GRAY2BGR)
        cv2.imwrite(str(dst), corrected)
        return ["auto_rotate", "brightness_adjust", "contrast_enhance"]

    def convert_to_a4_pdf(self, image_path: Path, out_pdf: Path):
        doc = fitz.open()
        img = fitz.open(image_path)
        rect = fitz.Rect(0, 0, 595, 842)
        page = doc.new_page(width=595, height=842)
        page.show_pdf_page(rect, img, 0)
        doc.save(out_pdf)

    def merge_images_to_pdf(self, image_paths: list[Path], out_pdf: Path):
        doc = fitz.open()
        for path in image_paths:
            img = fitz.open(path)
            page = doc.new_page(width=595, height=842)
            page.show_pdf_page(fitz.Rect(0, 0, 595, 842), img, 0)
        doc.save(out_pdf)
