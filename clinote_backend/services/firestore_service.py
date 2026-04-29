import asyncio
from typing import Optional, Any
from firebase_admin import firestore


class FirestoreService:
    """Service for Firestore CRUD operations with async support."""

    def __init__(self, db):
        """Initialize with Firestore client."""
        self.db = db

    async def get_doc(self, collection: str, doc_id: str) -> Optional[dict]:
        """Get a single document from a collection."""
        loop = asyncio.get_event_loop()

        def _get():
            doc = self.db.collection(collection).document(doc_id).get()
            return doc.to_dict() if doc.exists else None

        result = await loop.run_in_executor(None, _get)
        if result:
            result["id"] = doc_id
        return result

    async def create_doc(
        self, collection: str, data: dict, doc_id: Optional[str] = None
    ) -> str:
        """Create a document in a collection. Returns the document ID."""
        loop = asyncio.get_event_loop()

        def _create():
            if doc_id:
                self.db.collection(collection).document(doc_id).set(data)
                return doc_id
            else:
                ref = self.db.collection(collection).add(data)
                return ref[1].id

        return await loop.run_in_executor(None, _create)

    async def update_doc(self, collection: str, doc_id: str, data: dict) -> None:
        """Update a document in a collection."""
        loop = asyncio.get_event_loop()

        def _update():
            self.db.collection(collection).document(doc_id).update(data)

        return await loop.run_in_executor(None, _update)

    async def query_docs(
        self, collection: str, filters: list[tuple], limit: int = 100
    ) -> list[dict]:
        """
        Query documents with optional filters.

        Args:
            collection: Collection name
            filters: List of (field, op, value) tuples
            limit: Maximum number of documents to return

        Returns:
            List of documents with 'id' field
        """
        loop = asyncio.get_event_loop()

        def _query():
            query = self.db.collection(collection)
            for field, op, value in filters:
                query = query.where(field, op, value)
            docs = query.limit(limit).stream()
            results = []
            for doc in docs:
                data = doc.to_dict()
                data["id"] = doc.id
                results.append(data)
            return results

        return await loop.run_in_executor(None, _query)

    async def get_subdoc(
        self, collection: str, doc_id: str, subcollection: str, subdoc_id: str
    ) -> Optional[dict]:
        """Get a single document from a subcollection."""
        loop = asyncio.get_event_loop()

        def _get():
            doc = (
                self.db.collection(collection)
                .document(doc_id)
                .collection(subcollection)
                .document(subdoc_id)
                .get()
            )
            return doc.to_dict() if doc.exists else None

        result = await loop.run_in_executor(None, _get)
        if result:
            result["id"] = subdoc_id
        return result

    async def create_subdoc(
        self,
        collection: str,
        doc_id: str,
        subcollection: str,
        data: dict,
        subdoc_id: Optional[str] = None,
    ) -> str:
        """Create a document in a subcollection. Returns the document ID."""
        loop = asyncio.get_event_loop()

        def _create():
            if subdoc_id:
                self.db.collection(collection).document(doc_id).collection(subcollection).document(subdoc_id).set(data)
                return subdoc_id
            else:
                ref = self.db.collection(collection).document(doc_id).collection(subcollection).add(data)
                return ref[1].id

        return await loop.run_in_executor(None, _create)

    async def update_subdoc(
        self, collection: str, doc_id: str, subcollection: str, subdoc_id: str, data: dict
    ) -> None:
        """Update a document in a subcollection."""
        loop = asyncio.get_event_loop()

        def _update():
            self.db.collection(collection).document(doc_id).collection(subcollection).document(subdoc_id).update(data)

        return await loop.run_in_executor(None, _update)

    async def query_subdocs(
        self,
        collection: str,
        doc_id: str,
        subcollection: str,
        filters: list[tuple] = [],
        limit: int = 100,
    ) -> list[dict]:
        """
        Query documents in a subcollection with optional filters.

        Args:
            collection: Parent collection name
            doc_id: Parent document ID
            subcollection: Subcollection name
            filters: List of (field, op, value) tuples
            limit: Maximum number of documents to return

        Returns:
            List of documents with 'id' field
        """
        loop = asyncio.get_event_loop()

        def _query():
            query = (
                self.db.collection(collection)
                .document(doc_id)
                .collection(subcollection)
            )
            for field, op, value in filters:
                query = query.where(field, op, value)
            docs = query.limit(limit).stream()
            results = []
            for doc in docs:
                data = doc.to_dict()
                data["id"] = doc.id
                results.append(data)
            return results

        return await loop.run_in_executor(None, _query)
