
from pypdf import PdfReader
import os
import json

PDF_FOLDER = "documents"

all_chunks = []

# Check whether documents folder exists
if not os.path.exists(PDF_FOLDER):
    print("Error: documents folder not found!")
    exit()

# Read all PDF files
for filename in os.listdir(PDF_FOLDER):

    if filename.lower().endswith(".pdf"):

        pdf_path = os.path.join(PDF_FOLDER, filename)

        print("Reading PDF:", filename)

        try:
            reader = PdfReader(pdf_path)

            for page_number, page in enumerate(reader.pages, start=1):

                text = (page.extract_text() or "").strip()

                if text:
                    all_chunks.append({
                        "filename": filename,
                        "page": page_number,
                        "text": text
                    })

        except Exception as error:
            print("Could not read", filename, ":", error)

# Save extracted information
with open("pdf_chunks.json", "w", encoding="utf-8") as file:
    json.dump(all_chunks, file, ensure_ascii=False, indent=4)

print("\nPDF extraction completed!")
print("Total pages extracted:", len(all_chunks))
print("Total sections:", len(all_chunks))
print("Saved in pdf_chunks.json")
