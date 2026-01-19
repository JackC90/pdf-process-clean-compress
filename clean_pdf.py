import fitz  # PyMuPDF
import cv2
import numpy as np
import argparse
import sys
import os
from pathlib import Path
from tqdm import tqdm
from concurrent.futures import ProcessPoolExecutor

def process_page_data(page_bytes, dpi_scale):
    """
    Worker function: Processes a single page in a separate CPU process.
    """
    # Load from bytes (avoids passing complex objects between processes)
    nparr = np.frombuffer(page_bytes, np.uint8)
    img = cv2.imdecode(nparr, cv2.IMREAD_GRAYSCALE)

    # Adaptive Thresholding (The heavy computation)
    binary_img = cv2.adaptiveThreshold(
        img, 255, cv2.ADAPTIVE_THRESH_GAUSSIAN_C, 
        cv2.THRESH_BINARY, 21, 15
    )

    # Encode back to PNG bytes
    _, img_encoded = cv2.imencode(".png", binary_img, [cv2.IMWRITE_PNG_COMPRESSION, 9])
    return img_encoded.tobytes()

def process_pdf(input_path, output_path, dpi_scale, max_workers):
    try:
        doc = fitz.open(str(input_path))
        new_doc = fitz.open()
        
        # 1. Extract all page images into a list of tasks
        # Using a small zoom (dpi_scale) significantly impacts speed and memory
        page_tasks = []
        for page in doc:
            pix = page.get_pixmap(matrix=fitz.Matrix(dpi_scale, dpi_scale))
            page_tasks.append(pix.tobytes())

        # 2. Process pages in parallel
        # We limit max_workers to keep some CPU free if requested
        with ProcessPoolExecutor(max_workers=max_workers) as executor:
            results = list(tqdm(
                executor.map(process_page_data, page_tasks, [dpi_scale]*len(page_tasks)),
                total=len(page_tasks), 
                desc=f"  ⚡ {input_path.name[:20]}", 
                leave=False,
                unit="pg"
            ))

        # 3. Re-insert processed images into the new PDF
        for i, img_bytes in enumerate(results):
            orig_page = doc[i]
            new_page = new_doc.new_page(width=orig_page.rect.width, height=orig_page.rect.height)
            new_page.insert_image(orig_page.rect, stream=img_bytes)

        # 4. Save with high compression
        new_doc.save(str(output_path), garbage=4, deflate=True)
        new_doc.close()
        doc.close()
        return True
    except Exception as e:
        print(f"\n❌ Failed to process {input_path.name}: {e}")
        return False

def main():
    # Detect CPU count for the help message
    cpu_count = os.cpu_count() or 1

    parser = argparse.ArgumentParser(
        description="Parallel PDF Optimizer: Sharpen and shrink PDFs using multiple CPU cores.",
        formatter_class=argparse.ArgumentDefaultsHelpFormatter
    )
    parser.add_argument("-i", "--input", default="input", help="Source folder.")
    parser.add_argument("-o", "--output", default="output", help="Output folder.")
    parser.add_argument("-q", "--quality", type=float, default=1.5, help="DPI scale.")
    parser.add_argument("-w", "--workers", type=int, default=None, 
                        help=f"Number of CPU cores to use. (System has {cpu_count})")
    
    args = parser.parse_args()
    input_dir, output_dir = Path(args.input), Path(args.output)
    
    if not input_dir.exists():
        print(f"Error: {args.input} not found.")
        return

    output_dir.mkdir(parents=True, exist_ok=True)
    pdf_files = list(input_dir.glob("*.pdf"))
    
    print(f"🚀 Processing {len(pdf_files)} files using {args.workers or 'all'} cores.\n")

    for pdf_file in tqdm(pdf_files, desc="Overall Progress", unit="file"):
        process_pdf(pdf_file, output_dir / pdf_file.name, args.quality, args.workers)

    print("\n✅ All tasks finished.")

if __name__ == "__main__":
    main()