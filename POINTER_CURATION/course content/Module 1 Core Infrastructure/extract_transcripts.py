import fitz  # PyMuPDF
import os
from pathlib import Path

def extract_transcripts_from_pdfs(source_dir):
    # Define the output transcript directory
    transcript_dir = Path(source_dir) / "transcript"
    transcript_dir.mkdir(exist_ok=True)

    # Get all PDF files in the source directory
    pdf_files = [f for f in os.listdir(source_dir) if f.lower().endswith('.pdf')]
    
    if not pdf_files:
        print(f"No PDF files found in {source_dir}")
        return

    print(f"Found {len(pdf_files)} PDF files. Starting extraction...")

    for pdf_file in pdf_files:
        pdf_path = Path(source_dir) / pdf_file
        txt_filename = pdf_path.stem + ".txt"
        txt_path = transcript_dir / txt_filename

        print(f"Processing: {pdf_file} -> {txt_filename}")

        try:
            # Open the PDF
            doc = fitz.open(pdf_path)
            full_text = []

            for page_num in range(len(doc)):
                page = doc.load_page(page_num)
                # Extract text from the page
                # Using "text" mode is usually best for transcripts
                text = page.get_text("text")
                
                # Optional: Filter out headers/footers if consistent
                # For Google Cloud slides, "Proprietary + Confidential" is common
                blocks = text.splitlines()
                filtered_blocks = [
                    line for line in blocks 
                    if "Proprietary + Confidential" not in line 
                    and "Google Cloud" not in line
                    and not line.strip().isdigit() # Often page numbers
                ]
                
                page_text = "\n".join(filtered_blocks).strip()
                if page_text:
                    full_text.append(f"--- Page {page_num + 1} ---\n{page_text}")

            # Combine and write to file
            content = "\n\n".join(full_text)
            with open(txt_path, "w", encoding="utf-8") as f:
                f.write(content)

            doc.close()
        except Exception as e:
            print(f"Error processing {pdf_file}: {e}")

if __name__ == "__main__":
    # Use the current directory
    current_dir = os.getcwd()
    extract_transcripts_from_pdfs(current_dir)
