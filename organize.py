# organize.py
import shutil
from pathlib import Path
from pypdf import PdfReader
import ollama
from config import DOWNLOADS_PATH, MASTER_PATH, OLLAMA_MODEL

# ------------------------
# 1. Folder functions
# ------------------------
def ensure_master_folder():
    MASTER_PATH.mkdir(parents=True, exist_ok=True)

def get_existing_categories():
    if not MASTER_PATH.exists():
        return []
    return [f.name for f in MASTER_PATH.iterdir() if f.is_dir()]

def get_files_in_downloads():
    return [f for f in DOWNLOADS_PATH.iterdir() if f.is_file()]

# ------------------------
# 2. PDF extraction
# ------------------------
def extract_pdf_text(file_path, max_chars=500):
    try:
        reader = PdfReader(str(file_path))
        first_page = reader.pages[0]
        text = first_page.extract_text()
        return text[:max_chars] if text else ""
    except Exception as e:
        print(f"Failed to read {file_path.name}: {e}")
        return ""

# ------------------------
# 3. Smart classifier
# ------------------------
def smart_classify(file_path, existing_categories):
    """
    Decide category for a file:
    - For PDFs: try filename first, then read text if needed
    - For others: use filename only
    """
    filename = file_path.name

    # Check if filename already matches existing category
    for cat in existing_categories:
        if cat.lower() in filename.lower():
            return cat  # Already matches existing category

    # For PDFs: read text only if filename didn't match
    content_snippet = ""
    if file_path.suffix.lower() == ".pdf":
        content_snippet = extract_pdf_text(file_path)

    # Build prompt for Ollama
    prompt = f"""
You are a file classification assistant.

Existing categories:
{existing_categories}

RULES:
- If possible, choose one of the existing categories.
- If none fit, create a short new category name (1-2 words).
- Be mindful of synonyms or closely related words. For example, "Horoscope" and "Astrology" are the same category.
- Try to minimize the number of folders by reusing existing categories whenever possible.
- If a new category would be too similar to an existing one, merge it under the existing folder.
- If the filename contains CV, CVA, Resume, or similar, categorize it as "Resume". 
- If the filename contains "arbeit" or the file contains words like "arbeit", "agentur", categorize as "Arbeitsagentur".

File name:
{filename}

File content snippet:
{content_snippet}

Return ONLY the category name.
"""
    response = ollama.chat(
        model=OLLAMA_MODEL,
        messages=[{"role": "user", "content": prompt}]
    )
    return response["message"]["content"].strip()

def move_file_to_category(file_path, category_name):
    """
    Move file to Organized/<category_name> folder in Documents
    """
    category_path = MASTER_PATH / category_name
    category_path.mkdir(parents=True, exist_ok=True)  # create folder if needed

    destination = category_path / file_path.name
    shutil.move(str(file_path), str(destination))
    print(f"Moved {file_path.name} → {category_path}")

def batch(iterable, n=10):
    """Yield successive n-sized batches from iterable"""
    for i in range(0, len(iterable), n):
        yield iterable[i:i + n]



# ------------------------
# 4. Main block
# ------------------------
if __name__ == "__main__":
    ensure_master_folder()
    categories = get_existing_categories()
    files = get_files_in_downloads()

    file_moves = []  # to store (file, category) tuples

    for file_batch in batch(files, n=10):
        print(f"\nProcessing batch of {len(file_batch)} files...\n")

        for file in file_batch:
            category = smart_classify(file, categories)
            file_moves.append((file, category))
            print(f"{file.name} → {category}")

        # Ask for confirmation before moving this batch
        #confirm = input("\nMove these files? (y/n): ")
        #if confirm.lower() == "y":
            for file, category in file_moves[-len(file_batch):]:  # only move this batch
                move_file_to_category(file, category)
            print("Batch moved.\n")
        #else:
        #    print("Stopping processing. No more batches will be processed.\n")
        #    break  # stop the outer loop immediately

