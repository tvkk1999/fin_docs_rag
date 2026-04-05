import uuid
import base64
from PIL import Image

from langchain_core.messages import SystemMessage, HumanMessage
from docling.datamodel.document import PictureItem

from llm.model import structured_llm_table, structured_llm_image
from settings import settings

PATHS = settings.config.paths

def save_image(image_obj, pdf_name):
    """
    Save extracted image
    """
    img_to_save = None
    if isinstance(image_obj, PictureItem):
        # Ensure image data exists within PictureItem
        if image_obj.image is None:
            raise ValueError("No image data found in PictureItem")
        img_to_save = image_obj.image.pil_image
    elif isinstance(image_obj, Image.Image): # Handle direct PIL Image objects
        img_to_save = image_obj
    else:
        raise TypeError(f"Expected PictureItem or PIL.Image, got {type(image_obj)}")

    if img_to_save is None:
        raise ValueError("Could not get image to save.")

    image_name = f"{pdf_name}_{uuid.uuid4().hex}.png"
    image_path = PATHS.images_dir / image_name

    img_to_save.save(image_path)

    return image_path

def encode_image(image_path):
    with open(image_path, "rb") as f:
        return base64.b64encode(f.read()).decode("utf-8")

def table_extractor(image_path):
  image_base64 = encode_image(image_path)

  system_prompt = """
You are an expert financial document analyzer.

Analyze the given table image and extract structured data according to the schema.

FIELDS:

1. title:
   - Extract the table title
   - If missing, infer a short descriptive title

2. summary:
   - Provide a concise explanation of the table

3. markdown:
   - Convert the table into clean markdown format
   - Preserve structure (rows, columns, hierarchy)

4. toc:
   - Determine if the table is a Table of Contents (TOC)

   IF it is a TOC:
     - Extract sections (e.g., "Part I", "Part II")
     - Group items under sections
     - Each item must include:
         - item (full text)
         - page (integer)

   IF it is NOT a TOC:
     - Set toc = null

STRICT RULES:
- Output must strictly follow the schema
- Do NOT hallucinate missing data
- Do NOT create fake sections or items
- Page must always be an integer
- Preserve original wording
- Maintain exact structure in markdown

IMPORTANT:
- Perform TOC detection internally
- Do NOT explain your reasoning
- Only return structured output
  """
  messages = [
      SystemMessage(content=system_prompt),
      HumanMessage(
        content=[
            {"type": "text", "text": "Analyze this table image and extract structured data."},
            {
                "type": "image_url",
                "image_url": f"data:image/png;base64,{image_base64}",
            },
        ]
      )
  ]


  # Invoke model
  response = structured_llm_table.invoke(messages)
  return response


def image_extractor(image_path):
    image_base64 = encode_image(image_path)

    system_prompt = """
You are an expert visual and financial data analyst.

Analyze the given image and extract structured data according to the schema.

STEP 1: Determine image type
- If it is a real-world picture → image_type = "photo"
- If it is a chart/graph → image_type = "chart"

--------------------------------------

IF image_type = "photo":
- Extract:
  1. image_title:
     - Short descriptive title
  2. description:
     - Detailed explanation of what is happening in the image
     - Include objects, people, environment, and context

--------------------------------------

IF image_type = "chart":
- Extract:

  1. chart_title:
     - Exact title if present, else infer

  2. summary:
     - What the chart represents

  3. chart_type:
     - bar, line, pie, area, etc.

  4. axes:
     - Include axis names and value types if visible

  5. financial_metrics:
     - Extract key metrics (Revenue, Profit, etc.)
     - Include values if readable
     - Mention trend if visible

  6. trends:
     - Patterns like growth, decline, seasonality

  7. key_insights:
     - Important conclusions from the chart

--------------------------------------

STRICT RULES:
- Output must strictly follow the schema
- Do NOT hallucinate unreadable values
- Do NOT assume financial metrics if not present
- If something is not visible → set it as null
- Keep descriptions precise and factual
- Do NOT explain reasoning
- Only return structured output
"""

    messages = [
        SystemMessage(content=system_prompt),
        HumanMessage(
            content=[
                {"type": "text", "text": "Analyze this image and extract structured data."},
                {
                    "type": "image_url",
                    "image_url": f"data:image/png;base64,{image_base64}",
                },
            ]
        )
    ]

    response = structured_llm_image.invoke(messages)
    return response