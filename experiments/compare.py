"""Run the local A/B/C RAG comparison without changing the production index."""
from __future__ import annotations

import argparse
import csv
import hashlib
import json
import math
import re
import statistics
import sys
import time
import unicodedata
import uuid
from collections import Counter, defaultdict
from datetime import datetime
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from langchain_chroma import Chroma
from langchain_core.documents import Document
from langchain_ollama import ChatOllama, OllamaEmbeddings
from langchain_text_splitters import RecursiveCharacterTextSplitter

DATA_DIR = ROOT / "data"
RESULTS_DIR = Path(__file__).resolve().parent / "results"
TOP_K = 4
ANSWER_PROMPT = """Eres el asistente de Klaren's y guía de Valledupar.
Responde en español usando solo la evidencia. No inventes datos.
Si la evidencia no alcanza, dilo con claridad. Si el contexto es contradictorio,
expón las fuentes en conflicto y no afirmes un dato único sin validarlo.

EVIDENCIA:
{context}

PREGUNTA: {question}

RESPUESTA:"""

STOPWORDS = set(
    "a al algo algunas algunos ante antes como con contra cual cuales cuando de del "
    "desde donde durante e el ella ellas ellos en entre era es esa ese eso esta estas "
    "este estos fue ha hacia hasta hay la las le les lo los mas me mi muy ni no o para "
    "pero por porque que quien se sin sobre su sus también te tiene un una uno unos "
    "unas y ya".split()
)
ENTITY_RE = re.compile(
    r"\b(?:[A-ZÁÉÍÓÚÑ][a-záéíóúñ]+(?:\s+(?:de|del|la|las|los|y)\s+)?){1,3}\b"
)


def tokenize(text: str) -> list[str]:
    words = re.findall(r"[a-záéíóúüñ0-9]+", text.casefold())
    return [w for w in words if len(w) > 1 and w not in STOPWORDS]


def normalize_evidence(text: str) -> str:
    decomposed = unicodedata.normalize("NFKD", text.casefold())
    plain = "".join(char for char in decomposed if not unicodedata.combining(char))
    return " ".join(re.findall(r"[a-z0-9]+", plain))


def evidence_coverage(expected_terms: list[str], context: str) -> float | None:
    if not expected_terms:
        return None
    normalized_context = normalize_evidence(context)
    matched = sum(
        normalize_evidence(term) in normalized_context for term in expected_terms
    )
    return round(matched / len(expected_terms), 4)


def cosine(a: list[float], b: list[float] | None) -> float:
    if not a or not b or len(a) != len(b):
        return 0.0
    dot = sum(x * y for x, y in zip(a, b))
    na = math.sqrt(sum(x * x for x in a))
    nb = math.sqrt(sum(y * y for y in b))
    return dot / (na * nb) if na and nb else 0.0


def invoke(llm: ChatOllama, prompt: str) -> tuple[str, int, str]:
    message = llm.invoke(prompt)
    answer = message.content if isinstance(message.content, str) else str(message.content)
    usage = getattr(message, "usage_metadata", None) or {}
    reported = usage.get("total_tokens") if isinstance(usage, dict) else None
    if reported:
        return answer.strip(), int(reported), "ollama_usage"
    # Same transparent approximation is used for every variant if Ollama omits usage.
    return answer.strip(), max(1, math.ceil((len(prompt) + len(answer)) / 4)), "chars_div_4_estimate"


def embed_documents_chunked(
    embeddings: OllamaEmbeddings, texts: list[str], batch_size: int = 8
) -> list[list[float]]:
    """Embed graph nodes in small batches and split/retry if Ollama's runner drops."""
    def embed_batch(batch: list[str]) -> list[list[float]]:
        try:
            vectors = embeddings.embed_documents(batch)
            if len(vectors) != len(batch):
                raise RuntimeError(
                    f"Ollama devolvió {len(vectors)} embeddings para {len(batch)} textos."
                )
            return vectors
        except Exception as error:
            if len(batch) > 1:
                middle = len(batch) // 2
                return embed_batch(batch[:middle]) + embed_batch(batch[middle:])
            time.sleep(1)
            try:
                vectors = embeddings.embed_documents(batch)
                if len(vectors) != 1:
                    raise RuntimeError("Ollama no devolvió exactamente un embedding.")
                return vectors
            except Exception as retry_error:
                raise RuntimeError(
                    "Ollama no pudo calcular el embedding de un nodo ni tras reintentar. "
                    "Comprueba que ollama serve siga activo y que nomic-embed-text esté "
                    f"disponible. Error original: {retry_error}"
                ) from retry_error

    vectors: list[list[float]] = []
    total = len(texts)
    for start in range(0, total, max(1, batch_size)):
        batch = texts[start : start + max(1, batch_size)]
        print(
            f"Embeddings del grafo: {start + 1}-{start + len(batch)}/{total}",
            flush=True,
        )
        vectors.extend(embed_batch(batch))
    return vectors


def load_corpus() -> list[Document]:
    docs: list[Document] = []
    for path in sorted(DATA_DIR.rglob("*")):
        if not path.is_file():
            continue
        suffix = path.suffix.casefold()
        if suffix in {".txt", ".md"}:
            docs.append(
                Document(
                    page_content=path.read_text(encoding="utf-8"),
                    metadata={"source": path.name, "page": 1},
                )
            )
        elif suffix == ".pdf":
            try:
                from docling.document_converter import DocumentConverter

                converted = DocumentConverter().convert(str(path)).document
                docs.append(
                    Document(
                        page_content=converted.export_to_markdown(),
                        metadata={"source": path.name, "page": 1, "parser": "docling"},
                    )
                )
            except ImportError:
                from langchain_community.document_loaders import PyPDFLoader

                for page in PyPDFLoader(str(path)).load():
                    page.metadata["source"] = path.name
                    docs.append(page)
    if not docs:
        raise RuntimeError(f"No se encontraron documentos compatibles en {DATA_DIR}")
    return docs


def corpus_manifest() -> tuple[list[dict[str, str]], str]:
    files = []
    for path in sorted(DATA_DIR.rglob("*")):
        if path.is_file() and path.suffix.casefold() in {".txt", ".md", ".pdf"}:
            files.append(
                {
                    "name": path.name,
                    "sha256": hashlib.sha256(path.read_bytes()).hexdigest(),
                }
            )
    manifest_hash = hashlib.sha256(
        json.dumps(files, sort_keys=True).encode("utf-8")
    ).hexdigest()
    return files, manifest_hash


def baseline_chunks(raw: list[Document]) -> list[Document]:
    splitter = RecursiveCharacterTextSplitter(
        chunk_size=500, chunk_overlap=50, add_start_index=True
    )
    chunks = splitter.split_documents(raw)
    for i, doc in enumerate(chunks):
        doc.metadata["chunk_id"] = f"b{i:05d}"
    return chunks


def structured_chunks(raw: list[Document]) -> list[Document]:
    """Preserve headings/sections and source metadata for the Proyectos variant."""
    splitter = RecursiveCharacterTextSplitter(
        chunk_size=1600,
        chunk_overlap=200,
        add_start_index=True,
        separators=["\n\n", "\n", " ", ""],
    )
    chunks: list[Document] = []
    for doc in raw:
        heading = ""
        body: list[str] = []
        sections: list[tuple[str, str]] = []
        for line in doc.page_content.splitlines():
            value = line.strip()
            is_heading = value.startswith("#") or (
                len(value) <= 90 and value.endswith(":")
            )
            if is_heading:
                if body:
                    sections.append((heading, "\n".join(body).strip()))
                    body = []
                heading = value.lstrip("#").strip().rstrip(":")
            elif value:
                body.append(line)
            elif body and body[-1] != "":
                body.append("")
        if body:
            sections.append((heading, "\n".join(body).strip()))
        if not sections:
            sections = [(heading, doc.page_content)]
        for section_heading, text in sections:
            if not text:
                continue
            prefix = f"Sección: {section_heading}\n" if section_heading else ""
            metadata = dict(doc.metadata)
            metadata["heading"] = section_heading
            for piece in splitter.create_documents(
                [prefix + text], metadatas=[metadata]
            ):
                piece.metadata["chunk_id"] = f"p{len(chunks):05d}"
                chunks.append(piece)
    return chunks


def make_store(
    chunks: list[Document],
    embeddings: OllamaEmbeddings,
    path: Path,
    collection: str,
) -> Chroma:
    path.mkdir(parents=True, exist_ok=True)
    return Chroma.from_documents(
        documents=chunks,
        embedding=embeddings,
        persist_directory=str(path),
        collection_name=collection,
    )


class BM25:
    """Small Okapi BM25 implementation to avoid an extra runtime dependency."""

    def __init__(self, docs: list[Document], k1: float = 1.5, b: float = 0.75):
        self.docs = docs
        self.k1, self.b = k1, b
        self.counts = [Counter(tokenize(d.page_content)) for d in docs]
        self.lengths = [sum(c.values()) for c in self.counts]
        self.avg_length = sum(self.lengths) / len(self.lengths) if self.lengths else 1
        df = Counter()
        for count in self.counts:
            df.update(count.keys())
        n = max(1, len(docs))
        self.idf = {
            word: math.log(1 + (n - freq + 0.5) / (freq + 0.5))
            for word, freq in df.items()
        }

    def rank(self, query: str, limit: int) -> list[tuple[int, float]]:
        results = []
        for i, counts in enumerate(self.counts):
            score = 0.0
            length = self.lengths[i] or 1
            for word in tokenize(query):
                tf = counts.get(word, 0)
                if tf:
                    norm = tf + self.k1 * (
                        1 - self.b + self.b * length / (self.avg_length or 1)
                    )
                    score += self.idf.get(word, 0) * tf * (self.k1 + 1) / norm
            results.append((i, score))
        return sorted(results, key=lambda item: item[1], reverse=True)[:limit]


class Variant:
    name = "variant"

    def __init__(
        self,
        embeddings: OllamaEmbeddings,
        llm: ChatOllama,
        run_dir: Path,
    ):
        self.embeddings = embeddings
        self.llm = llm
        self.run_dir = run_dir
        self.setup_seconds = 0.0

    def setup(self, raw: list[Document]) -> None:
        raise NotImplementedError

    def retrieve(self, question: str) -> tuple[list[Document], dict[str, Any]]:
        raise NotImplementedError

    def answer(self, question: str) -> dict[str, Any]:
        started = time.perf_counter()
        docs, extra = self.retrieve(question)
        context = "\n\n".join(
            f"[Fuente: {d.metadata.get('source', 'desconocida')}; "
            f"sección: {d.metadata.get('heading', '')}]\n{d.page_content}"
            for d in docs
        )
        prompt = ANSWER_PROMPT.format(
            context=context or "(sin evidencia recuperada)", question=question
        )
        answer, answer_tokens, token_source = invoke(self.llm, prompt)
        total_tokens = answer_tokens + int(extra.get("retrieval_tokens", 0))
        return {
            "answer": answer,
            "retrieved_sources": [d.metadata.get("source", "desconocida") for d in docs],
            "retrieved_chunks": [d.metadata.get("chunk_id", "") for d in docs],
            "context": context,
            "latency_seconds": round(time.perf_counter() - started, 3),
            "llm_calls": int(extra.get("retrieval_calls", 0)) + 1,
            "tokens_estimated": total_tokens,
            "token_source": token_source,
            "setup_seconds": round(self.setup_seconds, 3),
            **extra,
        }


class Baseline(Variant):
    name = "baseline"

    def setup(self, raw: list[Document]) -> None:
        started = time.perf_counter()
        self.store = make_store(
            baseline_chunks(raw),
            self.embeddings,
            self.run_dir / "index_baseline",
            f"exp_baseline_{uuid.uuid4().hex[:8]}",
        )
        self.setup_seconds = time.perf_counter() - started

    def retrieve(self, question: str):
        docs = self.store.similarity_search(question, k=TOP_K)
        return docs, {"retrieval": "dense_chroma", "retrieval_calls": 0, "retrieval_tokens": 0}


class ProyectosRAG(Variant):
    name = "proyectos"

    def setup(self, raw: list[Document]) -> None:
        started = time.perf_counter()
        self.chunks = structured_chunks(raw)
        self.by_id = {d.metadata["chunk_id"]: d for d in self.chunks}
        self.store = make_store(
            self.chunks,
            self.embeddings,
            self.run_dir / "index_proyectos",
            f"exp_proyectos_{uuid.uuid4().hex[:8]}",
        )
        self.bm25 = BM25(self.chunks)
        self.setup_seconds = time.perf_counter() - started

    def retrieve(self, question: str):
        count = min(12, len(self.chunks))
        dense = self.store.similarity_search(question, k=count)
        lexical = self.bm25.rank(question, count)
        fused: dict[str, float] = defaultdict(float)
        for rank, doc in enumerate(dense, 1):
            fused[doc.metadata["chunk_id"]] += 1 / (60 + rank)
        for rank, (index, _) in enumerate(lexical, 1):
            fused[self.chunks[index].metadata["chunk_id"]] += 1 / (60 + rank)
        chosen = sorted(fused, key=fused.get, reverse=True)[:TOP_K]
        return (
            [self.by_id[chunk_id] for chunk_id in chosen],
            {"retrieval": "dense_bm25_rrf", "retrieval_calls": 0, "retrieval_tokens": 0},
        )


class ReMindRAGAdapted(Variant):
    """Local adaptation of graph traversal with query-memory replay on edges."""

    name = "remindrag"

    def __init__(
        self,
        embeddings: OllamaEmbeddings,
        llm: ChatOllama,
        run_dir: Path,
        max_jumps: int = 4,
        memory_threshold: float = 0.55,
        embed_batch_size: int = 8,
    ):
        super().__init__(embeddings, llm, run_dir)
        self.max_jumps = max_jumps
        self.memory_threshold = memory_threshold
        self.embed_batch_size = max(1, embed_batch_size)
        self.nodes: dict[str, dict[str, Any]] = {}
        self.adj: dict[str, set[str]] = defaultdict(set)
        self.edge_memory: dict[tuple[str, str], dict[str, Any]] = {}
        self.chunks: dict[str, Document] = {}

    @staticmethod
    def edge(a: str, b: str) -> tuple[str, str]:
        return tuple(sorted((a, b)))

    def connect(self, a: str, b: str) -> None:
        self.adj[a].add(b)
        self.adj[b].add(a)
        self.edge_memory.setdefault(self.edge(a, b), {"vector": None, "updates": 0})

    def setup(self, raw: list[Document]) -> None:
        started = time.perf_counter()
        for i, doc in enumerate(structured_chunks(raw)):
            cid = f"c{i:05d}"
            doc.metadata["chunk_id"] = cid
            self.chunks[cid] = doc
            self.nodes[cid] = {
                "id": cid,
                "type": "chunk",
                "text": doc.page_content[:1800],
                "vector": None,
            }
            heading = doc.metadata.get("heading") or Path(
                doc.metadata.get("source", "document")
            ).stem
            anchor_text = f"{doc.metadata.get('source', '')} | {heading}"
            aid = "a_" + re.sub(r"[^a-z0-9]+", "_", anchor_text.casefold())[:70]
            self.nodes.setdefault(
                aid, {"id": aid, "type": "anchor", "text": anchor_text, "vector": None}
            )
            self.connect(aid, cid)
            entities: list[str] = []
            for match in ENTITY_RE.finditer(doc.page_content):
                text = re.sub(r"\s+", " ", match.group(0)).strip(" .,:;")
                norm = text.casefold()
                if (
                    len(text) < 3
                    or norm in STOPWORDS
                    or norm in {"historia", "características", "ubicación", "orígenes"}
                ):
                    continue
                eid = "e_" + re.sub(r"[^a-z0-9]+", "_", norm)[:60]
                self.nodes.setdefault(
                    eid, {"id": eid, "type": "entity", "text": text, "vector": None}
                )
                self.connect(eid, cid)
                if eid not in entities:
                    entities.append(eid)
            # Co-occurrence links provide a lightweight local graph from the text corpus.
            for i1 in range(min(len(entities), 8)):
                for i2 in range(i1 + 1, min(len(entities), 8)):
                    self.connect(entities[i1], entities[i2])
        node_ids = list(self.nodes)
        vectors = embed_documents_chunked(
            self.embeddings,
            [self.nodes[node_id]["text"] for node_id in node_ids],
            batch_size=self.embed_batch_size,
        )
        for node_id, vector in zip(node_ids, vectors):
            self.nodes[node_id]["vector"] = vector
        self.setup_seconds = time.perf_counter() - started

    def chunk_neighbors(self, node_id: str) -> list[tuple[str, tuple[str, str]]]:
        found = []
        for neighbor in self.adj.get(node_id, set()):
            if self.nodes[neighbor]["type"] == "chunk":
                found.append((neighbor, self.edge(node_id, neighbor)))
            elif self.nodes[neighbor]["type"] in {"entity", "anchor"}:
                for chunk_id in self.adj.get(neighbor, set()):
                    if chunk_id != node_id and self.nodes[chunk_id]["type"] == "chunk":
                        found.append((chunk_id, self.edge(neighbor, chunk_id)))
        return found

    def retrieve(self, question: str):
        query_vector = self.embeddings.embed_query(question)
        seed_nodes = [
            node_id
            for node_id, node in self.nodes.items()
            if node["type"] in {"entity", "anchor"}
        ]
        if not seed_nodes:
            seed_nodes = list(self.chunks)
        seed_nodes = sorted(
            seed_nodes,
            key=lambda node_id: cosine(query_vector, self.nodes[node_id]["vector"]),
            reverse=True,
        )[:2]
        candidates: dict[str, tuple[str, str]] = {}
        for seed in seed_nodes:
            for chunk_id, edge in self.chunk_neighbors(seed):
                candidates[chunk_id] = edge

        selected: list[str] = []
        path_edges: set[tuple[str, str]] = set()
        memory_hits = 0
        for edge, memory in self.edge_memory.items():
            vector = memory["vector"]
            if vector and cosine(query_vector, vector) >= self.memory_threshold:
                memory_hits += 1
                for endpoint in edge:
                    if self.nodes[endpoint]["type"] == "chunk":
                        selected.append(endpoint)
                    else:
                        selected.extend(cid for cid, _ in self.chunk_neighbors(endpoint))
        selected = list(dict.fromkeys(selected))[:TOP_K]
        visited = set(seed_nodes)
        retrieval_calls = 0
        retrieval_tokens = 0

        for _ in range(self.max_jumps):
            ranked = []
            for chunk_id, edge in candidates.items():
                if chunk_id in visited or chunk_id in selected:
                    continue
                relevance = cosine(query_vector, self.nodes[chunk_id]["vector"])
                memory_vector = self.edge_memory.get(edge, {}).get("vector")
                memory_score = cosine(query_vector, memory_vector)
                ranked.append((chunk_id, edge, 0.8 * relevance + 0.2 * memory_score))
            ranked.sort(key=lambda item: item[2], reverse=True)
            ranked = ranked[:6]
            if not ranked:
                break
            options = []
            valid_ids = set()
            for chunk_id, _, score in ranked:
                valid_ids.add(chunk_id)
                doc = self.chunks[chunk_id]
                options.append(
                    f"{chunk_id} (relevancia {score:.3f}; fuente "
                    f"{doc.metadata.get('source')}): {doc.page_content[:450]}"
                )
            nav_prompt = (
                "Elige el fragmento más útil para contestar. Responde solo con uno de "
                "los IDs mostrados o STOP si ninguno aporta evidencia.\n"
                f"Pregunta: {question}\nCandidatos:\n"
                + "\n\n".join(options)
                + "\nID:"
            )
            output, used, _ = invoke(self.llm, nav_prompt)
            retrieval_calls += 1
            retrieval_tokens += used
            chosen = next((candidate for candidate in valid_ids if candidate in output), None)
            if chosen is None:
                if "STOP" in output.upper() and selected:
                    break
                chosen = ranked[0][0]
            edge = next(item[1] for item in ranked if item[0] == chosen)
            path_edges.add(edge)
            selected.append(chosen)
            visited.add(chosen)
            for neighbor in self.adj.get(chosen, set()):
                if self.nodes[neighbor]["type"] in {"entity", "anchor"}:
                    for chunk_id, next_edge in self.chunk_neighbors(neighbor):
                        if chunk_id not in visited and chunk_id not in selected:
                            candidates[chunk_id] = next_edge
            if len(set(selected)) >= TOP_K:
                break

        # Backfill only when graph traversal returned fewer than k evidence chunks.
        if len(set(selected)) < TOP_K:
            remaining = [
                node_id for node_id in self.chunks if node_id not in selected
            ]
            remaining.sort(
                key=lambda node_id: cosine(
                    query_vector, self.nodes[node_id]["vector"]
                ),
                reverse=True,
            )
            selected.extend(remaining[: TOP_K - len(set(selected))])
        selected = list(dict.fromkeys(selected))[:TOP_K]

        # Reinforce traversal edges with the current query embedding for later replay.
        for edge in path_edges:
            record = self.edge_memory[edge]
            old = record["vector"]
            if old:
                merged = [0.5 * a + 0.5 * b for a, b in zip(old, query_vector)]
                norm = math.sqrt(sum(x * x for x in merged)) or 1
                record["vector"] = [x / norm for x in merged]
            else:
                norm = math.sqrt(sum(x * x for x in query_vector)) or 1
                record["vector"] = [x / norm for x in query_vector]
            record["updates"] += 1
        return (
            [self.chunks[chunk_id] for chunk_id in selected if chunk_id in self.chunks],
            {
                "retrieval": "graph_llm_memory_adaptation",
                "retrieval_calls": retrieval_calls,
                "retrieval_tokens": retrieval_tokens,
                "memory_hits": memory_hits,
                "graph_nodes": len(self.nodes),
                "graph_edges": len(self.edge_memory),
                "max_jumps": self.max_jumps,
            },
        )


def source_recall(expected: list[str], actual: list[str]) -> float | None:
    if not expected:
        return None
    return round(len(set(expected) & set(actual)) / len(set(expected)), 4)


def write_jsonl(path: Path, rows: list[dict[str, Any]]) -> None:
    with path.open("w", encoding="utf-8", newline="\n") as stream:
        for row in rows:
            stream.write(json.dumps(row, ensure_ascii=False) + "\n")


def main() -> None:
    parser = argparse.ArgumentParser(description="Comparación local de tres pipelines RAG.")
    parser.add_argument(
        "--variants",
        nargs="+",
        choices=["baseline", "proyectos", "remindrag", "all"],
        default=["all"],
    )
    parser.add_argument("--limit", type=int, default=0, help="Limita el conjunto a las primeras N preguntas.")
    parser.add_argument(
        "--pilot",
        action="store_true",
        help="Ejecuta una pregunta por tema, una sin evidencia y el caso de conflicto.",
    )
    parser.add_argument("--no-repeats", action="store_true", help="Omite las consultas repetidas/reformuladas.")
    parser.add_argument("--max-jumps", type=int, default=4, help="Saltos LLM máximos en ReMindRAG adaptado.")
    parser.add_argument(
        "--embed-batch-size",
        type=int,
        default=8,
        help="Tamaño de lote para embeddings de nodos del grafo; baja el valor si Ollama pierde el runner.",
    )
    parser.add_argument("--llm", default="llama3.1")
    parser.add_argument("--embeddings", default="nomic-embed-text")
    args = parser.parse_args()

    names = ["baseline", "proyectos", "remindrag"] if "all" in args.variants else args.variants
    questions_path = Path(__file__).parent / "questions.jsonl"
    questions = [
        json.loads(line)
        for line in questions_path.read_text(encoding="utf-8").splitlines()
        if line.strip()
    ]
    cases = [q for q in questions if q["split"] in {"core", "unanswerable", "conflict"}]
    if args.pilot:
        sample_ids = ["q01", "q06", "q11", "q16", "q21", "q26", "q31"]
        cases = [q for q in cases if q["id"] in sample_ids]
    elif args.limit > 0:
        cases = cases[: args.limit]

    run_id = datetime.now().strftime("%Y%m%d_%H%M%S") + "_" + uuid.uuid4().hex[:6]
    run_dir = RESULTS_DIR / run_id
    run_dir.mkdir(parents=True, exist_ok=True)
    raw = load_corpus()
    corpus_files, corpus_hash = corpus_manifest()
    embeddings = OllamaEmbeddings(model=args.embeddings)
    llm = ChatOllama(model=args.llm, temperature=0.2)
    variants: dict[str, Variant] = {
        "baseline": Baseline(embeddings, llm, run_dir),
        "proyectos": ProyectosRAG(embeddings, llm, run_dir),
        "remindrag": ReMindRAGAdapted(
            embeddings,
            llm,
            run_dir,
            max_jumps=args.max_jumps,
            embed_batch_size=args.embed_batch_size,
        ),
    }
    active = [variants[name] for name in names]
    for variant in active:
        print(f"Preparando {variant.name}...")
        variant.setup(raw)
        print(f"  índice listo en {variant.setup_seconds:.1f} s")

    rows: list[dict[str, Any]] = []

    def execute(item: dict[str, Any], phase: str, question_text: str) -> None:
        for variant in active:
            print(f"{variant.name} | {item['id']} | {phase}")
            result = variant.answer(question_text)
            result.update(
                {
                    "run_id": run_id,
                    "variant": variant.name,
                    "question_id": item["id"],
                    "split": item["split"],
                    "category": item["category"],
                    "phase": phase,
                    "question": question_text,
                    "reference_answer": item["reference_answer"],
                    "answerable": item["answerable"],
                    "conflict": item.get("conflict", False),
                    "expected_sources": item["relevant_sources"],
                    "expected_evidence_terms": item.get("expected_evidence_terms", []),
                    "source_recall_at_4": source_recall(
                        item["relevant_sources"], result["retrieved_sources"]
                    ),
                    "evidence_coverage_at_4": evidence_coverage(
                        item.get("expected_evidence_terms", []), result["context"]
                    ),
                }
            )
            rows.append(result)
            write_jsonl(run_dir / "results.jsonl", rows)

    for item in cases:
        execute(item, "initial", item["question"])
    if not args.no_repeats and not args.pilot:
        for item in cases:
            if item["split"] == "core" and item.get("repeat_text"):
                execute(item, "repeat_literal", item["question"])
                execute(item, "repeat_paraphrase", item["repeat_text"])

    review_fields = [
        "run_id", "variant", "question_id", "split", "category", "phase",
        "question", "answer", "reference_answer", "expected_sources",
        "expected_evidence_terms", "retrieved_sources", "source_recall_at_4",
        "evidence_coverage_at_4", "latency_seconds",
        "setup_seconds", "llm_calls", "tokens_estimated", "token_source",
        "faithfulness_1_to_5", "answer_relevance_1_to_5",
        "context_precision_1_to_5", "context_recall_1_to_5",
        "factual_accuracy_1_to_5", "appropriate_abstention_0_or_1",
        "review_notes",
    ]
    with (run_dir / "manual_review.csv").open(
        "w", encoding="utf-8-sig", newline=""
    ) as stream:
        writer = csv.DictWriter(stream, fieldnames=review_fields)
        writer.writeheader()
        for row in rows:
            writer.writerow(
                {
                    key: (
                        json.dumps(row.get(key), ensure_ascii=False)
                        if key in {
                            "expected_sources",
                            "expected_evidence_terms",
                            "retrieved_sources",
                        }
                        else row.get(key, "")
                    )
                    for key in review_fields
                }
            )

    groups: dict[tuple[str, str], list[dict[str, Any]]] = defaultdict(list)
    for row in rows:
        groups[(row["variant"], row["phase"])].append(row)
    summary = {}
    for (variant, phase), items in groups.items():
        recalls = [
            row["source_recall_at_4"]
            for row in items
            if row["source_recall_at_4"] is not None
        ]
        evidence_scores = [
            row["evidence_coverage_at_4"]
            for row in items
            if row.get("evidence_coverage_at_4") is not None
        ]
        summary[f"{variant}/{phase}"] = {
            "n": len(items),
            "mean_latency_seconds": round(
                statistics.mean(row["latency_seconds"] for row in items), 3
            ),
            "median_latency_seconds": round(
                statistics.median(row["latency_seconds"] for row in items), 3
            ),
            "mean_source_recall_at_4": round(statistics.mean(recalls), 4)
            if recalls
            else None,
            "mean_evidence_coverage_at_4": round(
                statistics.mean(evidence_scores), 4
            )
            if evidence_scores
            else None,
            "mean_llm_calls": round(
                statistics.mean(row["llm_calls"] for row in items), 2
            ),
            "mean_tokens_estimated": round(
                statistics.mean(row["tokens_estimated"] for row in items), 1
            ),
        }
    (run_dir / "summary.json").write_text(
        json.dumps(
            {
                "run_id": run_id,
                "llm": args.llm,
                "embeddings": args.embeddings,
                "corpus_manifest_sha256": corpus_hash,
                "corpus_files": corpus_files,
                "cases": len(cases),
                "variants": names,
                "results": summary,
                "note": "La calidad requiere completar manual_review.csv; los tokens pueden ser estimados.",
            },
            ensure_ascii=False,
            indent=2,
        ),
        encoding="utf-8",
    )
    graph = variants.get("remindrag")
    if isinstance(graph, ReMindRAGAdapted) and "remindrag" in names:
        memory = {
            f"{a}|{b}": {"updates": value["updates"], "vector": value["vector"]}
            for (a, b), value in graph.edge_memory.items()
            if value["updates"]
        }
        (run_dir / "remindrag_memory.json").write_text(
            json.dumps(memory, ensure_ascii=False), encoding="utf-8"
        )
    print(f"Resultados guardados en: {run_dir}")
    print(f"Preguntas: {len(cases)}; ejecuciones: {len(rows)}")


if __name__ == "__main__":
    main()
