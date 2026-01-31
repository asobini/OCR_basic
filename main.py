import matplotlib.pyplot as plt # Import matplotlib for displaying images
from PIL import Image # Import the Python Imaging Library
import pytesseract # Import the pytesseract library for OCR

# langchain impports, langchain is framwork for building applications with LLMs
from langchain.agents import create_tool_calling_agent, AgentExecutor
from langchain_core.prompts import ChatPromptTemplate, MessagesPlaceholder

from langchain_openai import ChatOpenAI

# Create OCR tool using pytesseract

from langchain.tools import tool

@tool 
#tool decorator from langchain to define a tool used by the agent
def ocr_read_document(image_path: str) -> str:
    """Extract text from an image document using OCR and return the text."""
    try:
        # Open the image file
        image = Image.open(image_path)
        # Use pytesseract to do OCR on the image
        text = pytesseract.image_to_string(image)
        return text
    except Exception as e:
        return f"Error processing image: {e}"
    
image = Image.open('invoice.png')
image.show()

# Use OCR to parse simple document
ocr_text = ocr_read_document("invoice.png")
print("Raw OCR Output:\n----------------\n", ocr_text)

# Use regex to extract specific fields from the OCR text
import re

# Regex to find Tax or Total
tax_match = re.search(r'Tax\s*\$?([0-9.,]+)', ocr_text)
total_match = re.search(r'Total\s*\$?([0-9.,]+)', ocr_text)

# Print tax amount if found
if tax_match:
    print("Tax found by regex:", tax_match.group(1))
else:
    print("Tax not found by regex.")

# Print total amount if found
if total_match:
    print("Total found by regex:", total_match.group(1))
else:
    print("Total not found by regex.")

# let's build and agent that can use the ocr_read_document tool and extract info
#########
#########
## build agent with langchain
import os
from dotenv import load_dotenv

# Load environment variables from .env
_ = load_dotenv(override=True)

# 1. Define the list of tools
tools = [ocr_read_document]

# 2. Set up the OpenAI model
from langchain_openai import ChatOpenAI
llm = ChatOpenAI(
    model="gpt-5-mini", 
    temperature=1
)


#######################################
# Create the agent using the ReAct framework with the LLM, tools, and prompt. Then set up the AgentExecutor to run the agent loop.

from langchain_core.prompts import ChatPromptTemplate, MessagesPlaceholder
from langchain.agents import create_tool_calling_agent
from langchain.agents import AgentExecutor

# Create the OpenAI-compatible prompt
prompt = ChatPromptTemplate.from_messages(
    [
        (
            "system",
            "You are a helpful assistant designed to extract information from documents." 
            "You have access to this tool: "
            "OCR tool to extract raw text from images "
        ),
        ("user", "{input}"),
        MessagesPlaceholder(variable_name="agent_scratchpad"),
    ]
)

# Create a proper tool-calling agent
agent = create_tool_calling_agent(llm, tools, prompt)

# Set up the AgentExecutor to run the tool-enabled loop
agent_executor = AgentExecutor(agent=agent, tools=tools, verbose=True)

# Run the agent and extract information
task = """
Please process the document at 'invoice.png' using the OCR tool 
and extract the following information in JSON format:
- tax
- total
"""

# Use .invoke() with a dictionary input for the agent_executor
response = agent_executor.invoke({"input": task})