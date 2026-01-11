from pypdf import PdfReader
import sys

def extract_text(pdf_path):
    try:
        reader = PdfReader(pdf_path)
        text = ""
        for page in reader.pages:
            text += page.extract_text() + "\n"
        return text
    except Exception as e:
        return str(e)

if __name__ == "__main__":
    text = extract_text("695bac0f217f3_Problem_Statement_-_Kharagpur_Data_Science_Hackathon_2026.pdf")
    # Print first 2000 and last 2000 chars to avoid overwhelming output, capturing key requirements
    print(text[:3000])
    print("\n...[truncated]...\n")
    print(text[-3000:])
