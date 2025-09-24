# api/rag_router.py

from fastapi import APIRouter
from schemas.rag_schemas import QueryRequest
from services.vector_db_service import vector_db_service

router = APIRouter()

@router.post("/query")
def process_query(request: QueryRequest):
    """
    Receives a query, finds relevant document chunks from the vector store,
    and returns them in a clean JSON format.
    """
    print(f"Received query: {request.query}")
    
    try:
        search_results = vector_db_service.query_documents(
            query_text=request.query,
            n_results=5
        )
        
        response_chunks = []
        if search_results and search_results.get('documents'):
            for i, doc_content in enumerate(search_results['documents'][0]):
                response_chunks.append({
                    "content": doc_content,
                    "metadata": search_results['metadatas'][0][i],
                    "distance": search_results['distances'][0][i]
                })

        return {"retrieved_chunks": response_chunks}

    except Exception as e:
        print(f"Error during query processing: {e}")
        return {"error": "An error occurred during the query."}