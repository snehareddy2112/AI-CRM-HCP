from datetime import date
from langchain_core.prompts import ChatPromptTemplate
from app.agent.llm import llm
from app.agent.extraction_schema import InteractionExtraction

extraction_prompt = ChatPromptTemplate.from_messages([
    (
        "system",
        "You are an expert medical CRM data extraction assistant. "
        "Extract all structured interaction fields from the medical sales representative's notes. "
        "Today's date is {current_date} (Year: {current_year}). "
        "Resolve all dates (such as 'today', '20th July', 'next Friday') to standard YYYY-MM-DD format. "
        "Be thorough in extracting discussion details into 'summary', products into 'products_discussed', and next steps into 'next_action'."
    ),
    ("human", "{text}"),
])

structured_extractor = extraction_prompt | llm.with_structured_output(InteractionExtraction)


def extract_interaction(text: str) -> InteractionExtraction:
    today = date.today()
    return structured_extractor.invoke({
        "current_date": today.isoformat(),
        "current_year": str(today.year),
        "text": text,
    })