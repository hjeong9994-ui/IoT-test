from pathlib import Path
import fitz


class PdfInspectionEngine:
    def inspect(self, pdf_path: Path) -> dict:
        doc = fitz.open(pdf_path)
        total_images = 0
        text_chars = 0
        low_res_pages = 0

        for page in doc:
            text_chars += len(page.get_text().strip())
            imgs = page.get_images(full=True)
            total_images += len(imgs)
            rect = page.rect
            if rect.width < 500 or rect.height < 700:
                low_res_pages += 1

        text_based = text_chars > 50
        image_based = total_images > 0 and text_chars < 20
        photo_pdf_suspected = image_based and total_images >= len(doc)
        print_unfit = low_res_pages > 0

        return {
            "text_based_pdf": text_based,
            "scanned_pdf": image_based and not photo_pdf_suspected,
            "image_based_pdf": image_based,
            "photo_pdf_suspected": photo_pdf_suspected,
            "print_unfit_pdf": print_unfit,
        }
