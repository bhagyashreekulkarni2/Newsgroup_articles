import os
import re

import pandas as pd

# for input and output
INPUT_DIR = os.path.join(os.path.dirname(__file__), "..", "data")
OUTPUT_DIR = os.path.join(os.path.dirname(__file__), "..", "output")
os.makedirs(OUTPUT_DIR, exist_ok=True)

# Function to clean illegal characters from strings
def clean_illegal_chars(value):
    if isinstance(value, str):
        # Remove control characters (ASCII codes 0–31 except \t, \n, \r)
        return re.sub(r'[\x00-\x08\x0b\x0c\x0e-\x1f\x7f]', '', value)
    elif isinstance(value, list):
        return [clean_illegal_chars(v) for v in value]
    return value

def extract_fields_and_body(block):
    newsgroup = None
    from_line = None
    subject = None
    name = "Not found"
    archive_name = None
    document_id = None
    last_modified = None
    address = None
    emails = []
    dates = []
    contact_numbers = []

    for line in block:
        l = line.lower()

        if not newsgroup and 'newsgroup:' in l:
            m = re.search(r'newsgroup:\s*(.+)', line, re.IGNORECASE)
            if m: newsgroup = m.group(1).strip()

        elif not from_line and 'from:' in l:
            m = re.search(r'^from:.*', line, re.IGNORECASE)
            if m:
                from_line = m.group(0).strip()
                name_match = re.search(r'\(([^)]+)\)', from_line)
                if name_match:
                    name = name_match.group(1).strip()

        elif not subject and 'subject:' in l:
            m = re.search(r'^subject:.*', line, re.IGNORECASE)
            if m: subject = m.group(0).strip()

        elif not archive_name and 'archive-name:' in l:
            m = re.search(r'archive-name:\s*(.+)', line, re.IGNORECASE)
            if m: archive_name = m.group(1).strip()

        elif not document_id and 'document_id:' in l:
            m = re.search(r'document_id:\s*(.+)', line, re.IGNORECASE)
            if m: document_id = m.group(1).strip()

        elif not last_modified and 'last-modified' in l:
            m = re.search(r'last-modified\s*(.+)', line, re.IGNORECASE)
            if m: last_modified = m.group(1).strip()

        elif not address and ('address:' in l or 'location:' in l):
            m = re.search(r'(address|location):\s*(.+)', line, re.IGNORECASE)
            if m: address = m.group(2).strip()

        emails += re.findall(r'[a-zA-Z0-9_.+-]+@[a-zA-Z0-9-]+\.[a-zA-Z0-9-.]+', line)
        dates += re.findall(r'\d{1,2}[-/\.]\d{1,2}[-/\.]\d{2,4}|\d{4}[-/\.]\d{1,2}[-/\.]\d{1,2}|\d{1,2}\s(?:Jan|Feb|Mar|Apr|May|Jun|Jul|Aug|Sep|Oct|Nov|Dec)[a-z]*\s\d{4}', line)
        contact_numbers += re.findall(r'\b\d{10}\b', line)

    # Improved body extraction
    body_lines = []
    for line in block:
        line_lower = line.lower().strip()
        if line_lower.startswith(("newsgroup:", "from:", "subject:", "archive-name:", "document_id:", "last-modified", "address:", "location:")):
            continue
        body_lines.append(line.strip())

    return {
        "newsgroup": newsgroup or "Not Defined",
        "from": from_line,
        "name": name,
        "subject": subject,
        "emails": list(set(emails)),
        "dates": list(set(dates)),
        "contact_numbers": list(set(contact_numbers)),
        "archive_name": archive_name,
        "document_id": document_id,
        "last_modified": last_modified,
        "address": address,
        "body": "\n".join([l for l in body_lines if l])
    }



for filename in os.listdir(INPUT_DIR):
    if filename.endswith(".txt"):
        filepath = os.path.join(INPUT_DIR, filename)
        print(f"Processing: {filename}")

        with open(filepath, 'r', encoding='ISO-8859-1') as file:

#with open(r'C:\data1\news dataset\comp.graphics.txt', 'r', encoding='ISO-8859-1') as file:
            arr = []
            data = []

            for line in file:
                line = line.strip()
                arr.append(line)

            for i in range(len(arr)):
                line = arr[i]
                newsgroup_match = re.match(r'Newsgroup:\s*(.+)', line, re.IGNORECASE)
                if newsgroup_match:
                    data.append("$"*50)
                    data.append(line)
                    #arr.remove(i)

                else:
                    #data.append("$"*50)
                    data.append(line)
                    #arr.remove(i)

        dict1 ={}
        block = []
        countn = 0
        for lines in data:
            if lines == '$$$$$$$$$$$$$$$$$$$$$$$$$$$$$$$$$$$$$$$$$$$$$$$$$$':
                countn +=1
                dict1[countn] = block
                block = []
            else:
                block.append(lines)

        parsed_articles = {}
        for key, block in dict1.items():
            parsed_articles[key] = extract_fields_and_body(block)

        # Optional: print a few parsed entries to verify
        for k, v in list(parsed_articles.items())[:5]:
            # print(f"\nArticle {k}:")
            for field, value in v.items():
                # print(f"{field}: {value}")
                pass
            #print("---------", key)
            #print(v)
            #print("-----------------")

        # Convert to DataFrame
        news_group_df = pd.DataFrame.from_dict(parsed_articles, orient='index')

        # Save to CSV
        #news_group_df.to_csv('News_group_identified.csv', index=False)


        # Example list of dictionaries
        data = list(parsed_articles.values())

        # Specify the column order
        columns = ["newsgroup", "from", "name", "subject", "emails", "dates", "contact_numbers", "archive_name", "document_id", "last_modified", "address", "body"]

        # Create DataFrame
        df = pd.DataFrame(data, columns=columns)
        #print(df)

        # Apply cleaning to the entire DataFrame
        df_cleaned = df.map(clean_illegal_chars)

        # Save to Excel

        base_name = os.path.splitext(filename)[0]
        df_cleaned.to_excel(os.path.join(OUTPUT_DIR, f"{base_name}_cleaned.xlsx"), index=False)
        df_cleaned.to_csv(os.path.join(OUTPUT_DIR, f"{base_name}.csv"), index=False)
        print(f"Saved: {base_name}_cleaned.xlsx and {base_name}.csv")

        print("✅ All files processed.")

        emptc = 0
        empty_body_articles = {k: v for k, v in parsed_articles.items() if not v["body"].strip()}

        # print(f"\nTotal articles with empty body: {len(empty_body_articles)}")

        for k, v in empty_body_articles.items():
            # print(f"\nArticle {k} has an empty body.")
            emptc += 1
            for field, value in v.items():
                # print(f"{field}: {value}")
                pass

        # print(f"\nTotal empty body count: {emptc}")

        print(countn)
        # Extract all document_id values into a list

        document_ids = [article["document_id"] for article in parsed_articles.values() if article["document_id"]]

        # Optional: print or inspect the list
        #print(document_ids)
        print(len(document_ids))



##########################################################################################


