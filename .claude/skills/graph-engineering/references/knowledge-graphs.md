# Knowledge Graphs

Read this when the user wants to model data as a graph: design a schema, write Cypher, combine structured data (CSVs, tables) with unstructured text (docs, reviews, transcripts) for retrieval or analysis.

## Contents
1. What a knowledge graph is
2. Why graphs beat joins for connected questions
3. Cypher pattern matching
4. The three subgraphs: domain, lexical, subject
5. Designing a schema (the agentic workflow)
6. Construction
7. Checklist

---

## 1. What it is

A database of **nodes** (things: people, products, parts, suppliers, documents, chunks) and **relationships** (how things connect), where relationships are first-class records, not join-table conventions.

- Nodes have one or more labels (`:Person`, `:Product`) and key-value properties.
- Relationships have exactly one type (`:PURCHASED`), always a direction, and can carry properties (quantity, date).
- Query language: Cypher (Neo4j), which reads like natural language, making it a good fit for LLMs that generate or explain queries.

Use a knowledge graph when accuracy of retrieved relationships matters (high-stakes answers, root-cause analysis, recommendations, compliance) and questions hop across several entities. For "find me similar text", plain vector RAG is enough.

## 2. Joins vs graphs

"What should we recommend to ABK?" in SQL: Person → PersonProduct → Product → PersonProduct → Person → PersonProduct → Product, plus an anti-join to exclude what ABK already owns. Six joins, hard to read, slow to extend.

As a graph: drop the join table, turn each row into an arrow, and the question becomes a pattern you can draw.

## 3. Cypher pattern matching

Nodes are in `()`, relationships in `-[]->`.

```cypher
// What did ABK buy?
MATCH (abk:Person {name: $name})-[:PURCHASED]->(p:Product)
RETURN p

// Who else bought those products?
MATCH (abk:Person {name: $name})-[:PURCHASED]->(p:Product)<-[:PURCHASED]-(other:Person)
RETURN DISTINCT other

// Recommend: what did they buy that ABK didn't?
MATCH (abk:Person {name: $name})-[:PURCHASED]->(:Product)<-[:PURCHASED]-(other:Person)-[:PURCHASED]->(rec:Product)
WHERE NOT (abk)-[:PURCHASED]->(rec)
RETURN rec, count(*) AS score
ORDER BY score DESC
```

The `WHERE NOT` clause is a negative pattern: something that must *not* exist. Always pass values as parameters (`$name`), never by string concatenation, especially when the value came from an LLM or a user.

## 4. The three subgraphs

When combining structured and unstructured data, the graph naturally has three parts:

```mermaid
flowchart LR
  subgraph Domain[Domain graph: from CSVs]
    Product --> Assembly --> Part --> Supplier
  end
  subgraph Subject[Subject graph: extracted entities]
    E1[Entity: 'table'] -->|predicate| E2[Entity: 'wobbly leg']
  end
  subgraph Lexical[Lexical graph: from documents]
    Doc --> Chunk1[Chunk + embedding] --> Chunk2[Chunk + embedding]
  end
  Chunk1 -. mentions .-> E1
  E1 -. corresponds to .-> Product
```

- **Domain graph:** structured data you already trust (bill of materials, customers, orders). Each file becomes node types or relationship types. Queried by pattern matching.
- **Lexical graph:** documents split into chunks with vector embeddings, linked to their source document and to neighboring chunks. Queried by similarity search.
- **Subject graph:** entities and subject–predicate–object facts extracted from chunks ("user ABK loves this table"). This is the bridge: extracted entities get linked to matching domain nodes (the "table" mentioned in a review is the `Product` in the catalog).

Retrieval then combines both: vector search finds relevant chunks, graph traversal pulls in the connected entities and structured facts, and the LLM answers with much better grounding than chunks alone.

Example use: a furniture maker doing root-cause analysis. Which products get the most complaints → which assembly/part is mentioned → which supplier provides that part → is it a design problem, a part problem, or a manufacturing process problem?

## 5. Designing the schema (agentic workflow)

Don't eyeball the data and guess a schema. Use this workflow, by hand or built as agents:

1. **User intent.** Ask what questions the graph must answer and why. This is the requirement everything else serves. Output: a goal statement plus example questions. Get it approved.
2. **Source selection.** Look at the available files and pick the ones relevant to the goal (not all of them). Output: an approved file list.
3. **Schema proposal (loop).** A proposer drafts node labels, relationship types, unique keys, and which file maps to what. A critic checks it against the goal and example questions: can each question be answered with a pattern? Are keys unique? Are there orphan node types? Iterate, capped at ~3 rounds. Output: a **graph construction plan**.
4. **For text sources: entity + fact-type proposal.** Decide which entity types (people, products, defects) and which fact types (subject–predicate–object patterns) are worth extracting, aligned with the domain schema so they can be linked. Output: a **knowledge extraction plan**. Note: this step describes what *can* be extracted; it doesn't do the extraction.
5. **Construction.** A deterministic tool executes both plans (see below).

Steps 1–2 are shared between structured and unstructured workflows; only step 3/4 differs.

Schema rules of thumb:
- Nouns become nodes, verbs become relationships. Join tables become relationships (with properties if the join table had extra columns).
- Every node label needs a unique key property. Create constraints on them before loading.
- Relationship types are uppercase verbs (`SUPPLIES`, `CONTAINS`, `MENTIONS`). Direction should read naturally left to right.
- Test the schema against the example questions by writing the Cypher for each before loading any data.

## 6. Construction

The construction tool loops over the plans:
- For each construction rule: load the CSV, `MERGE` nodes on their key, `MERGE` relationships between them (batched with `UNWIND $rows`).
- For each document: split into chunks, embed, create `Document` and `Chunk` nodes with `NEXT_CHUNK` / `PART_OF` relationships, store embeddings in a vector index.
- For each chunk: extract entities and facts per the extraction plan, create them in the subject graph, link `(:Chunk)-[:MENTIONS]->(:Entity)`.
- Entity resolution: link extracted entities to domain nodes by matching names/IDs (exact, then fuzzy or embedding similarity, with a threshold).

Note the graph-engineering shape here: plan (LLM, once) → execute (code, bulk) → the per-document extraction is a natural diamond.

## 7. Checklist

- [ ] Goal and example questions written and approved.
- [ ] Only relevant sources selected.
- [ ] Every example question expressible as a Cypher pattern against the schema.
- [ ] Unique keys and constraints for every label.
- [ ] Extraction plan's entity types align with domain labels so linking is possible.
- [ ] All queries parameterized.
- [ ] Schema proposal loop capped.
