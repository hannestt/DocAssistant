from neo4j import GraphDatabase, ManagedTransaction


class Neo4jStore:
    """
    Manages all interactions with the Neo4j graph database.

    Handles:
    - Storing extracted entities and relationships
    - Querying entities connected to a document
    - Querying relationships between entities
    - Deleting a document's graph data

    Usage:
        store = Neo4jStore(uri='bolt://localhost:7687',
                           user='neo4j', password='password')
        store.store_extraction(extraction)
        entities = store.get_document_entities('report.pdf')
        store.close()
    """

    def __init__(
        self,
        uri: str = "bolt://localhost:7687",
        user: str = "neo4j",
        password: str = "password",
    ) -> None:
        self.driver = GraphDatabase.driver(uri, auth=(user, password))
        self.driver.verify_connectivity()

    def close(self) -> None:
        self.driver.close()

    def store_extraction(self, extraction: dict) -> None:
        """
        Store entities and relationships from one chunk into Neo4j.

        Args:
            extraction: Output of the entity extractor:
                {
                    'source': str,
                    'chunk_index': int,
                    'entities': [{'name': str, 'type': str}],
                    'relationships': [
                        {'source': str, 'relation': str, 'target': str}
                    ]
                }
        """
        with self.driver.session() as session:
            session.execute_write(self._write_extraction, extraction)

    def get_document_entities(self, source: str) -> list[dict]:
        """
        Return all entities linked to a document.

        Args:
            source: Source filename (e.g. 'report.pdf').

        Returns:
            List of dicts: { name, type }
        """
        cypher = """
            MATCH (d:Document {name: $source})-[:CONTAINS]->(e:Entity)
            RETURN DISTINCT e.name AS name, e.type AS type
            ORDER BY e.type, e.name
        """
        with self.driver.session() as session:
            result = session.run(cypher, source=source)
            return [dict(r) for r in result]

    def get_entity_connections(
        self, entity_name: str, hops: int = 1
    ) -> list[dict]:
        """
        Return entities connected to a given entity within N hops.

        Args:
            entity_name: Name of the entity to start from.
            hops: Number of relationship hops to traverse (default 1).

        Returns:
            List of dicts: { name, type, relation }
        """
        cypher = f"""
            MATCH (e:Entity {{name: $name}})-[r*1..{hops}]-(connected:Entity)
            RETURN DISTINCT
                connected.name AS name,
                connected.type AS type,
                [rel in r | rel.type][0] AS relation
        """
        with self.driver.session() as session:
            result = session.run(cypher, name=entity_name)
            return [dict(r) for r in result]

    def get_all_relationships(self, source: str) -> list[dict]:
        """
        Return all entity relationships extracted from a document.

        Args:
            source: Source filename.

        Returns:
            List of dicts: { from, relation, to }
        """
        cypher = """
            MATCH (d:Document {name: $source})-[:CONTAINS]->(a:Entity)
            MATCH (a)-[r:RELATED {source_doc: $source}]->(b:Entity)
            RETURN a.name AS `from`, r.type AS relation, b.name AS `to`
            ORDER BY r.type
        """
        with self.driver.session() as session:
            result = session.run(cypher, source=source)
            return [dict(r) for r in result]

    def delete_document(self, source: str) -> None:
        """
        Remove all graph data belonging to a document.
        Entities shared with other documents are preserved.

        Args:
            source: Source filename.
        """
        cypher = """
            MATCH (d:Document {name: $source})
            OPTIONAL MATCH (d)-[r:CONTAINS]->(e:Entity)
            DELETE r
            WITH d, e
            WHERE NOT EXISTS {
                MATCH (other:Document)-[:CONTAINS]->(e)
                WHERE other.name <> $source
            }
            DETACH DELETE e
            WITH d
            DETACH DELETE d
        """
        with self.driver.session() as session:
            session.run(cypher, source=source)

    @staticmethod
    def _write_extraction(
        tx: ManagedTransaction, extraction: dict
    ) -> None:
        source = extraction["source"]
        chunk_index = extraction["chunk_index"]

        tx.run("MERGE (d:Document {name: $name})", name=source)

        for entity in extraction["entities"]:
            tx.run(
                """
                MERGE (e:Entity {name: $name})
                ON CREATE SET e.type = $type
                WITH e
                MATCH (d:Document {name: $source})
                MERGE (d)-[:CONTAINS {chunk_index: $chunk_index}]->(e)
                """,
                name=entity["name"],
                type=entity["type"],
                source=source,
                chunk_index=chunk_index,
            )

        for rel in extraction["relationships"]:
            tx.run(
                """
                MERGE (a:Entity {name: $source_name})
                MERGE (b:Entity {name: $target_name})
                MERGE (a)-[r:RELATED {
                    type: $rel_type,
                    source_doc: $source_doc
                }]->(b)
                """,
                source_name=rel["source"],
                target_name=rel["target"],
                rel_type=rel["relation"],
                source_doc=source,
            )
