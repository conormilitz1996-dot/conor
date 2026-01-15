"""Document Management API Module.

This module provides a file-based document management system with metadata support,
search capabilities, and statistics tracking. Documents are stored as text files with
associated metadata in JSON format.

The API supports:
    - Creating, reading, updating, and deleting documents
    - Tagging and custom metadata
    - Full-text and metadata-based search
    - Document statistics and analytics

Example:
    Basic usage of the DocumentAPI:

        >>> api = DocumentAPI(storage_path="./my_docs")
        >>> doc_id = api.create_document("Hello World", tags=["greeting"])
        >>> doc = api.get_document(doc_id)
        >>> print(doc["content"])
        Hello World

Attributes:
    None - This module only contains the DocumentAPI class.
"""

import os
import json
from typing import Dict, List, Optional
from datetime import datetime
import hashlib


class DocumentAPI:
    """A file-based document management system with metadata and search capabilities.

    This class provides a simple but powerful document storage system that persists
    documents as text files on disk and maintains metadata in a JSON file. Each
    document is assigned a unique ID based on content hash and timestamp.

    The DocumentAPI supports CRUD operations, tagging, custom metadata, and various
    search capabilities including full-text search, tag filtering, and date range
    queries.

    Attributes:
        storage_path (str): The directory path where documents and metadata are stored.
        metadata_file (str): The full path to the metadata JSON file.
        metadata (Dict[str, Dict]): In-memory cache of document metadata, keyed by
            document ID. Each entry contains created_at, updated_at, tags,
            custom_metadata, and size fields.

    Example:
        >>> api = DocumentAPI(storage_path="./documents")
        >>> doc_id = api.create_document(
        ...     content="Meeting notes from today",
        ...     tags=["meeting", "notes"],
        ...     metadata={"author": "John Doe"}
        ... )
        >>> doc = api.get_document(doc_id)
        >>> results = api.search_documents(tags=["meeting"])
        >>> stats = api.get_statistics()
    """

    def __init__(self, storage_path: str = "./documents"):
        """Initialize the DocumentAPI with a specified storage location.

        Creates the storage directory if it doesn't exist and loads existing
        metadata from disk. If no metadata file exists, initializes with an
        empty metadata dictionary.

        Args:
            storage_path (str, optional): The directory path where documents and
                metadata will be stored. Defaults to "./documents".

        Example:
            >>> api = DocumentAPI()  # Uses default "./documents" path
            >>> api = DocumentAPI(storage_path="/var/data/docs")  # Custom path
        """
        self.storage_path = storage_path
        self.metadata_file = os.path.join(storage_path, "metadata.json")
        if not os.path.exists(storage_path):
            os.makedirs(storage_path)
        self._load_metadata()

    def _load_metadata(self):
        """Load document metadata from disk into memory.

        Reads the metadata JSON file if it exists, otherwise initializes an
        empty metadata dictionary. This method is called automatically during
        initialization.

        Note:
            This is a private method and should not be called directly by users.
        """
        if os.path.exists(self.metadata_file):
            with open(self.metadata_file, 'r') as f:
                self.metadata = json.load(f)
        else:
            self.metadata = {}

    def _save_metadata(self):
        """Persist the current metadata dictionary to disk.

        Writes the in-memory metadata to the metadata.json file with
        indentation for readability. This method is called automatically
        after any operation that modifies metadata.

        Note:
            This is a private method and should not be called directly by users.
        """
        with open(self.metadata_file, 'w') as f:
            json.dump(self.metadata, f, indent=2)

    def _generate_doc_id(self, content: str) -> str:
        """Generate a unique document identifier based on content and timestamp.

        Creates a 16-character hexadecimal ID by hashing the document content
        combined with the current timestamp. This ensures uniqueness even for
        identical content created at different times.

        Args:
            content (str): The document content to hash.

        Returns:
            str: A 16-character hexadecimal string that serves as a unique
                document identifier.

        Note:
            This is a private method and should not be called directly by users.
            The ID is deterministic for the same content and timestamp but
            practically unique across different creation times.
        """
        timestamp = datetime.now().isoformat()
        hash_input = f"{content}{timestamp}".encode()
        return hashlib.sha256(hash_input).hexdigest()[:16]

    def create_document(self, content: str, tags: Optional[List[str]] = None,
                       metadata: Optional[Dict] = None):
        """Create a new document with optional tags and metadata.

        Stores the document content as a text file and creates associated metadata
        including creation timestamp, tags, and custom metadata fields. A unique
        document ID is automatically generated based on the content and timestamp.

        Args:
            content (str): The text content of the document to store.
            tags (Optional[List[str]], optional): A list of string tags to associate
                with the document for categorization and search. Defaults to None,
                which results in an empty tag list.
            metadata (Optional[Dict], optional): A dictionary of custom metadata
                fields to store with the document. Can contain any key-value pairs
                relevant to your application. Defaults to None, which results in
                an empty metadata dictionary.

        Returns:
            str: The unique document ID (16-character hexadecimal string) that can
                be used to retrieve, update, or delete the document.

        Example:
            >>> api = DocumentAPI()
            >>> doc_id = api.create_document(
            ...     content="Project proposal for Q1 2024",
            ...     tags=["proposal", "business"],
            ...     metadata={"author": "Jane Smith", "department": "Sales"}
            ... )
            >>> print(f"Created document: {doc_id}")
            Created document: a1b2c3d4e5f67890

        Note:
            The document content is stored as plain text. The size of the document
            (in bytes) is automatically calculated and stored in the metadata.
        """
        doc_id = self._generate_doc_id(content)
        doc_path = os.path.join(self.storage_path, f"{doc_id}.txt")

        with open(doc_path, 'w') as f:
            f.write(content)

        self.metadata[doc_id] = {
            "created_at": datetime.now().isoformat(),
            "updated_at": datetime.now().isoformat(),
            "tags": tags or [],
            "custom_metadata": metadata or {},
            "size": len(content)
        }
        self._save_metadata()

        return doc_id

    def get_document(self, doc_id: str):
        """Retrieve a document by its ID, including content and metadata.

        Fetches the complete document information including the text content
        and all associated metadata such as creation time, tags, and custom fields.

        Args:
            doc_id (str): The unique identifier of the document to retrieve.

        Returns:
            Dict[str, Any]: A dictionary containing the document information:
                - id (str): The document identifier
                - content (str): The full text content of the document
                - metadata (Dict): All metadata including:
                    - created_at (str): ISO format timestamp of creation
                    - updated_at (str): ISO format timestamp of last update
                    - tags (List[str]): List of associated tags
                    - custom_metadata (Dict): User-defined metadata fields
                    - size (int): Document size in bytes

        Raises:
            ValueError: If the document ID does not exist in the system.

        Example:
            >>> api = DocumentAPI()
            >>> doc = api.get_document("a1b2c3d4e5f67890")
            >>> print(doc["content"])
            >>> print(doc["metadata"]["tags"])
            >>> print(f"Created: {doc['metadata']['created_at']}")
        """
        if doc_id not in self.metadata:
            raise ValueError(f"Document {doc_id} not found")

        doc_path = os.path.join(self.storage_path, f"{doc_id}.txt")
        with open(doc_path, 'r') as f:
            content = f.read()

        return {
            "id": doc_id,
            "content": content,
            "metadata": self.metadata[doc_id]
        }

    def update_document(self, doc_id: str, content: Optional[str] = None,
                       tags: Optional[List[str]] = None,
                       metadata: Optional[Dict] = None):
        """Update an existing document's content, tags, or metadata.

        Allows partial updates to a document - you can update content, tags, and/or
        custom metadata independently. Only the fields provided will be modified;
        others will remain unchanged. The updated_at timestamp is automatically
        updated whenever this method is called.

        Args:
            doc_id (str): The unique identifier of the document to update.
            content (Optional[str], optional): New content to replace the existing
                document content. If None, content remains unchanged. Defaults to None.
            tags (Optional[List[str]], optional): New list of tags to replace the
                existing tags. If None, tags remain unchanged. Note: This replaces
                the entire tag list, not appends. Defaults to None.
            metadata (Optional[Dict], optional): Dictionary of custom metadata fields
                to merge with existing metadata. Existing keys will be updated, new
                keys will be added, but existing keys not in this dict will remain.
                If None, custom metadata remains unchanged. Defaults to None.

        Returns:
            bool: True if the update was successful.

        Raises:
            ValueError: If the document ID does not exist in the system.

        Example:
            >>> api = DocumentAPI()
            >>> # Update only content
            >>> api.update_document("a1b2c3d4e5f67890", content="Updated content")
            True
            >>> # Update only tags
            >>> api.update_document("a1b2c3d4e5f67890", tags=["urgent", "reviewed"])
            True
            >>> # Update multiple fields at once
            >>> api.update_document(
            ...     "a1b2c3d4e5f67890",
            ...     content="Final version",
            ...     tags=["final"],
            ...     metadata={"reviewer": "John Doe", "status": "approved"}
            ... )
            True

        Note:
            The updated_at timestamp is automatically set to the current time,
            regardless of which fields are updated. Document size is recalculated
            if content is updated.
        """
        if doc_id not in self.metadata:
            raise ValueError(f"Document {doc_id} not found")

        if content is not None:
            doc_path = os.path.join(self.storage_path, f"{doc_id}.txt")
            with open(doc_path, 'w') as f:
                f.write(content)
            self.metadata[doc_id]["size"] = len(content)

        if tags is not None:
            self.metadata[doc_id]["tags"] = tags

        if metadata is not None:
            self.metadata[doc_id]["custom_metadata"].update(metadata)

        self.metadata[doc_id]["updated_at"] = datetime.now().isoformat()
        self._save_metadata()

        return True

    def delete_document(self, doc_id: str):
        """Permanently delete a document and its metadata.

        Removes both the document file from disk and its associated metadata.
        This operation cannot be undone.

        Args:
            doc_id (str): The unique identifier of the document to delete.

        Returns:
            bool: True if the deletion was successful.

        Raises:
            ValueError: If the document ID does not exist in the system.

        Example:
            >>> api = DocumentAPI()
            >>> api.delete_document("a1b2c3d4e5f67890")
            True
            >>> # Attempting to retrieve deleted document will raise ValueError
            >>> api.get_document("a1b2c3d4e5f67890")
            ValueError: Document a1b2c3d4e5f67890 not found

        Warning:
            This operation is permanent and cannot be reversed. Ensure you have
            proper backups if needed before deleting important documents.
        """
        if doc_id not in self.metadata:
            raise ValueError(f"Document {doc_id} not found")

        doc_path = os.path.join(self.storage_path, f"{doc_id}.txt")
        if os.path.exists(doc_path):
            os.remove(doc_path)

        del self.metadata[doc_id]
        self._save_metadata()

        return True

    def search_documents(self, query: str = None, tags: List[str] = None,
                        start_date: str = None, end_date: str = None):
        """Search for documents using multiple filter criteria.

        Performs a flexible search across documents using any combination of
        full-text content search, tag filtering, and date range filtering. All
        filters are applied using AND logic - a document must match all provided
        criteria to be included in results.

        Args:
            query (str, optional): A text string to search for within document content.
                The search is case-insensitive and matches any document containing
                the query string. Defaults to None (no content filtering).
            tags (List[str], optional): A list of tags to filter by. Documents must
                have at least one of the specified tags to match (OR logic within
                tags). Defaults to None (no tag filtering).
            start_date (str, optional): ISO format date string (e.g., "2024-01-01").
                Only documents created on or after this date will be included.
                Defaults to None (no start date filter).
            end_date (str, optional): ISO format date string (e.g., "2024-12-31").
                Only documents created on or before this date will be included.
                Defaults to None (no end date filter).

        Returns:
            List[Dict[str, Any]]: A list of matching documents. Each result contains:
                - id (str): The document identifier
                - metadata (Dict): The document's metadata (excluding content for
                  performance reasons - use get_document to retrieve content)

        Example:
            >>> api = DocumentAPI()
            >>> # Search by content only
            >>> results = api.search_documents(query="meeting")
            >>> # Search by tags only
            >>> results = api.search_documents(tags=["urgent", "todo"])
            >>> # Search by date range
            >>> results = api.search_documents(
            ...     start_date="2024-01-01",
            ...     end_date="2024-12-31"
            ... )
            >>> # Combined search with multiple criteria
            >>> results = api.search_documents(
            ...     query="budget",
            ...     tags=["finance"],
            ...     start_date="2024-01-01"
            ... )
            >>> for result in results:
            ...     print(f"Found: {result['id']} - Tags: {result['metadata']['tags']}")

        Note:
            - Content search (query) is case-insensitive
            - Tag matching uses OR logic (any tag match counts)
            - All filter criteria use AND logic (all must match)
            - For performance, document content is not included in results;
              use get_document() to retrieve full content
            - Date comparisons use ISO format string comparison
        """
        results = []

        for doc_id, meta in self.metadata.items():
            match = True

            if tags:
                if not any(tag in meta.get("tags", []) for tag in tags):
                    match = False

            if start_date:
                if meta["created_at"] < start_date:
                    match = False

            if end_date:
                if meta["created_at"] > end_date:
                    match = False

            if query and match:
                doc_path = os.path.join(self.storage_path, f"{doc_id}.txt")
                with open(doc_path, 'r') as f:
                    if query.lower() not in f.read().lower():
                        match = False

            if match:
                results.append({
                    "id": doc_id,
                    "metadata": meta
                })

        return results

    def get_statistics(self):
        """Get statistical information about all documents in the system.

        Calculates and returns aggregate statistics across all stored documents,
        including document count, total storage size, and tag usage information.
        This is useful for analytics, monitoring, and understanding the overall
        state of the document repository.

        Returns:
            Dict[str, Any]: A dictionary containing statistical information:
                - total_documents (int): The total number of documents in the system
                - total_size_bytes (int): The combined size of all documents in bytes
                - unique_tags (int): The number of distinct tags used across all documents
                - tags (List[str]): A list of all unique tags in the system

        Example:
            >>> api = DocumentAPI()
            >>> api.create_document("Doc 1", tags=["work", "urgent"])
            >>> api.create_document("Doc 2", tags=["personal"])
            >>> api.create_document("Doc 3", tags=["work"])
            >>> stats = api.get_statistics()
            >>> print(f"Total documents: {stats['total_documents']}")
            Total documents: 3
            >>> print(f"Total size: {stats['total_size_bytes']} bytes")
            Total size: 15 bytes
            >>> print(f"Unique tags: {stats['unique_tags']}")
            Unique tags: 3
            >>> print(f"All tags: {stats['tags']}")
            All tags: ['work', 'urgent', 'personal']

        Note:
            - The total_size_bytes represents the sum of content sizes,
              not the actual disk usage (which includes metadata overhead)
            - Tags are deduplicated across all documents
            - The tags list order is not guaranteed
        """
        total_docs = len(self.metadata)
        total_size = sum(meta.get("size", 0) for meta in self.metadata.values())
        all_tags = set()
        for meta in self.metadata.values():
            all_tags.update(meta.get("tags", []))

        return {
            "total_documents": total_docs,
            "total_size_bytes": total_size,
            "unique_tags": len(all_tags),
            "tags": list(all_tags)
        }
