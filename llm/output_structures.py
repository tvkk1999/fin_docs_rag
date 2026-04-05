from typing import Optional, List, Dict
from pydantic import BaseModel, Field

# TableModel - For tables and TOC in the document
class TOCItem(BaseModel):
    item: str = Field(description="Item title like 'Item 1. Business'")
    page: int = Field(description="Page number")

class Section(BaseModel):
    items: List[TOCItem]

class TableOfContents(BaseModel):
    sections: Dict[str, Section] = Field(
        description="Mapping of section names like 'Part I' to their items"
    )

class TableModel(BaseModel):
  title: str = Field(description="Title of the table")
  summary: str = Field(description="Summary of the table")
  markdown: str = Field(
    description="Markdown table with proper headers, rows, and alignment"
  )
  toc: Optional[TableOfContents] = Field(description="If the table is a table of contents table, then extracted contents")


# ImageModel - For images and chart in the document
class Axis(BaseModel):
    name: str = Field(description="Axis name (e.g., Time, Revenue)")
    values: Optional[str] = Field(description="Range or type of values (e.g., 2020-2024, USD millions)")


class FinancialMetric(BaseModel):
    name: str = Field(description="Metric name (e.g., Revenue, Profit)")
    value: Optional[str] = Field(description="Metric value if visible")
    trend: Optional[str] = Field(description="Trend (increasing, decreasing, stable)")


class ChartDetails(BaseModel):
    chart_title: str = Field(description="Title of the chart")
    summary: str = Field(description="Short explanation of what the chart shows")
    chart_type: str = Field(description="Type of chart (bar, line, pie, etc.)")
    axes: Optional[List[Axis]] = Field(description="List of axes details")
    financial_metrics: Optional[List[FinancialMetric]] = Field(description="Key financial metrics shown")
    trends: Optional[List[str]] = Field(description="Observed trends in the chart")
    key_insights: Optional[List[str]] = Field(description="Important insights derived from the chart")


class ImageDetails(BaseModel):
    image_title: str = Field(description="Title of the image")
    description: str = Field(description="Detailed description of the image")


class ImageModel(BaseModel):
    image_type: str = Field(description="Either 'photo' or 'chart'")
    image_details: Optional[ImageDetails] = Field(description="If it is a normal image")
    chart_details: Optional[ChartDetails] = Field(description="If it is a chart")