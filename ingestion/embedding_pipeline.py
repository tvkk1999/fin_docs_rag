from docling.datamodel.document import TextItem, TableItem, PictureItem
from PyPDF2 import PdfReader

from settings import settings
from ingestion.pdf_parser import parser
from ingestion.helpers import save_image, table_extractor, image_extractor

Paths = settings.config.paths
BATCH_SIZE = settings.config.parser.batch_size

def ep():
    for pdf_file in Paths.pdf_dir.glob("*.pdf"):
        print(f"Processing: {pdf_file.name}")
        
        company_name = pdf_file.name.split('_')[0]
        
        # Dynamically read the page numbers
        reader = PdfReader(pdf_file)
        # total_pages = len(reader.pages)
        total_pages = 20
        
        print(f"Total pages: {total_pages}")
        
        # Batching into 30 pages
        for start in range(1, total_pages, BATCH_SIZE):
            end = min(start + BATCH_SIZE, total_pages)

            print(f"Processing pages {start} to {end}")
            
            result = parser.convert(pdf_file, page_range=(start, end))
            
            doc = result.document

            chunks = []

            markdown_parts = []

            toc_data = None

            # Extract TOC
            for element, i in doc.iterate_items():
            # Searching first 5 pages for TOC
                is_toc = False
                page_no = element.prov[0].page_no if element.prov else None
                print(page_no)

                if not is_toc and page_no and page_no > 4:
                    break

                if isinstance(element, TableItem):
                    img = element.get_image(doc)
                    image_path = save_image(img, pdf_file.stem)

                    extracted_table = table_extractor(image_path)
                    # print(extracted_table.title)

                    if hasattr(extracted_table, 'toc') and extracted_table.toc is not None:
                        print(extracted_table.title)
                        print(extracted_table.summary)
                        print(extracted_table.markdown)
                        print(extracted_table.toc)
                        toc_data = extracted_table
                        break
            
            toc_md = toc_data.markdown
            
            section_md = []
            
            for element, i in doc.iterate_items():
                if element.label == "heading" and element.text in toc_md:
                    section_md.append(element.export_to_markdown())
                
                if len(section_md) > 0:
                    if isinstance(element, TableItem):
                        img = element.get_image(doc)
                        image_path = save_image(img, pdf_file.stem)

                        extracted_table = table_extractor(image_path)
                        table = f"""
Table title: {extracted_table.title}

Table summary: {extracted_table.summary}

Table Markdown: {extracted_table.markdown}
                        """
                        section_md.append(table)
                        
                    if isinstance(element, PictureItem):
                        img = element.get_image(doc)
                        image_path = save_image(img, pdf_file.stem)
                        
                        extracted_image = image_extractor(image_path)