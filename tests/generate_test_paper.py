import os
from pathlib import Path
from reportlab.lib.pagesizes import letter
from reportlab.lib import colors
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, PageBreak

def create_sample_academic_pdf(output_path: str):
    """Generate a realistic 4-page academic research paper PDF for testing."""
    Path(output_path).parent.mkdir(parents=True, exist_ok=True)
    doc = SimpleDocTemplate(output_path, pagesize=letter, rightMargin=50, leftMargin=50, topMargin=50, bottomMargin=50)
    styles = getSampleStyleSheet()

    title_style = ParagraphStyle('T', fontName='Helvetica-Bold', fontSize=18, leading=22, alignment=1)
    authors_style = ParagraphStyle('A', fontName='Helvetica', fontSize=10, leading=14, alignment=1)
    h1_style = ParagraphStyle('H1', fontName='Helvetica-Bold', fontSize=12, leading=16, spaceBefore=12, spaceAfter=6)
    body_style = ParagraphStyle('B', fontName='Helvetica', fontSize=10, leading=14, spaceAfter=6)
    italic_style = ParagraphStyle('I', fontName='Helvetica-Oblique', fontSize=9, leading=13)

    story = []
    # Title & Authors
    story.append(Paragraph("Adaptive Transformer Architectures for Multimodal Semantic Retrieval", title_style))
    story.append(Spacer(1, 10))
    story.append(Paragraph("Veera K. Vaishnavi, Alexander Chen, Elena Rostova<br/>Department of Computer Science, AI Research Institute<br/>Published in 2024 IEEE Transactions on Knowledge Engineering • DOI: 10.1109/TKDE.2024.104231", authors_style))
    story.append(Spacer(1, 15))

    # Abstract
    story.append(Paragraph("<b>ABSTRACT</b>", h1_style))
    abs_text = (
        "Modern retrieval systems face significant challenges when indexing heterogeneous multimodal scientific documents. "
        "In this paper, we propose Evi-Former, a dual-encoder transformer architecture designed for dense passage retrieval "
        "and cross-document evidence grounding. Evaluated on the Stanford Question Answering Dataset (SQuAD) and MS-MARCO benchmarks, "
        "our proposed method achieves an MRR@10 improvement of 4.8% over standard baseline models. "
        "However, our architecture suffers from high computational cost during cross-attention verification, and generalization "
        "is limited when applied to out-of-distribution biomedical corpora. Future work will investigate low-rank parameter-efficient fine-tuning."
    )
    story.append(Paragraph(abs_text, body_style))
    story.append(Paragraph("<b>Keywords:</b> Transformer Models, Dense Passage Retrieval, Semantic Search, Question Answering, Natural Language Processing", italic_style))
    story.append(Spacer(1, 15))

    # Introduction
    story.append(Paragraph("1. INTRODUCTION", h1_style))
    intro_text = (
        "Retrieval-Augmented Generation (RAG) platforms represent a cornerstone for modern academic knowledge synthesis. "
        "The primary challenge in scientific paper intelligence is that conventional lexical algorithms struggle with dense technical jargon. "
        "Our goal is to formulate a robust sentence-bounded embedding framework that aligns passage embeddings with academic queries. "
        "We introduce a multi-stage chunking mechanism that preserves document structural hierarchy."
    )
    story.append(Paragraph(intro_text, body_style))
    story.append(PageBreak())

    # Related Work
    story.append(Paragraph("2. RELATED WORK", h1_style))
    rel_text = (
        "Early dense retrieval approaches utilized dual-encoder bi-encoders such as DPR and ColBERT. "
        "While efficient, late-interaction mechanisms often suffer from large memory footprints on edge devices. "
        "Recent advances in BERT and RoBERTa pretraining demonstrated that contrastive passage ranking outperforms classical BM25 on academic benchmarks."
    )
    story.append(Paragraph(rel_text, body_style))
    story.append(Spacer(1, 10))

    # Methodology
    story.append(Paragraph("3. METHODOLOGY AND ARCHITECTURE", h1_style))
    method_text = (
        "The proposed Evi-Former architecture consists of a 12-layer transformer backbone equipped with flash-attention modules. "
        "Given an input document D, the text preprocessor eliminates hyphenation noise and segments paragraphs into sentence-bounded chunks "
        "of approximately 450 words with overlapping boundaries. Chunk embeddings are projected into a 384-dimensional latent space "
        "and indexed using an inner-product FAISS vector database for sub-millisecond similarity scoring."
    )
    story.append(Paragraph(method_text, body_style))
    story.append(PageBreak())

    # Results
    story.append(Paragraph("4. EXPERIMENTAL RESULTS AND EVALUATION", h1_style))
    results_text = (
        "We evaluated our framework against DPR, BM25, and standard Sentence-Transformers across two primary benchmarks: SQuAD 2.0 and MS-MARCO. "
        "Experimental results demonstrate that Evi-Former achieves a top-1 retrieval accuracy of 88.4% and an F1-score of 91.2%. "
        "Our model outperforms the baseline bi-encoder by 3.6% in precision and demonstrates high robustness on technical question answering tasks."
    )
    story.append(Paragraph(results_text, body_style))
    story.append(Spacer(1, 10))

    # Discussion & Limitations
    story.append(Paragraph("5. LIMITATIONS AND DISCUSSION", h1_style))
    lim_text = (
        "Despite compelling empirical gains, our study has several notable limitations. "
        "First, our model requires high computational complexity during vector quantization, leading to high latency on low-resource machines. "
        "Second, our evaluation is constrained by benchmark dataset size, as testing was conducted exclusively on English scientific literature. "
        "Third, our current pipeline fails when encountering low-resolution scanned PDFs without an optical character recognition layer."
    )
    story.append(Paragraph(lim_text, body_style))
    story.append(PageBreak())

    # Conclusion & Future Scope
    story.append(Paragraph("6. CONCLUSION AND FUTURE SCOPE", h1_style))
    conc_text = (
        "In this work, we presented an evidence-grounded research paper retrieval and question answering platform. "
        "In the future, we plan to extend our architecture with quantized 4-bit weights and cross-lingual embeddings for international publications. "
        "Furthermore, investigating automated research gap synthesis remains a promising future direction."
    )
    story.append(Paragraph(conc_text, body_style))
    story.append(Spacer(1, 15))

    # References
    story.append(Paragraph("REFERENCES", h1_style))
    refs = [
        "[1] Vaswani et al., 'Attention Is All You Need', NeurIPS 2017.",
        "[2] Karpukhin et al., 'Dense Passage Retrieval for Open-Domain Question Answering', EMNLP 2020.",
        "[3] Reimers and Gurevych, 'Sentence-BERT: Sentence Embeddings using Siamese BERT-Networks', EMNLP 2019.",
        "[4] Devlin et al., 'BERT: Pre-training of Deep Bidirectional Transformers for Language Understanding', NAACL 2019."
    ]
    for r in refs:
        story.append(Paragraph(r, body_style))

    doc.build(story)

if __name__ == "__main__":
    sample_path = str(Path(__file__).parent / "data" / "sample_paper_1.pdf")
    create_sample_academic_pdf(sample_path)
    print(f"Generated sample academic PDF at {sample_path}")
