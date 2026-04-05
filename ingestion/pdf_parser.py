from docling.datamodel.base_models import InputFormat
from docling.document_converter import DocumentConverter, PdfFormatOption
from docling.datamodel.pipeline_options import PdfPipelineOptions


pipeline_options = PdfPipelineOptions()
pipeline_options.images_scale = 1.5
pipeline_options.generate_picture_images = True
pipeline_options.do_table_structure = False
pipeline_options.generate_table_images = True


parser = DocumentConverter(
    format_options={
        InputFormat.PDF: PdfFormatOption(pipeline_options=pipeline_options)
    }
)