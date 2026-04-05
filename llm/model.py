import os
from langchain_google_genai import ChatGoogleGenerativeAI
from dotenv import load_dotenv

from llm.output_structures import TableModel, ImageModel
from settings import settings

load_dotenv()

model_name = settings.config.llm.model_name
google_api_key = os.getenv("GOOGLE_API_KEY")

llm = ChatGoogleGenerativeAI(
    model=model_name,
    google_api_key=google_api_key
)

structured_llm_table = llm.with_structured_output(TableModel)
structured_llm_image = llm.with_structured_output(ImageModel)