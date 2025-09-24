# services/chunking_service.py

# Define our chunking parameters
CHUNK_SIZE = 1000  # The target size of each chunk in characters
CHUNK_OVERLAP = 200 # The number of characters to overlap between chunks

def chunk_content(parsed_blocks: list) -> list:
    """
    Chunks the parsed content blocks into smaller, manageable pieces.
    
    Returns:
        A list of dictionaries, where each dict is a chunk with its metadata.
    """
    chunks = []
    for block in parsed_blocks:
        content = block.get("content", "")
        block_type = block.get("type", "unknown")

        if not content.strip():
            continue

        # Keep tables as a single chunk, as splitting them would destroy their meaning
        if block_type == "table":
            chunks.append({
                "type": "table",
                "content": content
            })
            continue

        # For text-based blocks, split them into chunks
        for i in range(0, len(content), CHUNK_SIZE - CHUNK_OVERLAP):
            chunk_text = content[i:i + CHUNK_SIZE]
            chunks.append({
                "type": block_type, # e.g., 'paragraph' or 'ocr_text'
                "content": chunk_text
            })
            
    return chunks