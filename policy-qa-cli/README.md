# PolicyQA - Policy Document Q&A Assistant

AI-powered assistant to understand complex policy documents.

## Features

- Parse PDF/TXT policy documents
- Semantic search for terms
- Coverage classification
- Section summarization
- Q&A with references

## Installation

pip install -r requirements.txt

## Configuration

Add your Groq API key to `.env`:
GROQ_API_KEY=your_key_here

## Usage

python main.py

## Functions

- `parseText()` - Parse documents
- `searchText()` - Search terms
- `classifyText()` - Classify coverage
- `summarizeText()` - Summarize sections
- `displayInformation()` - Display answers

## Project Structure

policy-qa-cli/
├── main.py # Entry point
├── config.py # Configuration
├── parser.py # Document parsing
├── search.py # Semantic search
├── classifier.py # Coverage classification
├── summarizer.py # Section summarization
├── display.py # Display formatting
└── groq_api.py # Groq API wrapper