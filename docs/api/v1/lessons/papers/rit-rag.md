# RIT-RAG

> How can an agent use document structure across millions of pages?

- Track: Papers Explained › Context engineering and RAG
- Type: Paper · 20 min
- Page: https://aimlrounds.com/tracks/papers/rit-rag/
- Before this: Agentic RAG, and When Not to Index (`ai-engineering/agentic-rag`)
- Related: Parsing and Chunking (`ai-engineering/parsing-and-chunking`)
- Sources checked: 2026-12-08 · Text last changed: 2026-12-08 · Version: 871039c118

## Gist

### The paper

Pulivarthi, Biswal, Bhushan, Nandwani, Joshi, Raghu · IBM, IIT Kharagpur · preprint, Oct 2026 · arXiv [2610.11370](https://arxiv.org/abs/2610.11370) · 8 sources, checked 8 Dec 2026

Agentic RAG searches widely but hands the model **isolated chunks**, so it can't tell the real answer from text that only looks similar. Tree methods like PageIndex read a document's **table of contents**, but a whole corpus's tree won't fit in context, so they must **pick one document first** and can't recover from a wrong pick. RIT-RAG does both: retrieve chunks from the whole corpus, take the sections they fall in plus those sections' **ancestors**, and show the agent only that small **sub-tree** of titles and summaries. The agent then opens the sections it wants, or searches again. With the same retriever, model and tool budget, it beat agentic search by **2.4–12 points** and PageIndex by **2.0–24 points** across four benchmarks, and on 2.84M pages of product docs it beat the strongest baseline by **6.6–11.4 points**.

### The problem

#### Two guides, two sections with the same name

illustrative, based on the paper's own example

A user asks: **"How do I set the server port in version 2?"** The documentation has a **v1 Admin Guide** and a **v2 Admin Guide**. Both have a section called **"2.1 Server setup"**, and the text inside them is nearly the same.

A chunk retriever returns both sections' chunks with similar scores. Read on their own, the chunks don't say which version they belong to. Only their place in the document tree does. The paper uses exactly this case: two sections titled "Configuring the server" from two product versions, which "only their ancestors distinguish" [§4](https://arxiv.org/abs/2610.11370).

#### Chunk search loses structure, tree search commits too early

##### Agentic RAG: lots found, little understood

The agent searches again and again, so the right evidence is usually _somewhere_ in what it reads. But it sees chunks with no sections around them, and must read every chunk it retrieves. It struggles to tell **useful evidence** from **plausible evidence**, and its context fills up [§1](https://arxiv.org/abs/2610.11370).

##### PageIndex: precise, if it picked the right document

The agent reasons over one document's table of contents and reads only what it chooses. But a corpus-wide tree won't fit in context, so a retriever **selects one document first**. If that's the v1 guide, the agent never sees v2. The paper calls this the **early-commitment problem** [§1, §3](https://arxiv.org/abs/2610.11370).

Measured on the passages each method reads, with Haiku as the model: agentic search had **15–17% precision** with 71–86% recall, while PageIndex had **46–55% precision** but only 50–57% recall [Table 4](https://arxiv.org/abs/2610.11370).

### The idea

Think of a huge library with a search kiosk. The kiosk drops pins on the shelves where matching pages sit, but a pinned page on its own doesn't say which edition of a book it's from. So instead of handing you the loose pages, a librarian shows you each pinned page's spot in its book's table of contents, edition and chapter included. You pick the right one and read that section.

[Figure: Retrieved chunks act as pins in two document trees. Only the pinned sections and their ancestors are shown, and the agent reads one of them.]

_Retrieved chunks pick the sections. Only those sections and their ancestors are shown, and the agent decides what to read._

### Play

**Try it.** Change how many sections are kept, then switch the ancestors off, and watch what the agent would see.

Illustrative. Nine retrieved chunks for "How do I set the server port in version 2?", scored by an imaginary retriever. A section's score is its best chunk (Equation 1).

**Notice:** keep only one section and the right one is cut, because a v1 lookalike scores higher. Turn ancestors off and the two "Server setup" sections look identical. Ancestors are what tell them apart.

## Method

### Method

#### Chunks, built structures, or one document's tree

| Approach | What the model sees | The catch |
|---|---|---|
| **Vanilla RAG** | Top-k chunks, once | One shot, no way to search again |
| **Agentic RAG** (ReAct, Self-RAG, IRCoT) | Chunks from repeated searches | Never sees how chunks are organised, reads everything it retrieves |
| **Built structures** (RAPTOR, GraphRAG, HippoRAG) | Clusters, summaries or entity graphs made by an LLM | The retriever still decides what's read, and building the graph costs LLM calls over the whole corpus |
| **Structure-aware agents** (PageIndex, PDFTriage) | One document's table of contents | One document at a time, so it must commit before seeing content |

§2 [§2](https://arxiv.org/abs/2610.11370). RIT-RAG's difference: it uses the **structure the documents already have** (headings, tables of contents, sitemaps), not one an LLM builds.

#### Pins on a map, then explore around the pins

1. **Offline.** Each document becomes a tree, built from its table of contents, headings or sitemap. Every chunk is tagged with its section (node) and the section's ancestors.

2. **Search the whole corpus.** The question goes to an ordinary hybrid retriever, which returns a broad set of chunks from any document. The paper keeps the top 200.

3. **Score the sections.** Each section gets the score of its best chunk. Keep the top n sections (the paper uses n = 50). The v1 section actually scores higher than v2.

4. **Add the ancestors.** Walk up from each kept section to its document's root. That small sub-forest, titles and summaries only, is what the agent sees. Siblings that weren't retrieved stay hidden.

5. **The agent decides what to read.** The ancestors show which section belongs to v2, so the agent opens only that one and reads its full text.

6. **Not there? Search again.** Every new query searches the whole corpus and builds a new sub-forest, so the agent is never stuck with an earlier choice of document.

The score of a section v for the query q̃ is its best chunk's similarity:

$$ {s(v,\tilde q)} = {\max}_{{c\,\in\,R_{k'}(\tilde q),\ \mathrm{node}(c)=v}}\ {\mathrm{sim}(\tilde q, c)} $$

Equation 1 [§4](https://arxiv.org/abs/2610.11370) · hover a term.

- **the section score**: How promising section v is for this search. Used only to rank sections; the agent never sees the number.

- **the best chunk**: Take the maximum over the retrieved chunks, not the average, so one strong match is enough to keep a long section.

- **chunks in this section**: Only the top-k′ retrieved chunks that belong to v. A chunk never crosses a section boundary, so each belongs to exactly one section.

- **the similarity**: The hybrid retriever’s score for chunk c against the agent’s query q̃ (BM25 plus dense, fused).

##### Why the ancestors matter

Two things. They put each section "in a global context", as with the two "Server setup" sections. And sections that share an ancestor appear together under it, which "shows the agent where the evidence concentrates" [§4](https://arxiv.org/abs/2610.11370).

#### Tables of contents, headings and sitemaps

| Corpus | Where the tree comes from | A node is |
|---|---|---|
| **WixQA**, 6,221 help pages | HTML headings, pages grouped into products and categories | An article section |
| **QASPER**, 1,585 NLP papers | The paper's sections | A paper section |
| **FinanceBench**, 364 SEC filings (PDF) | Native table of contents too coarse, so an LLM induced a finer one (PageIndex pipeline) | A span of pages |
| **EntDocs**, 2.84M webpages | Breadcrumbs give the sitemap, up to 17 levels deep | One webpage |

§5.1 and Tables 5–6 [§5.1, App. C](https://arxiv.org/abs/2610.11370).

- **Each node owns its own text**, the part not under any child (for example a chapter's introduction), so every piece of text belongs to exactly one node.

- **Chunks never cross a node,** up to 512 tokens each. That keeps the chunk-to-section mapping exact.

- **Node metadata:** a title (required), plus an LLM-written summary and keywords (optional). At 2.84M pages, the paper used titles only.

This is why parsing matters: RIT-RAG needs the heading hierarchy. Formats that keep it (HTML, Markdown, DOCX with heading styles, PDFs with an outline) give a tree for free. Flat PDFs need one induced by an LLM. See Parsing and Chunking.

#### Search for a map, then read what's on it

1. **GetToC(query):** retrieve the top k′ = 200 chunks, keep the top n = 50 sections, add their ancestors, and return that sub-forest as JSON with titles, summaries and keywords.

2. **Read(node ids):** return the full text of the chosen sections. The agent usually asked for 2–3 at once.

3. **Answer, read more, or search again.** The budget is 10 tool calls, at most 3 of them GetToC.

In practice the agent needed **2.7–3.0 calls** per question and read only **2.7–5.5 sections**, on every benchmark. Corpus size didn't add extra rounds [App. J, Table 16](https://arxiv.org/abs/2610.11370).

Two lessons from the lab. With n = 1 the right section is cut, because the v1 lookalike scores higher: n has to be generous, and the paper found accuracy rose up to n = 50, then dipped slightly [App. K](https://arxiv.org/abs/2610.11370). And without ancestors the agent sees two identical titles, which is the agentic-search problem again.

## Results

### What they found

#### Highest accuracy with every model tested

| Answer accuracy (%), Haiku 4.5 | WixQA | QASPER | FinanceBench | EntDocs (2.84M pages) |
|---|---|---|---|---|
| Vanilla RAG (top 5) | 79.5 | 72.0 | 41.3 | 43.2 |
| Cog-RAG (graph) | 87.0 | 44.4 | 32.0 | not run |
| Agentic search | 84.5 | 86.2 | 74.0 | 73.5 |
| PageIndex | 93.0 | 76.0 | 72.0 | 57.4 |
| **RIT-RAG** | **95.0** | **88.6** | **84.0** | **81.4** |

Tables 1 and 3 [§5.2](https://arxiv.org/abs/2610.11370). Also tested with GPT-5-mini and GPT-5.6-Luna, where RIT-RAG was again highest on every dataset. Judged by Gemini 2.5 Flash against gold answers.

##### The cleanest comparison: same retriever, same model, same 10-call budget

Accuracy points RIT-RAG gains over agentic search on the two datasets with native structure, by model (Haiku, GPT-5-mini, Luna) [§5.2](https://arxiv.org/abs/2610.11370). The only difference is what the agent sees after a search: chunks, or the sub-forest built from them.

- **PageIndex trails most where documents are many and alike:** 12–13 points behind on QASPER (1,585 papers) and 20–24 points on EntDocs, where it often picks the wrong document.

- **Graph methods are unstable:** competitive on WixQA, but below even vanilla RAG on QASPER and FinanceBench.

#### It reads less, and more of what it reads is right

| Passages read vs gold evidence, Haiku | QASPER P | QASPER R | FinanceBench P | FinanceBench R |
|---|---|---|---|---|
| Agentic search | 17.3 | **85.5** | 11.5 | 71.0 |
| PageIndex | **54.9** | 50.4 | 33.1 | 56.8 |
| **RIT-RAG** | 47.9 | 80.6 | **44.7** | **73.2** |

Table 4 [§5.3](https://arxiv.org/abs/2610.11370). P = precision, R = recall of passages read. RIT-RAG had the highest F1 on all three datasets with Haiku. With GPT-5-mini, PageIndex had a slightly higher F1, though RIT-RAG still had the highest recall.

##### Robust to a weaker structure-builder

On FinanceBench the trees were induced by an LLM. Swapping Qwen3-32B for Haiku as the tree-builder moved RIT-RAG's accuracy by at most **1.4 points**, while baselines moved up to 4.7, because the induced sections also set every method's chunk boundaries [Table 2](https://arxiv.org/abs/2610.11370).

#### Slower than vanilla RAG, cheaper to build than graphs

| Haiku, per question | FinanceBench ¢ | FinanceBench s | EntDocs ¢ | EntDocs s |
|---|---|---|---|---|
| Vanilla RAG | 0.4 | 4 | 0.5 | 9 |
| Agentic search | 6.3 | 23 | 6.2 | 53 |
| PageIndex | 16.6 | 14 | 29.9 | 23 |
| **RIT-RAG** | 13.3 | 19 | 6.0 | 25 |

Table 8 [App. E](https://arxiv.org/abs/2610.11370). Cents and seconds per question.

- **Online:** 5.7–13.3 cents a question against agentic search's 1.3–6.3, because the sub-forest carries summaries and keywords. With titles only (EntDocs) it cost the same as agentic search, and it was faster than agentic search everywhere.

- **Offline:** summaries cost $17–20 for WixQA and QASPER. Inducing tables of contents for 364 long filings cost $773. Graph methods would cost an estimated $106K–131K to build on EntDocs, which is why they weren't run there [Table 9](https://arxiv.org/abs/2610.11370).

### Where it falls short

#### What to keep in mind

- **It needs structure.** Flat text, chat logs, tickets or spreadsheets have no tree to navigate. Without a good table of contents, you pay an LLM to induce one.

- **Closed models only.** Answers came from Haiku 4.5, GPT-5-mini and GPT-5.6-Luna. Open models were used only to build summaries and trees, so how an open agent would do is untested.

- **An LLM judge.** Accuracy was judged by Gemini 2.5 Flash, and EntQABench's 317 questions were generated synthetically, from the authors' own company's documentation.

- **Cost per question** was 2–5× agentic search's when nodes carried summaries (6.4 vs 1.3 cents on WixQA).

- **A preprint.** Not yet peer reviewed, and the paper doesn't report variation across runs.

These points are our reading of the paper's setup (§5.1, App. D–E), not limitations the authors list.

## Why it matters

### What it changed

The paper came out in October 2026, so it's too early to say what it changed. Its lasting idea is that a corpus's own structure, its tables of contents and sitemaps, can be a navigation tool at any scale, once retrieval picks the few branches worth showing.

**What to remember.** Retrieve broadly, score each section by its best chunk, show the agent those sections plus their ancestors, and let it choose what to read or search again. It wins most where many structured documents look alike.

#### A middle path between agentic RAG and PageIndex

| If your corpus is… | Reach for |
|---|---|
| One long, well-structured document (a contract, a 10-K) | PageIndex-style tree navigation, or put it in the prompt |
| Many short, flat texts (tickets, emails, chats) | Hybrid retrieval and re-ranking, with an agent loop only if needed |
| **Many structured documents that look alike** (versioned docs, manuals, filings, papers) | **RIT-RAG-style:** retrieve broadly, show the sub-tree, let the agent choose |

The practical takeaway, even without the full system: **store each chunk's section path as metadata, and show it to the model.** That alone answers "which version is this?". Related lessons: Agentic RAG, and When Not to Index, Advanced RAG and Parsing and Chunking.

#### Read it if you build RAG over documentation

**Read** §1 and §4: short, and they hold the whole idea. **Read** Table 4 for the precision and recall story, and Table 8 for cost. **Skim** the baselines and appendix. The idea is simple to copy in part: keep section paths on chunks, and let the agent see structure before reading text.

**Key terms and sources**

#### Words to know

Node

One unit of a document's tree: a chapter, section, subsection or webpage. It owns the text not under any child.

Ancestors

Every node on the path from a node up to its document's root.

Sub-forest

The retrieved sections plus their ancestors, one small tree per document they come from.

Early commitment

Choosing one document before seeing its content, with no way back if it's wrong.

Useful vs plausible evidence

Text that answers the question, versus text that only shares its words or topic.

Induced table of contents

Section structure an LLM extracts from a document that lacks a good one.

GetToC / Read

RIT-RAG's two tools: search and return the sub-forest, then read chosen nodes in full.

#### Everything on this page comes from these

1. Pulivarthi et al. (2026). RIT-RAG: Navigating Document Corpora with Retrieval-Induced Trees. [arXiv 2610.11370](https://arxiv.org/abs/2610.11370) (v2, main text and appendix read)

2. Vectify AI (2025). PageIndex. [github.com/VectifyAI/PageIndex](https://github.com/VectifyAI/PageIndex)

3. Lewis et al. (2020). Retrieval-Augmented Generation for Knowledge-Intensive NLP Tasks. [arXiv 2005.11401](https://arxiv.org/abs/2005.11401)

4. Sarthi et al. (2024). RAPTOR: Recursive Abstractive Processing for Tree-Organized Retrieval. [arXiv 2401.18059](https://arxiv.org/abs/2401.18059)

5. Edge et al. (2024). From Local to Global: A Graph RAG Approach. [arXiv 2404.16130](https://arxiv.org/abs/2404.16130)

6. Saad-Falcon et al. (2024). PDFTriage: Question Answering over Long, Structured Documents. [arXiv 2309.08872](https://arxiv.org/abs/2309.08872)

7. Dasigi et al. (2021). QASPER: A Dataset of Information-Seeking Questions and Answers Anchored in Research Papers. [arXiv 2105.03011](https://arxiv.org/abs/2105.03011)

8. Islam et al. (2023). FinanceBench. [arXiv 2311.11944](https://arxiv.org/abs/2311.11944)

The lab uses invented scores to show the mechanism; every other number is from the paper. @datawithsuman
