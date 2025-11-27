# RAG Learning Project

A project to learn Retrieval Augmented Generation (RAG) - a technique that combines information retrieval with large language models to provide accurate, context-aware responses.

## What is RAG?

RAG enhances LLM responses by:
1. **Retrieving** relevant documents from a knowledge base
2. **Augmenting** the LLM prompt with retrieved context
3. **Generating** responses based on both the query and retrieved information

## Project Structure

```
rag-learning-project/
├── data/              # Sample documents for the knowledge base
├── src/               # Source code
│   ├── embeddings/    # Document embedding logic
│   ├── retrieval/     # Vector search and retrieval
│   └── generation/    # LLM integration
├── notebooks/         # Jupyter notebooks for learning
├── tests/             # Unit tests
├── requirements.txt   # Python dependencies
└── README.md         # This file
```

## Learning Path

1. **Document Processing**: Learn to load and chunk documents
2. **Embeddings**: Convert text to vector representations
3. **Vector Database**: Store and search embeddings
4. **Retrieval**: Find relevant documents based on queries
5. **Generation**: Use LLM with retrieved context
6. **Evaluation**: Measure RAG system performance

## Technologies

- **Embeddings**: Sentence Transformers, OpenAI Embeddings
- **Vector DB**: ChromaDB, FAISS, Pinecone
- **LLMs**: OpenAI GPT, Anthropic Claude, Local models (Ollama)
- **Frameworks**: LangChain, LlamaIndex

## Getting Started

1. Create a virtual environment
2. Install dependencies: `pip install -r requirements.txt`
3. Explore the notebooks in order
4. Run example scripts in `src/`

## Resources

- [RAG Paper](https://arxiv.org/abs/2005.11401)
- [LangChain RAG Tutorial](https://python.langchain.com/docs/use_cases/question_answering/)
- [Pinecone RAG Guide](https://www.pinecone.io/learn/retrieval-augmented-generation/)
