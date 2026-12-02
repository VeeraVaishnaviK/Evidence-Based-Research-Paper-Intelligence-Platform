from pathlib import Path
from reportlab.lib.pagesizes import letter
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, PageBreak

SAMPLE_PAPERS = [
    {
        "filename": "01_adaptive_transformer_retrieval_2024.pdf",
        "title": "Adaptive Transformer Architectures for Multimodal Semantic Retrieval",
        "authors": "Veera K. Vaishnavi, Alexander Chen, Elena Rostova",
        "affiliation": "Department of Computer Science, AI Research Institute",
        "venue": "Published in 2024 IEEE Transactions on Knowledge Engineering • DOI: 10.1109/TKDE.2024.104231",
        "abstract": (
            "Modern retrieval systems face significant challenges when indexing heterogeneous multimodal scientific documents. "
            "In this paper, we propose Evi-Former, a dual-encoder transformer architecture designed for dense passage retrieval "
            "and cross-document evidence grounding. Evaluated on the SQuAD 2.0 and MS-MARCO benchmarks, our proposed method "
            "achieves an MRR@10 improvement of 4.8% over standard baseline models. However, our architecture suffers from high "
            "computational cost during cross-attention verification, and generalization is limited when applied to "
            "out-of-distribution biomedical corpora. Future work will investigate low-rank parameter-efficient fine-tuning."
        ),
        "keywords": "Transformer Models, Dense Passage Retrieval, Semantic Search, Question Answering, Natural Language Processing",
        "intro": (
            "Retrieval-Augmented Generation (RAG) platforms represent a cornerstone for modern academic knowledge synthesis. "
            "The primary problem in scientific paper intelligence is that conventional lexical algorithms struggle with dense "
            "technical jargon. Our goal is to formulate a robust sentence-bounded embedding framework that aligns passage "
            "embeddings with academic queries."
        ),
        "method": (
            "The proposed Evi-Former architecture consists of a 12-layer transformer backbone equipped with flash-attention modules. "
            "Text chunks of approximately 450 words are projected into a 384-dimensional latent space using BERT-based encoders "
            "and indexed in an inner-product FAISS vector store."
        ),
        "results": (
            "Experimental results on SQuAD 2.0 and MS-MARCO show that Evi-Former achieves a top-1 retrieval accuracy of 88.4% "
            "and an F1-score of 91.2%, outperforming BM25 and DPR baselines."
        ),
        "limitations": (
            "Our model requires high computational complexity during vector quantization, leading to slow inference on CPU-only "
            "machines. Additionally, evaluation is limited to English scientific literature and lacks real-world validation."
        ),
        "future": (
            "In the future, we plan to extend our architecture with quantized 4-bit weights and cross-lingual embeddings."
        ),
    },
    {
        "filename": "02_biomedical_graph_networks_2023.pdf",
        "title": "Graph Convolutional Networks for Biomedical Knowledge Discovery",
        "authors": "Marcus Vance, Priya Sharma, David K. Miller",
        "affiliation": "Institute of Bioinformatics and Machine Intelligence",
        "venue": "Published in 2023 ACM Conference on Bioinformatics • DOI: 10.1145/3534678.353912",
        "abstract": (
            "Knowledge graphs encapsulate complex biomedical interactions but struggle with inductive link prediction on sparse networks. "
            "In this work, we propose Bio-GCN, a relational graph convolutional network that incorporates attention-guided message passing. "
            "Evaluated on the Cora citation benchmark and the PubMed molecular network, our model demonstrates an accuracy of 84.7% "
            "and an F1-score of 86.1%, outperforming conventional random forest and baseline GCN models. However, our methodology "
            "suffers from high computational cost and memory overhead on dense graphs, and real-world clinical validation remains unaddressed."
        ),
        "keywords": "Graph Neural Networks, Knowledge Discovery, Biomedical Networks, Relational Embeddings, Machine Learning",
        "intro": (
            "Biomedical data exhibits non-Euclidean geometric topology that traditional convolutional neural networks cannot model effectively. "
            "The problem of relation prediction between proteins and drug targets requires scalable graph architectures. "
            "This study aims to develop a relational message-passing framework capable of dynamic edge weighting."
        ),
        "method": (
            "We formalize the biomedical network as a directed multigraph and apply spatial graph convolutions using GCN and GAT layers. "
            "Node embeddings are optimized with Adam using cross-entropy loss."
        ),
        "results": (
            "Experiments conducted on PubMed and Cora datasets indicate that Bio-GCN achieves an ROC-AUC of 92.5%, "
            "surpassing standard graph attention networks by 2.4%."
        ),
        "limitations": (
            "Training Bio-GCN requires high computational overhead as neighborhood expansion scales exponentially. "
            "Furthermore, out-of-distribution generalization is limited when unseen drug categories are evaluated, and black box "
            "representations reduce interpretability for clinicians."
        ),
        "future": (
            "Future research will explore federated graph learning protocols and sub-graph sampling to mitigate memory constraints."
        ),
    },
    {
        "filename": "03_sparse_moe_summarization_2024.pdf",
        "title": "Sparse Mixture-of-Experts for Low-Latency Document Summarization",
        "authors": "Sophia Lin, Rajesh Patel, Hannah Abbott",
        "affiliation": "Center for Scalable Language Systems",
        "venue": "Published in 2024 ACL Findings on Computational Linguistics • DOI: 10.18653/v1/2024.findings-acl.412",
        "abstract": (
            "Long-document summarization poses severe latency bottlenecks for dense autoregressive transformers. "
            "We introduce SparseSum, a mixture-of-experts encoder-decoder architecture that routes scientific sections to specialized experts. "
            "Evaluated on arXiv and PubMed summarization benchmarks, SparseSum achieves a ROUGE-L score of 43.8 while reducing FLOPs by 38%. "
            "Limitations include routing instability under limited training data and poor interpretability of expert specialization."
        ),
        "keywords": "Document Summarization, Mixture of Experts, Transformer Models, Natural Language Processing, Efficiency",
        "intro": (
            "Synthesizing multi-page academic articles requires processing thousands of tokens simultaneously. "
            "Dense attention mechanisms suffer from quadratic memory overhead, making real-time summarization expensive. "
            "Our objective is to design a conditional computation pipeline that preserves factual consistency."
        ),
        "method": (
            "SparseSum integrates top-2 gating layers inside a RoBERTa-initialized encoder paired with a lightweight decoder. "
            "Load-balancing auxiliary losses prevent expert collapse during multi-document training."
        ),
        "results": (
            "On the PubMed and arXiv benchmarks, SparseSum achieves 43.8 ROUGE-L and 47.2 ROUGE-1, outperforming standard BART "
            "and Pegasus baselines in inference throughput."
        ),
        "limitations": (
            "SparseSum suffers from lack of diverse training data in non-STEM domains and exhibits overfitting on short abstracts. "
            "The black box nature of expert routing also limits diagnostic transparency."
        ),
        "future": (
            "In the future, we plan to combine sparse routing with extractive evidence verification to eliminate hallucinations."
        ),
    },
    {
        "filename": "04_contrastive_cross_lingual_ranking_2022.pdf",
        "title": "Contrastive Bi-Encoder Pretraining for Cross-Lingual Passage Ranking",
        "authors": "Lukas Weber, Mei-Ling Zhou",
        "affiliation": "European Institute for Multilingual AI",
        "venue": "Published in 2022 EMNLP Proceedings • DOI: 10.18653/v1/2022.emnlp-main.189",
        "abstract": (
            "Cross-lingual information retrieval often degrades when queries and target documents appear in different languages. "
            "We present X-Ranker, a contrastive learning framework built on multilingual RoBERTa embeddings. "
            "Tested on MS-MARCO and Mr.TyDi benchmarks, X-Ranker achieves 79.6% recall@10. "
            "However, performance is constrained by dataset size for low-resource languages and lacks real-world validation."
        ),
        "keywords": "Contrastive Learning, Dense Passage Retrieval, Multilingual NLP, Semantic Search, RoBERTa",
        "intro": (
            "Global scientific collaboration spans dozens of languages, yet most semantic search engines are monolingual. "
            "The challenge is aligning cross-lingual latent spaces without parallel sentence pairs for every domain. "
            "We propose a self-supervised contrastive objective using hard negative mining."
        ),
        "method": (
            "X-Ranker uses a shared multilingual RoBERTa bi-encoder trained with InfoNCE contrastive loss and in-batch negatives. "
            "Document passages are segmented at sentence boundaries and indexed with FAISS."
        ),
        "results": (
            "Evaluations on MS-MARCO and Mr.TyDi demonstrate that X-Ranker achieves 79.6% recall@10 and 0.64 MRR@10, "
            "surpassing BM25 and mBERT baselines."
        ),
        "limitations": (
            "Our approach suffers from data scarcity in low-resource languages, leading to distribution shift on technical terminology. "
            "Furthermore, evaluation is limited to curated benchmarks rather than live search traffic."
        ),
        "future": (
            "Future directions include synthetic parallel corpus generation and domain-adaptive pretraining."
        ),
    },
    {
        "filename": "05_quantized_rag_edge_2025.pdf",
        "title": "Quantized Retrieval-Augmented Generation on Edge Hardware",
        "authors": "Ananya Iyer, Thomas Wright, Kenji Sato",
        "affiliation": "Edge Intelligence & Systems Lab",
        "venue": "Published in 2025 IEEE Conference on Edge Computing • DOI: 10.1109/EDGE.2025.00871",
        "abstract": (
            "Deploying Retrieval-Augmented Generation locally without cloud GPUs requires aggressive memory optimization. "
            "We propose EdgeRAG, combining 4-bit quantized embedding transformers with product-quantized FAISS indexes. "
            "Evaluated on SQuAD 2.0 and Natural Questions, EdgeRAG preserves 97% of full-precision accuracy while cutting RAM usage by 68%. "
            "Limitations include accuracy degradation under severe distribution shift and lack of explainability in passage selection."
        ),
        "keywords": "Retrieval-Augmented Generation, Model Quantization, Edge Computing, FAISS, Question Answering",
        "intro": (
            "Privacy-sensitive research workflows demand offline execution on consumer laptops without external APIs. "
            "However, neural retrievers and cross-encoders impose heavy memory overhead. "
            "Our goal is to enable sub-second semantic search and extractive QA on CPU-only edge hardware."
        ),
        "method": (
            "EdgeRAG applies post-training int4 quantization to a Sentence-Transformer encoder and pairs it with an inner-product "
            "FAISS index. Extractive sentence scoring ranks candidate evidence passages using lexical and semantic overlap."
        ),
        "results": (
            "On SQuAD 2.0 and Natural Questions, EdgeRAG achieves 85.1% top-1 accuracy and 87.9% F1-score with 42ms query latency."
        ),
        "limitations": (
            "While fast, aggressive quantization causes poor out-of-distribution generalization on noisy OCR documents. "
            "The system also lacks interpretability when conflicting passages appear across multiple papers."
        ),
        "future": (
            "We plan to investigate adaptive mixed-precision quantization and citation-conflict resolution."
        ),
    },
]


def build_pdf(spec: dict, out_dir: Path):
    out_dir.mkdir(parents=True, exist_ok=True)
    out_path = out_dir / spec["filename"]
    doc = SimpleDocTemplate(str(out_path), pagesize=letter, rightMargin=50, leftMargin=50, topMargin=50, bottomMargin=50)

    title_style = ParagraphStyle("T", fontName="Helvetica-Bold", fontSize=17, leading=21, alignment=1)
    auth_style = ParagraphStyle("A", fontName="Helvetica", fontSize=10, leading=14, alignment=1)
    h1_style = ParagraphStyle("H1", fontName="Helvetica-Bold", fontSize=12, leading=16, spaceBefore=12, spaceAfter=6)
    body_style = ParagraphStyle("B", fontName="Helvetica", fontSize=10, leading=14, spaceAfter=6)
    kw_style = ParagraphStyle("K", fontName="Helvetica-Oblique", fontSize=9, leading=13, spaceAfter=8)

    story = [
        Paragraph(spec["title"], title_style),
        Spacer(1, 8),
        Paragraph(f"{spec['authors']}<br/>{spec['affiliation']}<br/>{spec['venue']}", auth_style),
        Spacer(1, 14),
        Paragraph("<b>ABSTRACT</b>", h1_style),
        Paragraph(spec["abstract"], body_style),
        Paragraph(f"<b>Keywords:</b> {spec['keywords']}", kw_style),
        Paragraph("1. INTRODUCTION", h1_style),
        Paragraph(spec["intro"], body_style),
        PageBreak(),
        Paragraph("2. METHODOLOGY", h1_style),
        Paragraph(spec["method"], body_style),
        Paragraph("3. EXPERIMENTAL RESULTS", h1_style),
        Paragraph(spec["results"], body_style),
        PageBreak(),
        Paragraph("4. LIMITATIONS AND DISCUSSION", h1_style),
        Paragraph(spec["limitations"], body_style),
        Paragraph("5. CONCLUSION AND FUTURE SCOPE", h1_style),
        Paragraph(spec["future"], body_style),
    ]
    doc.build(story)
    return out_path


if __name__ == "__main__":
    target_dir = Path(__file__).resolve().parent.parent / "sample_papers"
    for paper in SAMPLE_PAPERS:
        p = build_pdf(paper, target_dir)
        print(f"Created {p}")
