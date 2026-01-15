# Document Management API

A simple yet powerful file-based document management system with metadata support, search capabilities, and statistics tracking.

## Features

- **CRUD Operations**: Create, read, update, and delete documents
- **Metadata Support**: Add tags and custom metadata to documents
- **Full-Text Search**: Search document content with case-insensitive matching
- **Tag Filtering**: Filter documents by tags
- **Date Range Queries**: Find documents within specific time periods
- **Statistics**: Get insights about your document repository

## Installation

Simply import the `DocumentAPI` class from the `document_api` module:

```python
from document_api import DocumentAPI
```

## Quick Start

```python
from document_api import DocumentAPI

# Initialize the API
api = DocumentAPI(storage_path="./my_documents")

# Create a document
doc_id = api.create_document(
    content="This is my first document",
    tags=["example", "tutorial"],
    metadata={"author": "John Doe", "version": "1.0"}
)

print(f"Created document: {doc_id}")

# Retrieve the document
doc = api.get_document(doc_id)
print(f"Content: {doc['content']}")
print(f"Tags: {doc['metadata']['tags']}")

# Search for documents
results = api.search_documents(tags=["example"])
print(f"Found {len(results)} document(s)")

# Get statistics
stats = api.get_statistics()
print(f"Total documents: {stats['total_documents']}")
```

## Usage Examples

### Creating Documents

```python
api = DocumentAPI()

# Simple document
doc_id = api.create_document("Hello World")

# Document with tags
doc_id = api.create_document(
    content="Meeting notes from Q1 review",
    tags=["meeting", "q1", "review"]
)

# Document with tags and metadata
doc_id = api.create_document(
    content="Project proposal for new feature",
    tags=["proposal", "feature"],
    metadata={
        "author": "Jane Smith",
        "department": "Engineering",
        "priority": "high"
    }
)
```

### Retrieving Documents

```python
# Get a document by ID
doc = api.get_document(doc_id)

# Access content and metadata
print(doc["content"])
print(doc["metadata"]["created_at"])
print(doc["metadata"]["tags"])
print(doc["metadata"]["custom_metadata"]["author"])
```

### Updating Documents

```python
# Update content only
api.update_document(doc_id, content="Updated content")

# Update tags only
api.update_document(doc_id, tags=["new", "tags"])

# Update custom metadata only
api.update_document(doc_id, metadata={"status": "reviewed"})

# Update multiple fields at once
api.update_document(
    doc_id,
    content="Final version",
    tags=["final", "approved"],
    metadata={"reviewer": "John Doe", "approved": True}
)
```

### Searching Documents

```python
# Search by content (case-insensitive)
results = api.search_documents(query="meeting")

# Search by tags (OR logic - matches any tag)
results = api.search_documents(tags=["urgent", "todo"])

# Search by date range
results = api.search_documents(
    start_date="2024-01-01",
    end_date="2024-12-31"
)

# Combined search
results = api.search_documents(
    query="budget",
    tags=["finance", "planning"],
    start_date="2024-01-01"
)

# Process results
for result in results:
    print(f"ID: {result['id']}")
    print(f"Tags: {result['metadata']['tags']}")
    print(f"Created: {result['metadata']['created_at']}")
```

### Deleting Documents

```python
# Delete a document permanently
api.delete_document(doc_id)
```

### Getting Statistics

```python
stats = api.get_statistics()

print(f"Total documents: {stats['total_documents']}")
print(f"Total size: {stats['total_size_bytes']} bytes")
print(f"Unique tags: {stats['unique_tags']}")
print(f"All tags: {stats['tags']}")
```

## Complete Example

Here's a complete example demonstrating a typical workflow:

```python
from document_api import DocumentAPI

# Initialize API
api = DocumentAPI(storage_path="./project_docs")

# Create several documents
docs = []
docs.append(api.create_document(
    "Sprint planning meeting - Discussed features A, B, C",
    tags=["meeting", "sprint", "planning"],
    metadata={"attendees": 5, "duration_minutes": 60}
))

docs.append(api.create_document(
    "Technical design for Feature A",
    tags=["design", "feature-a"],
    metadata={"author": "Alice", "status": "draft"}
))

docs.append(api.create_document(
    "Budget proposal for Q2",
    tags=["budget", "finance", "q2"],
    metadata={"amount": 50000, "approved": False}
))

# Search for all meeting-related documents
meeting_docs = api.search_documents(tags=["meeting"])
print(f"Found {len(meeting_docs)} meeting documents")

# Update a document status
api.update_document(
    docs[1],
    metadata={"status": "reviewed", "reviewer": "Bob"}
)

# Get updated document
doc = api.get_document(docs[1])
print(f"Status: {doc['metadata']['custom_metadata']['status']}")

# Get repository statistics
stats = api.get_statistics()
print(f"\nRepository Statistics:")
print(f"  Documents: {stats['total_documents']}")
print(f"  Total Size: {stats['total_size_bytes']} bytes")
print(f"  Tags in use: {', '.join(stats['tags'])}")

# Clean up - delete a document
api.delete_document(docs[0])
```

## API Reference

### DocumentAPI Class

#### `__init__(storage_path="./documents")`
Initialize the API with a storage location.

#### `create_document(content, tags=None, metadata=None)`
Create a new document and return its ID.

#### `get_document(doc_id)`
Retrieve a document by ID with full content and metadata.

#### `update_document(doc_id, content=None, tags=None, metadata=None)`
Update document content, tags, or metadata.

#### `delete_document(doc_id)`
Permanently delete a document.

#### `search_documents(query=None, tags=None, start_date=None, end_date=None)`
Search documents using multiple criteria.

#### `get_statistics()`
Get aggregate statistics about all documents.

## Data Structure

### Document Metadata Format

```python
{
    "created_at": "2024-01-15T10:30:00.123456",  # ISO format timestamp
    "updated_at": "2024-01-15T14:20:00.654321",  # ISO format timestamp
    "tags": ["tag1", "tag2", "tag3"],            # List of tags
    "custom_metadata": {                          # User-defined fields
        "key1": "value1",
        "key2": "value2"
    },
    "size": 1024                                  # Document size in bytes
}
```

## Error Handling

The API raises `ValueError` when attempting to access non-existent documents:

```python
try:
    doc = api.get_document("invalid_id")
except ValueError as e:
    print(f"Error: {e}")
    # Output: Error: Document invalid_id not found
```

## Storage Format

- Documents are stored as plain text files: `{doc_id}.txt`
- Metadata is stored in a single JSON file: `metadata.json`
- All files are located in the specified `storage_path` directory

## Best Practices

1. **Use descriptive tags**: Tags help organize and find documents quickly
2. **Add relevant metadata**: Store additional context in custom metadata
3. **Regular backups**: The delete operation is permanent
4. **Consistent tag naming**: Use lowercase and consistent naming conventions
5. **ISO date formats**: Use ISO format strings for date filtering

## Limitations

- Documents are stored as plain text (no binary support)
- Full-text search loads entire files (may be slow for large documents)
- No concurrent access protection (not thread-safe)
- Date filtering uses string comparison (requires ISO format)

## License

This is a demonstration project for documentation purposes.
